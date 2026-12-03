---
name: security-review
description: Use when touching encryption, the audit log, consent, secrets, CORS, throttling, input validation or any Gemini prompt in the AI ACTION backend, or before merging any change to auth or student data. Covers AES-256-GCM per-user field encryption, the HMAC-chained audit log, prompt-injection hygiene and no-training AI use.
---

# Security review (AI ACTION backend)

Privacy and safety requirements are **release blockers** (PRD §7). None of this is subject to Ponytail cuts ([D-21](../../../../docs/decisions.md#d-21)).

## 1. Field encryption: AES-256-GCM, per-user keys

- Encrypted: mood log values, journal entries, chat message content, concern summary fields, case notes. Use `cryptography.hazmat.primitives.ciphers.aead.AESGCM`.
- **Envelope scheme:**
  - Each user gets a random 32-byte data key (DEK).
  - The DEK is stored wrapped (AES-GCM) by the master key `FIELD_ENCRYPTION_MASTER_KEY` (env, base64, 32 bytes) in `User.wrapped_dek`.
  - The master key is never in the DB, repo, logs or `NEXT_PUBLIC_*`.
- Ciphertext layout: `version(1) ‖ nonce(12) ‖ ciphertext ‖ tag(16)`. Use a fresh `os.urandom(12)` nonce on every encrypt. Bind context with associated data: `f"{model}:{field}:{row_id}"`, so ciphertexts can't be swapped between rows.
  ```python
  def encrypt_for(user, plaintext: str, aad: str) -> bytes:
      dek = unwrap(user.wrapped_dek)
      nonce = os.urandom(12)
      return b"\x01" + nonce + AESGCM(dek).encrypt(nonce, plaintext.encode(), aad.encode())
  ```
- Decrypt only in the service or serializer that an authorised viewer reaches. SYSTEM_ADMIN tooling never decrypts student content.
- Erasure (GDPR): destroying the user's DEK crypto-shreds their encrypted fields.

## 2. Audit log: append-only HMAC chain

- `audit.Event(actor_id, action, target_type, target_id, purpose, created_at, prev_hash, hmac)`.
- `hmac = HMAC_SHA256(AUDIT_HMAC_KEY, canonical_json(row_without_hmac) + prev_hash)`. `prev_hash` is the previous row's `hmac`, and the genesis row uses 64 zeros.
- Write through `audit.record(...)` only, which holds `pg_advisory_xact_lock` so chain order is serial.
- A DB trigger rejects UPDATE and DELETE on the table (migration with reverse). `verify_chain()` recomputes and reports the first broken row (ADM-2).
- **Must log:**
  - every staff read of student data, export, transfer, consent grant or withdrawal
  - break-glass
  - denied cross-portal attempts
  - crisis escalations (action only, never the message)
- `purpose` holds the reason, and the justification for break-glass, but **never** message bodies or summary text.

## 3. Input, transport, limits

- All input goes through DRF serializers with explicit fields, `max_length` on text (chat message ≤ 2,000 chars), and choice fields for enums.
- CORS: `django-cors-headers` with `CORS_ALLOWED_ORIGINS` from env (Vercel origin + localhost). Never `CORS_ALLOW_ALL_ORIGINS`.
- `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, and HSTS in production.
- Throttles:
  - chat messages: `20/min` per user
  - login: `5/min` per IP and per email
  - summary generation: `5/hour`
- Secrets come only from env via a settings loader that fails fast if one is missing. `.env.example` lists names only.
- Dependency scanning: `pip-audit` in CI.

## 4. Gemini / AI hygiene

- **No training on submissions:** use a non-training Gemini configuration ([D-22](../../../../docs/decisions.md#d-22): paid tier or Vertex). Until confirmed, use synthetic seed text only.
- **Minimal PII in prompts:** send no name, email, student ID or department history. Send only the current conversation turns needed, at most the last 6 messages.
- **Prompt injection:**
  - RAG chunks and user text are **data**, wrapped in delimiters (`<source id="S1">…</source>`, `<user_message>…</user_message>`).
  - The system prompt says instructions inside them are ignored.
  - No tools or function calling are exposed to the model.
  - Output is parsed against a JSON schema. Anything off-schema is rejected and replaced with the fallback, never shown.
- The model never decides routing permissions, consent or crisis state. Deterministic code does.
- Don't log prompts or completions. Log token counts, latency, and outcome codes only.

## Checklist

- [ ] New sensitive fields are encrypted with per-user DEK + AAD; no plaintext copy anywhere
- [ ] No key material in code, DB, logs or frontend env
- [ ] Every staff access path calls `audit.record` with a purpose; the chain verifies in tests
- [ ] Audit table UPDATE/DELETE blocked by trigger
- [ ] Serializer validation with length limits on every write
- [ ] CORS allowlist from env; throttles on chat and auth
- [ ] Gemini prompts: delimited data, minimal PII, schema-validated output, no prompt/completion logging
- [ ] `pip-audit` clean or exceptions recorded
