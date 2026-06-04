# Workflow

JobMatch AI follows a resume-first workflow. The system does not start by blindly listing jobs. It starts by converting the candidate resume into structured signals, then uses those signals to rank opportunities.

## User Workflow

1. The user opens the Streamlit app.
2. The app loads a default resume path from `.env`, or the user uploads a PDF/text resume.
3. The resume parser extracts candidate facts:
   - name
   - contact details
   - skills
   - role evidence
   - projects
   - education
   - estimated years of experience
4. The user enters target roles, location, remote preference, result count, and minimum score.
5. The provider layer fetches jobs from:
   - a custom authenticated API if `JOBMATCH_PROVIDER_URL` is configured
   - RemoteOK as a public remote-job source
   - local sample jobs when external providers fail or return no usable results
6. The scorer compares the candidate profile with each normalized job.
7. The UI shows ranked cards with:
   - score
   - category
   - score breakdown
   - matched skills
   - missing skills
   - reasons
   - apply plan
8. The run is saved in SQLite.
9. The user can download ranked matches as CSV.

## System Workflow

```text
Resume PDF/Text
    -> extract text
    -> parse CandidateProfile

Search Preferences
    -> call job providers
    -> normalize JobPosting records
    -> dedupe results

CandidateProfile + JobPosting
    -> score skills, title, seniority, location, and keyword overlap
    -> apply role-family penalties
    -> create MatchResult

MatchResult
    -> render dashboard
    -> save search run and match history
    -> export CSV
```

## Why This Workflow

The reference analysis showed that strong products like AIApply and LoopCV do not treat a job search as a raw keyword lookup. They normalize profiles, normalize jobs, score fit, preserve evidence, and keep a history of actions. This app implements that same shape locally.
