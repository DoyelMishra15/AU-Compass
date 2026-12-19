type Lang = "en" | "hi" | "hinglish";
type Citation = { evidence_id: string; title: string; url: string; excerpt: string; source_type: string; is_synthetic: boolean; status: string };
type ChatResult = { session_id: string; answer: string; action: string; language: string; citations: Citation[]; confidence: number; warnings: string[]; synthetic_demo: boolean };

interface SpeechRecognitionResultLike { 0: { transcript: string }; isFinal: boolean }
interface SpeechRecognitionEventLike { results: ArrayLike<SpeechRecognitionResultLike> }
interface SpeechRecognitionLike {
  lang: string; interimResults: boolean; maxAlternatives: number;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void; stop(): void;
}


const script = document.currentScript as HTMLScriptElement | null;
const apiBase = (script?.dataset.apiBase || `${window.location.origin}/v1`).replace(/\/$/, "");
const openOnLoad = script?.dataset.open === "true";
const placement = script?.dataset.placement || "bottom-right";
const host = document.createElement("div");
host.setAttribute("data-au-compass", "true");
document.body.appendChild(host);
const shadow = host.attachShadow({ mode: "open" });

const css = `
:host{all:initial;font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#241334}
*{box-sizing:border-box}.launcher{position:fixed;z-index:2147483000;${placement === "bottom-left" ? "left:22px" : "right:22px"};bottom:22px;border:0;border-radius:999px;background:#f47c20;color:#fff;padding:13px 18px;font-weight:700;box-shadow:0 8px 28px #190a2930;cursor:pointer}
.panel{position:fixed;z-index:2147483000;${placement === "bottom-left" ? "left:22px" : "right:22px"};bottom:78px;width:min(390px,calc(100vw - 28px));max-height:min(690px,calc(100vh - 110px));display:flex;flex-direction:column;background:#fff;border:1px solid #e5dced;border-radius:19px;box-shadow:0 18px 60px #190a2940;overflow:hidden}
[hidden]{display:none!important}.head{background:#301545;color:#fff;padding:15px 16px;display:flex;align-items:center;justify-content:space-between}.brand{font-weight:800;font-size:16px}.sub{font-size:11px;color:#e6d8ef;margin-top:3px}.close{border:1px solid #8d70a4;background:transparent;color:white;border-radius:8px;width:30px;height:30px;cursor:pointer}.demo{background:#fff2e8;color:#813900;padding:7px 12px;font-size:11px;font-weight:700;border-bottom:1px solid #ffe1cd}.body{padding:12px;overflow:auto;display:flex;flex-direction:column;gap:11px}.lang{display:flex;gap:6px}.lang button,.suggest button{background:#f5eff9;border:1px solid #e3d7ec;color:#4c2c5c;border-radius:9px;padding:7px 10px;font-size:12px;cursor:pointer}.lang button[aria-pressed=true]{background:#f47c20;border-color:#f47c20;color:#fff}.suggest{display:flex;gap:6px;flex-wrap:wrap}.suggest button{font-size:11px}.messages{display:flex;flex-direction:column;gap:9px}.message{max-width:96%;padding:10px 12px;border-radius:12px;background:#f5f1f8;font-size:13px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}.message.user{align-self:flex-end;background:#4f2670;color:white}.message.assistant{align-self:flex-start}.warning{color:#78400c;background:#fff6ed;border:1px solid #f5d7ba;border-radius:9px;padding:8px;font-size:11px;line-height:1.4}.citations{display:flex;flex-direction:column;gap:6px;margin-top:8px}.citation{border:1px solid #eadff1;border-radius:9px;padding:8px;font-size:11px;background:#fff}.citation a{color:#51236e;font-weight:700;text-decoration:underline}.excerpt{color:#5c5362;margin-top:5px;line-height:1.4}.inputrow{display:flex;gap:7px;align-items:stretch;border-top:1px solid #eee6f2;padding:10px;background:#fff}.query{min-width:0;flex:1;resize:vertical;min-height:44px;max-height:110px;border:1px solid #d7c7e2;border-radius:10px;padding:10px;font:inherit;font-size:13px;color:#241334}.send,.mic{border:0;border-radius:10px;padding:0 13px;background:#f47c20;color:#fff;font-weight:700;cursor:pointer}.mic{background:#4f2670}.send:disabled,.mic:disabled{opacity:.5;cursor:not-allowed}.foot{padding:0 12px 11px;color:#766a7d;font-size:10px;line-height:1.35}.status{font-size:11px;color:#6a5c73;min-height:14px}.empty{font-size:12px;color:#74667c;padding:3px}.kbd:focus-visible{outline:3px solid #f47c20;outline-offset:2px}
@media(max-width:480px){.panel{left:8px!important;right:8px!important;bottom:72px;width:auto;max-height:calc(100vh - 84px)}.launcher{right:12px;bottom:12px}}
`;

shadow.innerHTML = `<style>${css}</style>
<button class="launcher kbd" type="button" aria-expanded="${openOnLoad}" aria-controls="au-panel">Ask AU Compass</button>
<section id="au-panel" class="panel" aria-label="AU Compass assistant" ${openOnLoad ? "" : "hidden"}>
  <header class="head"><div><div class="brand">AU Compass</div><div class="sub">Evidence-first banking information discovery</div></div><button class="close kbd" aria-label="Close assistant" type="button">×</button></header>
  <div class="demo">SYNTHETIC DEMO CONTENT — not AU Bank product terms or fees</div>
  <div class="body">
    <div class="lang" role="group" aria-label="Response language">
      <button type="button" data-lang="en" aria-pressed="true">EN</button><button type="button" data-lang="hi" aria-pressed="false">हिं</button><button type="button" data-lang="hinglish" aria-pressed="false">Hinglish</button>
    </div>
    <div class="suggest" aria-label="Suggested questions">
      <button type="button" data-query="What is the monthly service charge for Demo Savings Account Alpha?">Sample charges</button>
      <button type="button" data-query="डेमो बचत खाता अल्फा का नमूना मासिक शुल्क क्या है?">Hindi query</button>
      <button type="button" data-query="Demo Savings Account Alpha ka monthly charge kya hai?">Hinglish query</button>
      <button type="button" data-query="Compare the monthly charges of Demo Savings Account Alpha and Beta">Compare samples</button>
    </div>
    <div class="messages" aria-live="polite"><div class="message assistant">Hello! Ask a question in English, Hindi or Hinglish. I will show the supporting source or abstain when the evidence is not enough.</div></div>
    <div class="status" role="status"></div>
  </div>
  <form class="inputrow"><textarea class="query" aria-label="Ask a banking information question" placeholder="Ask or speak…" rows="2"></textarea><button class="mic kbd" type="button" aria-label="Start voice input" title="Voice input">🎙</button><button class="send kbd" type="submit">Send</button></form>
  <div class="foot">General information only. No transactions, account access or personal financial advice. Do not enter credentials or personal banking details. Browser speech recognition availability and data handling depend on your browser.</div>
</section>`;

const $ = <T extends Element>(selector: string): T => shadow.querySelector(selector) as T;
const launcher = $(".launcher") as HTMLButtonElement;
const panel = $(".panel") as HTMLElement;
const closeButton = $(".close") as HTMLButtonElement;
const form = $("form") as HTMLFormElement;
const input = $(".query") as HTMLTextAreaElement;
const sendButton = $(".send") as HTMLButtonElement;
const micButton = $(".mic") as HTMLButtonElement;
const messages = $(".messages") as HTMLElement;
const statusElement = $(".status") as HTMLElement;
let lang: Lang = "en";
let sessionId: string | undefined;

function toggle(open: boolean) { panel.hidden = !open; launcher.setAttribute("aria-expanded", String(open)); if (open) input.focus(); }
launcher.addEventListener("click", () => toggle(panel.hidden));
closeButton.addEventListener("click", () => toggle(false));
shadow.querySelectorAll<HTMLButtonElement>("[data-lang]").forEach(button => button.addEventListener("click", () => {
  lang = button.dataset.lang as Lang;
  shadow.querySelectorAll<HTMLButtonElement>("[data-lang]").forEach(item => item.setAttribute("aria-pressed", String(item === button)));
}));
shadow.querySelectorAll<HTMLButtonElement>("[data-query]").forEach(button => button.addEventListener("click", () => { input.value = button.dataset.query || ""; input.focus(); }));

function appendMessage(text: string, role: "user" | "assistant", citations: Citation[] = [], warnings: string[] = []) {
  const wrapper = document.createElement("div"); wrapper.className = `message ${role}`; wrapper.textContent = text;
  if (citations.length) {
    const group = document.createElement("div"); group.className = "citations";
    citations.forEach((citation, index) => {
      const item = document.createElement("div"); item.className = "citation";
      const title = document.createElement("div");
      if (/^https?:\/\//i.test(citation.url)) {
        const a = document.createElement("a"); a.href = citation.url; a.target = "_blank"; a.rel = "noopener noreferrer"; a.textContent = `[${index+1}] ${citation.title}`; title.appendChild(a);
      } else { title.textContent = `[${index+1}] ${citation.title} · ${citation.url}`; }
      const excerpt = document.createElement("div"); excerpt.className = "excerpt"; excerpt.textContent = citation.excerpt;
      item.append(title, excerpt); group.appendChild(item);
    }); wrapper.appendChild(group);
  }
  if (warnings.length) { const w = document.createElement("div"); w.className = "warning"; w.textContent = warnings.join(" "); wrapper.appendChild(w); }
  messages.appendChild(wrapper); wrapper.scrollIntoView({ block: "nearest" });
}

form.addEventListener("submit", async event => {
  event.preventDefault(); const message = input.value.trim(); if (!message) return;
  appendMessage(message, "user"); input.value = ""; sendButton.disabled = true; statusElement.textContent = "Searching approved evidence…";
  try {
    const response = await fetch(`${apiBase}/chat`, { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId, language: lang }) });
    if (!response.ok) throw new Error(`Request failed (${response.status})`);
    const result = await response.json() as ChatResult; sessionId = result.session_id;
    appendMessage(result.answer, "assistant", result.citations || [], result.warnings || []);
    statusElement.textContent = result.synthetic_demo ? "Demo sources only · not bank data" : `Action: ${result.action} · Evidence confidence heuristic: ${result.confidence}`;
  } catch (error) {
    appendMessage("I couldn't reach the assistant. Please check that the local API is running and try again.", "assistant");
    statusElement.textContent = error instanceof Error ? error.message : "Network error";
  } finally { sendButton.disabled = false; input.focus(); }
});

micButton.addEventListener("click", () => {
  const speechWindow = window as Window & { SpeechRecognition?: new () => SpeechRecognitionLike; webkitSpeechRecognition?: new () => SpeechRecognitionLike };
  const Constructor = speechWindow.SpeechRecognition || speechWindow.webkitSpeechRecognition;
  if (!Constructor) { statusElement.textContent = "Voice input is not supported by this browser. Please type your question."; return; }
  const recognition = new Constructor();
  recognition.lang = lang === "hi" ? "hi-IN" : "en-IN"; recognition.interimResults = false; recognition.maxAlternatives = 1;
  micButton.disabled = true; statusElement.textContent = "Listening… speak now. The transcript will remain editable.";
  recognition.onresult = (event: SpeechRecognitionEventLike) => { input.value = event.results[0]?.[0]?.transcript || ""; input.focus(); statusElement.textContent = "Transcript ready. Review or edit it before sending."; };
  recognition.onerror = (event: { error: string }) => { statusElement.textContent = `Voice input error: ${event.error}. You can type instead.`; };
  recognition.onend = () => { micButton.disabled = false; };
  try { recognition.start(); } catch { micButton.disabled = false; statusElement.textContent = "Voice input could not start; please type instead."; }
});

if (openOnLoad) toggle(true);
