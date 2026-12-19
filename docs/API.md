# AU Compass API reference

Base path: `/v1`. Interactive OpenAPI documentation is served at `/docs` by FastAPI.

## Public endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Process health and scheduler setting |
| GET | `/v1/config` | Supported languages, voice-input note and service boundaries |
| POST | `/v1/chat` | Conversational question with optional session context |
| GET | `/v1/sources` | Sources currently present in the active index |

### `POST /v1/chat`

Request:

```json
{
  "message": "What is the sample monthly charge for Demo Savings Account Alpha?",
  "session_id": null,
  "language": "en"
}
```

`language` may be `en`, `hi`, `hinglish`, or omitted for automatic detection. On the first turn the API returns a `session_id`; pass it back to preserve short conversational context. Sensitive credential/account/card patterns are blocked before the turn is stored. Ordinary stored turns are PII-masked.

Response fields: `session_id`, `answer`, `action`, `language`, `citations`, `confidence`, `warnings`, `synthetic_demo`. `confidence` is a retrieval heuristic, not a calibrated probability.

Common `action` values include `answer`, `abstain`, `abstain_verification_failed`, `abstain_model_unavailable`, `clarify_variant`, `clarify_not_personal_advice`, `conflict_escalation`, `redirect_official_support`, `redirect_secure_channel`, `refuse_sensitive_data` and `refuse_prompt_injection`.

Every demo answer that cites the built-in fixtures is prominently labelled as synthetic. A real AU Bank query with no authorised AU Bank source should abstain.

## Admin endpoints

All admin routes require `Authorization: Bearer <ADMIN_API_TOKEN>`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/v1/admin/status` | Active generation, active doc/chunk counts, allow-list summary and recent crawl runs |
| POST | `/v1/admin/refresh` | Trigger a guarded sitemap/crawl refresh |
| GET | `/v1/admin/sources` | List indexed documents and versions |
| POST | `/v1/admin/sources/{document_id}/retire` | Remove a source from the active generation while preserving rollback history; optional `reason` query parameter |
| GET | `/v1/admin/generations` | List index generations |
| POST | `/v1/admin/rollback/{generation_id}` | Reactivate an archived generation |
| POST | `/v1/admin/ingest` | Upload a public/synthetic/authorised file; multipart fields include `file`, `source_authorised=true`, and optional `metadata_json` |

Manual ingestion rejects the request unless the uploader confirms source permission. The confirmation is an operator assertion, not proof of permission; the operator remains responsible for obtaining approval.

## Widget embed illustration

```html
<script
  src="https://your-approved-host/widget/au-compass.js"
  data-api-base="https://your-approved-host/v1"
  defer>
</script>
```

The hostnames above are placeholders. A production embed requires AU Bank authorisation, an approved API origin, HTTPS, CORS/CSP review, version pinning and bank-side authentication/abuse controls. The existing website does not need to be rewritten in Python; it communicates with the FastAPI REST API through the JavaScript widget.
