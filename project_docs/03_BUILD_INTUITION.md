# Build Intuition

The reference PDF compared AIApply, LoopCV, and Dripify. The important insight was not to copy their UI. The useful part was their shared architecture.

## Reference Patterns Used

### AIApply Pattern

AIApply-style systems begin with a candidate profile and then tailor outputs to a job.

Used here as:

- resume parsing
- fact extraction
- skill detection
- evidence-backed apply plans
- no fabricated experience

### LoopCV Pattern

LoopCV-style systems repeatedly discover, dedupe, score, and track jobs.

Used here as:

- provider adapters
- search preferences
- job deduplication
- ranked match board
- SQLite search history

### Dripify Pattern

Dripify-style systems are orchestration products. They care about state, safety, and visibility.

Used here as:

- provider status notices
- explicit fallback behavior
- isolated secret handling
- future-ready guardrails for rate limits and queues

## Why Local First

The user needed something that works now, not only a diagram. A local-first design means:

- it runs without paid services
- secrets stay on the machine
- resume data does not need to leave the app
- external provider failures do not break the product

## Why Not Auto-Apply Yet

Auto-apply systems can accidentally submit wrong, stale, or unsupported information. This project stops at ranked opportunities and apply plans. That is the safer professional version for the first release.

The next layer would be a human-approved queue before any application submission.

## Main Product Principle

The app should answer this question:

```text
Given this candidate, which jobs are worth attention first, what is the evidence, and what should be improved before applying?
```
