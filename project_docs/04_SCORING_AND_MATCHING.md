# Scoring and Matching

Each job receives a fit score from 0 to 100. The score is intentionally explainable.

## Score Components

| Component | Purpose |
|---|---|
| Skills | Direct overlap between resume skills and job skills |
| Title | Alignment between target roles and job title/tags |
| Seniority | Whether role level seems appropriate for experience |
| Location | Remote/location compatibility |
| Signal | General resume-to-job keyword overlap |

## Penalties

Some job descriptions contain noisy AI or engineering terms even when the role is not technical. For example, a sales or executive-assistant job may mention AI tools in the company description.

To avoid false positives, the scorer applies a role-family penalty when:

- the search target is technical
- the title looks non-technical
- the match is driven by incidental body text

## Match Output

Every `MatchResult` includes:

- `score`
- `category`
- `matched_skills`
- `missing_skills`
- `reasons`
- `action_plan`
- `score_parts`
- `penalty`

## Apply Plan Logic

The apply plan is based on resume evidence:

- if skills match, lead with those skills
- if projects are detected, use the strongest project evidence
- if gaps exist, add honest context before applying
- tailor the cover-letter opening to the company and role

This follows the reference report's guardrail: do not generate unsupported claims.
