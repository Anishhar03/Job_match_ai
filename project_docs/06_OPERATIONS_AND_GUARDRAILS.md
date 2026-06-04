# Operations and Guardrails

## Secret Handling

`.env` is ignored by Git. The tracked `.env.example` contains placeholders only.

The app masks the API key in the UI and sends it only to `JOBMATCH_PROVIDER_URL`.

The public RemoteOK adapter does not receive the key.

## Provider Reliability

Job providers can timeout, throttle, block, or return noisy data. The app handles this by:

- isolating providers behind adapters
- recording provider notices
- deduplicating jobs
- falling back to local sample jobs

## Resume Safety

The app parses and ranks. It does not submit applications. This avoids:

- accidental duplicate applications
- wrong form answers
- unsupported claims
- legal/eligibility mistakes

## Future Auto-Apply Guardrails

Before adding auto-apply, implement:

- explicit user approval per application
- idempotency keys per job
- per-provider rate limits
- blocked company lists
- audit logs
- manual review for demographic, legal, salary, sponsorship, and eligibility questions

## Verification Checklist

Run before pushing:

```powershell
python scripts\verify_project.py
python -m compileall app.py jobmatch scripts
```

Then open:

```text
http://localhost:8502
```
