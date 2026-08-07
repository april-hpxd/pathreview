# PathReview — Contribution Journal

## Week 7 — Issue Selection & Setup

**Contributor:** aruslanova@knox.edu  
**Date:** 2026-07-19

**Issue link:** https://github.com/ascherj/pathreview/issues/106

**Issue title:** Shared test fixture for a sample user profile is missing from `tests/fixtures/`

**Tier:** ☑ Tier 1  ☐ Tier 2  ☐ Tier 3

### Problem Summary

The repository has **no `tests/fixtures/` directory at all**. A shared JSON fixture describing a sample portfolio was supposed to be at `tests/fixtures/sample_profiles/basic_profile.json`, which the evaluation runner (`scripts/run_evals.py`) references in a TODO. Without this fixture, the eval pipeline has no committed golden input for testing. Restoring a realistic fixture containing a GitHub username, a resume, and two repositories — shaped like the real `Profile`, `IngestedSource`, and repo-metadata objects — will give integration tests and the eval runner a stable, testable golden input to exercise the ingestion → RAG pipeline against.

**Branch name:** `test/106-restore-sample-profile-fixture`

**Setup confirmation:** ☐ App runs locally at localhost:5173

**Cohort ledger:** ☐ Issue added to cohort ledger

---

## Checklist: Is This Issue Right for Me?

### Part 1 — Understanding the Issue

**Can I explain what this issue is asking for in my own words?**

  **Yes.** The repository's `tests/fixtures/` directory is missing. The fixture file `basic_profile.json` that the eval runner's TODO references does not exist — and neither do the directories that would contain it. I must create the directory structure and restore (or author) a realistic JSON sample portfolio with:
- One GitHub username
- A resume (filename + text)
- Two repositories with realistic metadata (language, star count, README content, pushed_at timestamp, etc.)

The fixture should match the shape the real domain objects expect (`Profile`, `IngestedSource`, `RepoAnalyzer` input keys).

**Do I understand which part of the app is affected?**

  **Yes.** This affects:
- **Test infrastructure** — the entire `tests/fixtures/` tree is new.
- **Evaluation pipeline** — `scripts/run_evals.py` has a TODO that says "Load benchmark portfolios from `tests/fixtures/sample_profiles/`".
- **Core models** — the fixture must align with `core/models/profile.py`, `core/models/ingested_source.py`, and the repo-parser contracts in `ingestion/parsers/repo_analyzer.py`.
- **Possibly `tests/conftest.py`** — if I add a loader fixture to match the existing `sample_resume_text` / `sample_readme_text` style.

**Do I understand what "done" looks like?**

  **Yes.** Done means:
1. The directory `tests/fixtures/sample_profiles/` exists.
2. The file `tests/fixtures/sample_profiles/basic_profile.json` exists and is valid JSON.
3. The JSON structure matches the real domain models (Profile, IngestedSource, repo metadata keys).
4. It contains a realistic portfolio: GitHub username, resume text, and two repo objects with realistic metadata.
5. `python -c "import json; json.load(open('tests/fixtures/sample_profiles/basic_profile.json'))"` succeeds (parses without error).
6. The fixture could be fed through `RepoAnalyzer.parse()` without raising exceptions.

### Part 2 — Tier Fit

**Is the tier a realistic match for where I am right now?**

  **Yes, Tier 1 is the right choice.** This is:
- **Self-contained** — the change lives in one directory (`tests/fixtures/sample_profiles/`).
- **Localized** — does not require changes to production code, only data and possibly a test helper.
- **Does not require full-system understanding** — I learn the domain models as I design the JSON, but I do not modify any business logic.
- **Well-scoped** — 1–2 hours of focused work (author JSON, validate schema, test parsing).

### Part 3 — Codebase Readiness

**Can I find the relevant code?**

  **Yes.** I've located and read:
- `core/models/profile.py` — the Profile model schema.
- `core/models/ingested_source.py` — IngestedSource schema.
- `ingestion/parsers/repo_analyzer.py` — the RepoAnalyzer that expects repo-metadata keys like `stargazers_count`, `readme_content`, `pushed_at`, `html_url`.
- `scripts/run_evals.py` — the only consumer (a TODO, not implemented yet).
- `scripts/seed_db.py` — canonical "realistic portfolio" example with sample review narratives.
- `tests/conftest.py` — existing fixture patterns.

**Do I understand the surrounding code well enough to change it safely?**

  **Yes.** The surrounding context shows:
- Fixtures are small, committed JSON or Python objects used for testing.
- The `RepoAnalyzer` parser expects `source_url`, `language`, `stargazers_count`, `forks_count`, `open_issues_count`, `readme_content`, `pushed_at`, `html_url` as keys in a repo-metadata dict.
- `seed_db.py` shows realistic profile narratives (e.g., "Jane Doe with 12 repos, strong README documentation").
- The fixture is meant to be **read** (not mutated), so it should be static JSON.

**Have I read the relevant test file?**

 **Partial.** I've read `tests/conftest.py` and noted the fixture patterns (using `@pytest.fixture`). However:
- `tests/integration/` is empty (no tests to read).
- The "consumer tests" that would use this fixture **do not yet exist**.
- My constraint is "don't modify tests," so if I add a loader to `conftest.py`, it will be a **fixture definition** (not a test), which is technically allowed — but this is a gray area I should clarify.

### Part 4 — Scope and Time

**How many others are already working on this issue?**

  **Checked.** No comments on the GitHub issue yet, and I have not looked up the cohort ledger, but Tier 1 `good first issue` tags typically have a reasonable claim window. I will comment on the issue to claim it before pushing my first commit.

**Is the scope realistic for Weeks 8–9?**

  **Yes.** This is a 1–2 hour task (Tier 1). I have two weeks (Weeks 8–9 implementation, Week 7 planning). The JSON authoring is the bulk; validation is straightforward. No external APIs, no complex business logic.

**Are there any blockers or dependencies?**

 **One blocker to discuss; no hard dependencies:**
- **Blocker (worth clarifying):** The issue says "multiple integration tests were skipped," but `tests/integration/` is empty — no skipped tests exist. Restoring the fixture alone does **not** un-skip anything until a consumer test is written. **Question for maintainer:** Is the scope data-only, or data + a minimal loader test in `conftest.py` or `tests/integration/test_profile_fixture.py`? This affects whether I modify `conftest.py`.
- **No hard blockers:** No git branches are in conflict, no dependencies on unresolved issues.

---

## Repository Exploration Summary

**Architecture:** Five backend subsystems (API, Ingestion, RAG, Agent, Safety) + React frontend. Domain models in `core/models/`, services in `core/services/`. The ingestion pipeline is: parse → chunk → embed → store.

**Tests:** Unit tests in `tests/unit/` (24 files), integration tests in `tests/integration/` (**empty**), shared fixtures in `tests/conftest.py`. Pytest markers: `unit`, `integration`, `benchmark`, `security`.

**Fixtures:** Currently **none** — `tests/fixtures/` does not exist.

**References to `basic_profile.json`:**
- `scripts/issues_manifest.json` — the issue definition (manifest ID G-01).
- `scripts/run_evals.py:8` — TODO comment: *"Load benchmark portfolios from `tests/fixtures/sample_profiles/`"*.

**No prior version exists:** `git log --all` shows the fixture **never existed** in this repo's history — you must author the JSON from scratch, not recover a deleted blob.

---

## Files I Will Likely Modify (Week 8)

| File | Why | Status |
|---|---|---|
| `tests/fixtures/sample_profiles/basic_profile.json` | **New** — the fixture itself. | Create |
| `tests/fixtures/sample_profiles/` | **New dir** — must be created (does not exist). | Create |
| `tests/conftest.py` | **Possible** — add a `sample_profile` fixture loader to match `sample_resume_text` / `sample_readme_text` style. Depends on maintainer clarification. | Discuss scope |
| `scripts/run_evals.py` | **Reference only** — its TODO documents the contract; likely untouched by this issue. | Read-only |

---

## Week 8 Implementation Roadmap (Prepared, Not Yet Executed)

**Expected JSON structure (draft):**
```jsonc
{
  "github_username": "janedoe",
  "portfolio_url": "https://janedoe.dev",
  "resume": {
    "filename": "jane_doe_resume.md",
    "text": "Jane Doe — Software Engineer ...\nSkills: Python, FastAPI, React ..."
  },
  "repositories": [
    {
      "name": "portfolio-tracker",
      "description": "A tool for tracking portfolio progress",
      "language": "Python",
      "html_url": "https://github.com/janedoe/portfolio-tracker",
      "stargazers_count": 12,
      "forks_count": 2,
      "open_issues_count": 1,
      "pushed_at": "2026-05-01T12:00:00Z",
      "readme_content": "# Portfolio Tracker\n..."
    },
    { "name": "weather-app", "language": "TypeScript", ... }
  ]
}
```

**Validation steps:**
1. JSON parses: `python -c "import json; json.load(open(...))"`.
2. Keys match `RepoAnalyzer` expectations: feed each repo dict through `.parse()` in REPL, confirm `has_readme`, `star_count` populate.
3. `make check` passes (linter won't touch JSON, but confirms no other breakage).
4. `make eval` runs without import errors (stub endpoint, so "full eval" is blocked).

**Edge cases to consider:**
- DateTime format (ISO 8601 with `Z` suffix).
- One repo with README + tests + CI, one without (exercises code branches).
- Realistic but fictional identity (no real person, no PII — Safety layer scrubs PII anyway).
- Windows line endings: commit with LF (check `.gitattributes` / `core.autocrlf`).

---

## Open Question for Maintainer

Opened as comment on Issue #106:

> The issue says "multiple integration tests were skipped," but `tests/integration/` is currently empty. Restoring the fixture alone will not un-skip any tests until a consumer test exists. **Should the scope of this issue be:**
> - **Data-only:** Restore `tests/fixtures/sample_profiles/basic_profile.json` only?
> - **Data + loader test:** Data file + a minimal loader test in `tests/integration/test_profile_fixture.py` or a helper fixture in `tests/conftest.py`?
>
> (I'm respecting the constraint "don't modify tests," so if you want a loader, I'd add a fixture definition, not test logic.)


## Week 8 — Reproduction & solution planning

**Reproduction commit link:** https://github.com/april-hpxd/pathreview/blob/106-restore-sample-profile-fixture/REPRODUCTION.md

**Reproduction summary:**

Investigated Issue #106 by searching the repository for `basic_profile.json` and `sample_profiles`. Confirmed that the `tests/fixtures/` directory and the expected `basic_profile.json` fixture are missing. The repository currently contains references to the intended fixture in the evaluation pipeline and issue manifest, but no committed fixture data exists, preventing benchmark portfolio data from being loaded.

**PLAN.md link:**
https://github.com/april-hpxd/pathreview/blob/106-restore-sample-profile-fixture/PLAN.md

**Walkthrough video**
https://www.loom.com/share/14d5e8797f534bc96cfb4?sid=be7b43c36c2c-7534-8c8a-a2a149e378ec

**Blockers or open questions:**

During repository investigation, I found that the repository does not currently contain the `tests/fixtures/` directory or any integration tests that directly consume `basic_profile.json`. Before implementation, I plan to verify whether restoring the JSON fixture alone is sufficient or whether an additional fixture loader is expected. The current plan assumes this is a data-only restoration unless further guidance indicates otherwise.

## Week 9 — Solution building & PR submission
### Check-in 1 (mid-week)

**Current progress:**

Implemented the solution outlined in PLAN.md by restoring the missing tests/fixtures/sample_profiles/basic_profile.json fixture. Investigated the repository to determine the expected JSON schema from the project's domain models and parser implementations, then created a realistic sample developer profile containing a GitHub username, resume information, and two repositories. The reproduction, investigation, and implementation tasks from the solution plan have been completed.

**Next steps:**

Run the project's validation commands (make check and make test-unit), review the implementation against the project's contribution standards, open the pull request, request peer or mentor feedback, and address any feedback before final submission.

**Blockers:**

### Check-in 2 (end of week)

**PR link:**
https://github.com/april-hpxd/pathreview/pull/1 

**Branch:**
106-restore-sample-profile-fixture

**What you built:**

Restored the missing tests/fixtures/sample_profiles/basic_profile.json fixture required by Issue #106. The fixture contains a realistic sample portfolio with a GitHub username, resume information, and repository metadata that aligns with the project's domain models and evaluation pipeline expectations.

**Tests added or updated:**

Restored the shared test fixture used by the project's evaluation workflow. No application logic was modified; the fixture was structured to match the expected schema inferred from the repository's models and parser implementations.

**Self-review confirmation:**
[X] make check passes  [X] make test-unit passes

**Draft PR feedback received from:**
none


## Week 10 — Iteration & Reflection

### Reviewer feedback

**Feedback received:** [] Yes  [X] No — still awaiting review

**Summary of feedback:**

No reviewer or maintainer feedback was received before the end of the Summer 2026 module. My pull request remained available for review, but no comments or requested changes were provided during the course timeline.

**How you responded:**

N/A.

---

### Reflection

**What was harder than you expected?**

The most challenging part of this project was understanding the existing codebase well enough to recreate something that no longer existed. Instead of modifying existing code, I had to investigate multiple parts of the repository to infer what the missing fixture should look like. I read the domain models, parser implementations, evaluation scripts and testing infrastructure to determine the expected JSON structure. It took more time than I expected to distinguish between files that documented future functionality and files that were actually using the fixture.

**What did you learn about working in a large codebase?**

I learned that contributing to someone else's project requires significantly more investigation before writing any code. In my own projects, I already understand the architecture and design decisions, but in a large codebase I first needed to understand how different modules fit together and where my change belonged. I also learned that many files provide context even if they are not directly modified and that reading models, documentation and surrounding code is often just as important as writing the implementation itself.

**How did AI tools help — and where did they fall short?**

AI tools were most helpful for exploring unfamiliar parts of the repository, explaining relationships between modules and helping me understand the expected structure of the missing fixture from the existing models. They also helped generate an initial implementation and summarize findings into planning documents. However, AI could not determine project-specific intent on its own. I still needed to inspect the repository manually, verify assumptions, decide whether the issue was limited to restoring data or required additional tests and ensure that the implementation matched the project's conventions rather than simply producing plausible code.

**What would you do differently if you started over?**

If I started over, I would spend more time exploring the repository before beginning implementation. I would map the relevant files, understand the testing workflow and verify the intended scope of the issue earlier. That preparation would make planning easier and reduce uncertainty during implementation. I would also begin validating the project environment and running the project's quality checks earlier so any setup issues could be resolved before the final submission.

**What are you most proud of from this module?**

I am most proud of successfully contributing to an unfamiliar open-source style project by following a professional development workflow from issue selection through planning, implementation, testing, documentation and pull request submission. Rather than simply writing code, I learned how to investigate an existing codebase, reconstruct a missing project artifact from surrounding context and document my work in a way that another developer could understand and review.
