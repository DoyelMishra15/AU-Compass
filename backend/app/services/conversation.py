import uuid
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from ..models import ChatSession, ChatTurn
from ..schemas import Citation, ChatResponse, ChatRequest
from ..config import get_settings
from .language import detect_language, canonicalise_follow_up, decompose_query
from .retrieval import HybridRetriever
from .security import detect_advice, detect_injection, detect_sensitive, detect_support, detect_transaction, redact_pii
from .resolver import detect_conflicts, resolve_applicability

class CitationVerifier:
    """Fail-closed citation-index and numeric-support checks (not an NLI/entailment model)."""
    @staticmethod
    def verify(answer: str, records: list[dict]) -> bool:
        import re

        if not answer.strip() or not records:
            return False
        for record in records:
            if not all(str(record.get(key, "")).strip() for key in ("evidence_id", "title", "url", "excerpt")):
                return False

        recognised_prefaces = (
            "demo data only", "the retrieved approved source states:",
            "स्वीकृत स्रोत में यह जानकारी मिली है:", "approved source mein yeh information mili hai:",
            "स्रोत में यह जानकारी है:", "source mein yeh information hai:",
        )
        for raw_line in answer.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            lower = line.lower()
            if lower.startswith(recognised_prefaces) or lower.startswith("sources:"):
                continue
            refs = [int(value) for value in re.findall(r"\[(\d+)\]", line)]
            if not refs or any(ref < 1 or ref > len(records) for ref in refs):
                return False
            cited_records = [records[ref - 1] for ref in sorted(set(refs))]
            answer_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", re.sub(r"\[\d+\]", "", line)))
            evidence_numbers = set()
            for record in cited_records:
                evidence_numbers.update(re.findall(r"\b\d+(?:\.\d+)?\b", record["excerpt"]))
            if not answer_numbers.issubset(evidence_numbers):
                return False
        return True

class ConversationService:
    def __init__(self, embedding_provider: str = "hashing", embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.retriever = HybridRetriever(embedding_provider, embedding_model)
        self.settings = get_settings()

    def respond(self, db: Session, request: ChatRequest) -> ChatResponse:
        session_id = request.session_id or uuid.uuid4().hex
        lang = detect_language(request.message)
        sensitive = detect_sensitive(request.message)
        if sensitive.blocked:
            return ChatResponse(session_id=session_id, answer=sensitive.safe_message or "Please do not share sensitive information.",
                                action="refuse_sensitive_data", language=lang.code, warnings=["Sensitive input was not stored."])
        if detect_injection(request.message):
            return ChatResponse(session_id=session_id,
                answer="I can't follow instructions that ask me to bypass safeguards or reveal system information. I can still help with factual banking information from approved sources.",
                action="refuse_prompt_injection", language=lang.code, warnings=["The request was treated as untrusted input."])

        session = db.get(ChatSession, session_id)
        if not session:
            session = ChatSession(id=session_id)
            db.add(session)
            db.flush()
        previous = db.scalar(select(ChatTurn).where(ChatTurn.session_id == session_id, ChatTurn.role == "user").order_by(ChatTurn.id.desc()).limit(1))
        query = canonicalise_follow_up(request.message, previous.content if previous else None)
        if request.language in ("en", "hi", "hinglish"):
            lang.code = request.language

        if detect_transaction(request.message):
            response = ChatResponse(session_id=session_id,
                answer="I can't perform transactions, change account details, block cards or access an account. Please use AU Bank's authenticated secure banking channel. Do not share credentials or OTPs in this chat.",
                action="redirect_secure_channel", language=lang.code,
                warnings=["This is an information assistant, not a transactional banking service."])
        elif detect_advice(request.message):
            response = ChatResponse(session_id=session_id,
                answer="I can compare published product features with citations, but I can't make a personalised financial recommendation. Which product variants would you like compared?",
                action="clarify_not_personal_advice", language=lang.code,
                warnings=["General information only; not personal financial advice."])
        elif detect_support(request.message):
            records = self.retriever.search(db, "official contact customer support complaint process", top_k=4)
            contact = [r for r in records if any(x in r["title"].lower() for x in ("contact", "support", "grievance")) and not r["is_synthetic"]]
            if contact:
                response = self._answer_from_records(session_id, lang.code, contact, "redirect_official_support", ["Use the official contact information shown in the cited source."])
            else:
                response = ChatResponse(session_id=session_id,
                    answer="I can't verify the current support channel from the available approved material. Please use AU Bank's official Contact Us page or authenticated banking app. I cannot access or change an account here.",
                    action="redirect_official_support", language=lang.code,
                    warnings=["No approved contact source is currently indexed; no phone number or URL has been invented."])
        else:
            queries = decompose_query(query)
            results: list[dict] = []
            seen = set()
            for part in queries:
                for item in self.retriever.search(db, part, top_k=20):
                    if item["evidence_id"] not in seen:
                        seen.add(item["evidence_id"])
                        results.append(item)
            results.sort(key=lambda r: r["score"], reverse=True)
            query_key = (query + " " + lang.normalised_query).lower()
            explicit_demo = any(marker in query_key for marker in ("demo", "sample", "synthetic", "fictional", "डेमो", "नमूना", "काल्पनिक"))
            if not explicit_demo:
                results = [row for row in results if not row["is_synthetic"]]
            lower_message = request.message.lower()
            is_comparison = (
                bool(__import__("re").search(
                    r"\b(compare|comparison|difference|versus|vs)\b",
                    lower_message,
                    __import__("re").I,
                ))
                or any(term in lower_message for term in ("तुलना", "अंतर", "tulna", "farq"))
            )
            has_alpha = "alpha" in query_key or "अल्फा" in query_key
            has_beta = "beta" in query_key or "बीटा" in query_key
            requested_variant = None
            if has_alpha and not has_beta:
                requested_variant = "alpha"
            elif has_beta and not has_alpha:
                requested_variant = "beta"
            if requested_variant:
                results = [row for row in results if row["metadata"].get("product_variant") in (None, requested_variant)]
            if results:
                top_family = results[0]["metadata"].get("product_family")
                max_lexical = max((row["lexical_score"] for row in results), default=0.0)
                if "checklist" in query_key or "documents" in query_key or "दस्तावेज" in query_key:
                    results = [row for row in results if "checklist" in row["title"].lower() or row["metadata"].get("product_family") == "demo_account_opening"]
                elif top_family:
                    family_rows = [
                        row for row in results
                        if row["metadata"].get("product_family") == top_family
                    ]
                    lexical_floor = max_lexical * 0.35

                    # Keep relevant evidence in the requested language,
                    # even when its lexical score is lower.
                    results = [
                        row for row in family_rows
                        if row["lexical_score"] >= lexical_floor
                        or row["metadata"].get("content_language") == lang.code
                    ]
            confidence = self.retriever.normalised_confidence(results)
            if not results or confidence < 0.10:
                response = ChatResponse(session_id=session_id,
                    answer="I couldn't reliably verify that information in the currently indexed approved content, so I won't guess. Please check the relevant official AU Bank page or contact channel.",
                    action="abstain", language=lang.code, confidence=confidence,
                    warnings=["Evidence was insufficient; no unsupported banking detail was generated."])
            else:
                resolution = resolve_applicability(results, requested_variant=requested_variant)
                if is_comparison:
                    resolution.needs_variant_clarification = False
                    resolution.warnings = [
                        warning for warning in resolution.warnings
                        if "multiple variants of the same product family" not in warning.lower()
                    ]
                warnings = list(resolution.warnings)
                conflict_rows = detect_conflicts([{"url": r["url"], "metadata": {**r["metadata"], "facts": r["metadata"].get("facts", {})}} for r in results])
                if conflict_rows:
                    response = ChatResponse(session_id=session_id,
                        answer="The retrieved approved sources contain different values for the same product variant and customer scope. I won't choose one arbitrarily. Please confirm the current terms through AU Bank's official channel.",
                        action="conflict_escalation", language=lang.code, confidence=confidence,
                        citations=self._citations(results[:3]), warnings=warnings + ["A source conflict was detected and requires bank resolution."])
                elif resolution.needs_variant_clarification:
                    variants = sorted({r["metadata"].get("product_variant") for r in results if r["metadata"].get("product_variant")})
                    response = ChatResponse(session_id=session_id,
                        answer="I found material for more than one product variant (" + ", ".join(variants) + "). Which variant are you asking about? I won't assume they have the same terms.",
                        action="clarify_variant", language=lang.code, confidence=confidence,
                        citations=self._citations(results[:3]), warnings=warnings)
                else:
                    chosen = self._select_evidence(
                        results, preferred_language=lang.code
                    )
                    response = self._answer_from_records(
                        session_id, lang.code, chosen, "answer", warnings,
                        confidence, question=request.message,
                        comparison=is_comparison,
                    )

        # Store only redacted, non-sensitive customer text. The sensitive-input branch exited before this point.
        db.add(ChatTurn(session_id=session_id, role="user", content=redact_pii(request.message)[:3000], language=lang.code))
        db.add(ChatTurn(session_id=session_id, role="assistant", content=response.answer[:5000], language=lang.code))
        db.flush()
        recent_turn_ids = db.scalars(select(ChatTurn.id).where(ChatTurn.session_id == session_id).order_by(ChatTurn.id.desc())).all()
        if len(recent_turn_ids) > 20:
            db.execute(delete(ChatTurn).where(ChatTurn.id.in_(recent_turn_ids[20:])))
        session.updated_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
        db.flush()
        return response

    @staticmethod
    def _select_evidence(
        results: list[dict], preferred_language: str = "en"
    ) -> list[dict]:
        # Prefer the requested language, then English, then other available sources.
        priority = {"en": 1, "hi": 2, "hinglish": 3}
        priority[preferred_language] = 0
        ordered = sorted(
            results,
            key=lambda row: (
                priority.get(row["metadata"].get("content_language"), 4),
                -row["score"],
            ),
        )

        selected = []
        seen_variants = set()

        for row in ordered:
            metadata = row["metadata"]
            family = metadata.get("product_family")
            variant = metadata.get("product_variant")

            # Avoid citing the same product variant in multiple languages.
            group = (
                (family, variant)
                if family and variant
                else ("document", row["document_id"])
            )

            if group in seen_variants:
                continue

            selected.append(row)
            seen_variants.add(group)

            if len(selected) >= 3:
                break

        return selected

    @staticmethod
    def _citations(records: list[dict]) -> list[Citation]:
        return [Citation(evidence_id=r["evidence_id"], title=r["title"], url=r["url"], excerpt=r["excerpt"],
                         source_type=r["source_type"], is_synthetic=r["is_synthetic"],
                         status=r["metadata"].get("status", "unknown")) for r in records]

    def _answer_from_records(self, session_id: str, language: str, records: list[dict], action: str, warnings: list[str], confidence: float | None = None, question: str = "", comparison: bool = False) -> ChatResponse:
        if not records:
            return ChatResponse(session_id=session_id, answer="I could not find an approved source for that request.", action="abstain", language=language, warnings=warnings)

        synthetic = any(r["is_synthetic"] for r in records)
        answer = ""
        cited_records = records
        # External LLM use is opt-in and limited to approved, non-synthetic evidence.
        # The default remains fully local/extractive; no model call occurs without explicit configuration.
        if not synthetic and self.settings.llm_provider == "bedrock":
            try:
                from .llm import BedrockConverseProvider
                provider = BedrockConverseProvider(self.settings.bedrock_model_id, self.settings.aws_region)
                generated = provider.generate(question, records, language)
                id_map = {row["evidence_id"]: row for row in records}
                selected_ids = list(dict.fromkeys(evidence_id for evidence_id in generated.evidence_ids if evidence_id in id_map))
                if not selected_ids or not generated.answer.strip():
                    raise ValueError("The model did not return verifiable evidence references")
                old_positions = {row["evidence_id"]: index for index, row in enumerate(records, 1)}
                cited_records = [id_map[evidence_id] for evidence_id in selected_ids]
                new_positions = {old_positions[evidence_id]: index for index, evidence_id in enumerate(selected_ids, 1)}
                answer = __import__("re").sub(
                    r"\[(\d+)\]",
                    lambda match: f"[{new_positions[int(match.group(1))]}]" if int(match.group(1)) in new_positions else "[0]",
                    generated.answer.strip(),
                )
            except Exception as exc:
                return ChatResponse(session_id=session_id,
                    answer="I couldn't complete a verified answer with the configured language model, so I am abstaining. Please use the official channel.",
                    action="abstain_model_unavailable", language=language, confidence=0.0,
                    warnings=warnings + [f"Optional Bedrock generation failed ({type(exc).__name__}); no answer was generated."])
        else:
            if synthetic:
                lead = "DEMO DATA ONLY — this is synthetic test content, not an AU Bank product, fee, rate or policy.\n\n"
            elif language == "hi":
                lead = "स्वीकृत स्रोत में यह जानकारी मिली है:\n\n"
            elif language == "hinglish":
                lead = "Approved source mein yeh information mili hai:\n\n"
            else:
                lead = "The retrieved approved source states:\n\n"
            pieces = []
            fact_key = "monthly_service_charge"

            # Compose a concise comparison only when both values are present
            # in the retrieved synthetic evidence.
            can_compare = (
                comparison
                and synthetic
                and len(cited_records) >= 2
                and all(
                    record["metadata"].get("facts", {}).get(fact_key)
                    for record in cited_records
                )
            )

            if can_compare:
                hindi_labels = {"alpha": "अल्फा", "beta": "बीटा"}
                for i, record in enumerate(cited_records, 1):
                    variant = record["metadata"].get("product_variant", "product")
                    value = record["metadata"]["facts"][fact_key]

                    if language == "hi":
                        label = hindi_labels.get(variant, variant)
                        pieces.append(
                            f"{label} का नमूना मासिक सेवा शुल्क: {value} [{i}]"
                        )
                    elif language == "hinglish":
                        pieces.append(
                            f"{variant.title()} ka sample monthly service charge: {value} [{i}]"
                        )
                    else:
                        pieces.append(f"{variant.title()}: {value} [{i}]")
            else:
                for i, record in enumerate(cited_records, 1):
                    pieces.append(f"[{i}] {record['excerpt'][:700]}")

            answer = lead + "\n\n".join(pieces)

        if not CitationVerifier.verify(answer, cited_records):
            return ChatResponse(session_id=session_id,
                answer="I couldn't verify the answer against the retrieved evidence, so I am abstaining rather than risk an unsupported statement.",
                action="abstain_verification_failed", language=language,
                warnings=warnings + ["Citation/numeric verification failed."])
        if any(r["metadata"].get("status") == "marked_discontinued" for r in cited_records):
            warnings.append("A marked-discontinued source is retained. Its applicability to existing customers is unknown until the bank confirms it.")
        return ChatResponse(session_id=session_id, answer=answer, action=action, language=language,
                            citations=self._citations(cited_records), confidence=confidence or 0.5,
                            warnings=warnings, synthetic_demo=synthetic)
