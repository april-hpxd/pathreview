# Solution Plan: Issue #106

**Issue:** [#106 — Shared test fixture for a sample user profile is missing from `tests/fixtures/`](https://github.com/ascherj/pathreview/issues/106)

---

## Understand

### Root Cause
The `tests/fixtures/` directory does not exist in the repository. The fixture file `tests/fixtures/sample_profiles/basic_profile.json` is referenced by:
1. **The eval runner** (`scripts/run_evals.py:8`) — a TODO comment expecting to load "benchmark portfolios from `tests/fixtures/sample_profiles/`".
2. **The issue manifest** (`scripts/issues_manifest.json:G-01`) — the issue definition itself.

However, no code currently reads this fixture. The directory was either never created or deleted and not re-added.

**Why this matters:**
- The eval pipeline has no committed golden input to test against.
- Future integration tests would expect a stable, realistic sample portfolio to exercise ingestion → RAG → review.
- Without the fixture, `make eval` cannot load benchmark data.

**Expected behavior:**
- The fixture exists at `tests/fixtures/sample_profiles/basic_profile.json`.
- It contains a realistic portfolio: one GitHub username, one resume (filename + text), and two repositories.
- Each repo object has metadata keys that match what `RepoAnalyzer.parse()` expects.
- The fixture can be loaded via `json.load()` and fed through the ingestion pipeline without errors.

---

## Map

### Files I Will Create
1. **`tests/fixtures/sample_profiles/basic_profile.json`** — The fixture JSON file (NEW).

### Files I Will Inspect (to understand domain shape)
1. **`core/models/profile.py`** (line 19–56) — Defines `Profile` model: `github_username`, `resume_filename`, `resume_text`, `portfolio_url`.
2. **`core/models/ingested_source.py`** (line 17–54) — Defines `IngestedSource` model: `source_type` ∈ {`resume`, `readme`, `repo`, `web`}, `source_url`, `filename`.
3. **`ingestion/parsers/repo_analyzer.py`** (line 1–100) — Defines expected repo-metadata keys: `name`, `description`, `language`, `stargazers_count`, `forks_count`, `open_issues_count`, `readme_content`, `pushed_at`, `html_url`.
4. **`scripts/seed_db.py`** (line 70–375) — Contains realistic portfolio narrative (user1, user2, user3) to use as a model for biographical/project content.
5. **`tests/conftest.py`** (line 1–43) — Existing fixture patterns (`sample_resume_text`, `sample_readme_text`) to maintain consistency.
6. **`scripts/run_evals.py`** (line 1–16) — The intended consumer (unimplemented, but documents expected behavior).

### Files I Will Touch (possibly)
1. **`tests/conftest.py`** (OPTIONAL) — If maintainer wants a loader fixture, add a `@pytest.fixture` that loads and parses the JSON. Does NOT modify tests themselves.

---

## Plan

### Step 1: Author the JSON fixture (main deliverable)
**File:** `tests/fixtures/sample_profiles/basic_profile.json`

**Approach:**
- Create a realistic portfolio based on the narratives in `seed_db.py`.
- GitHub username: realistic but fictional (e.g., "janedoe", not a real person).
- Resume: markdown-formatted resume (short but substantive — 200–400 words).
- Two repositories:
  - **Repo 1:** Well-documented, has tests, has CI/CD, has a README. (e.g., "portfolio-tracker").
  - **Repo 2:** Less mature, minimal README, no CI, but functional. (e.g., "weather-app").
- Each repo object must include all keys that `RepoAnalyzer.parse()` reads:
  - `name`, `description`, `language`, `html_url`
  - `stargazers_count`, `forks_count`, `open_issues_count`
  - `pushed_at` (ISO 8601 with `Z` suffix)
  - `readme_content` (non-empty for repo 1, minimal or absent for repo 2)

**Source data:** Review `seed_db.py` user1's review (lines 130–160) for realistic project descriptions.

### Step 2: Validate the JSON structure
**Goal:** Ensure the fixture is well-formed and matches domain expectations.

**Validation steps:**
1. **Parse check:** `python -c "import json; json.load(open('tests/fixtures/sample_profiles/basic_profile.json'))"`
   - Must succeed without `JSONDecodeError`.
2. **Schema check:** Manually verify keys against models:
   - Top-level keys: `github_username`, `portfolio_url`, `resume`, `repositories`.
   - Resume keys: `filename`, `text`.
   - Each repo has: `name`, `description`, `language`, `html_url`, `stargazers_count`, `forks_count`, `open_issues_count`, `pushed_at`, `readme_content`.
3. **Parser check:** Load the fixture in a Python REPL and feed each repo through `RepoAnalyzer().parse()`:
   ```python
   from ingestion.parsers.repo_analyzer import RepoAnalyzer
   import json
   
   with open('tests/fixtures/sample_profiles/basic_profile.json') as f:
       fixture = json.load(f)
   
   analyzer = RepoAnalyzer()
   for repo in fixture['repositories']:
       result = analyzer.parse(json.dumps(repo))
       print(f"{repo['name']}: {result.metadata}")
   ```
   - Must not raise exceptions.
   - `has_readme`, `star_count`, `primary_language` should populate correctly.

### Step 3: Commit the fixture with a clear message
**Commit message:**
```
test(fixtures): restore sample-profile fixture with GitHub username, resume, and two repositories

- Create tests/fixtures/sample_profiles/basic_profile.json
- Include realistic portfolio: janedoe (fictional), Python resume, two repos (portfolio-tracker with tests and CI, weather-app minimal)
- Repo metadata includes language, stars, forks, README content, pushed_at timestamp
- Fixture can be loaded by eval runner and fed through RepoAnalyzer.parse() without errors

Fixes #106
```

### Step 4: (Optional) Add a loader fixture to conftest.py
**Only if the maintainer clarifies that a loader is needed.**

If adding a loader, create a pytest fixture that:
- Loads the JSON file
- Returns a dict or object suitable for test use
- Follows the pattern of `sample_resume_text` and `sample_readme_text`

Example:
```python
@pytest.fixture
def sample_profile() -> dict:
    """Load the sample profile fixture for testing."""
    import json
    with open('tests/fixtures/sample_profiles/basic_profile.json') as f:
        return json.load(f)
```

**Note:** This is a fixture definition, not a test, so it respects the "don't modify tests" constraint.

### Step 5: Run checks
```bash
make check       # Verify no linting/formatting issues
make eval        # Confirm eval runner loads without import errors
```

---

## Inputs & Outputs

### Inputs
- **Domain models** (`core/models/profile.py`, `ingested_source.py`): shape of expected fields.
- **Parser contracts** (`ingestion/parsers/repo_analyzer.py`): keys the parser reads.
- **Realistic narratives** (`scripts/seed_db.py`): inspiration for portfolio content.

### Outputs
- **File created:** `tests/fixtures/sample_profiles/basic_profile.json`
- **Content:** A JSON object with:
  - `github_username: "janedoe"` (fictional)
  - `portfolio_url: "https://janedoe.dev"` (realistic URL structure)
  - `resume.filename: "jane_doe_resume.md"`
  - `resume.text: "[markdown resume content]"`
  - `repositories: [repo1_dict, repo2_dict]`
    - repo1: portfolio-tracker (12 stars, 2 forks, has_readme=true, has_ci=true, has_tests=true)
    - repo2: weather-app (3 stars, 1 fork, has_readme=false or minimal, has_ci=false, has_tests=false)

### Validation output
- JSON parses  
- All required keys present
- RepoAnalyzer.parse() succeeds on each repo
- make check passes
- make eval runs without errors

---

## Risks & Unknowns

### Risk 1: Datetime format mismatch
**Description:** The `pushed_at` field must be ISO 8601 format with UTC timezone (e.g., `"2026-05-01T12:00:00Z"`). If the format is wrong, the eval runner or tests may fail when parsing dates.

**Mitigation:**
- Use `datetime.datetime.isoformat() + 'Z'` format in the JSON.
- Verify with `datetime.datetime.fromisoformat()` in a REPL.
- Reference: ISO 8601 is `YYYY-MM-DDTHH:MM:SSZ`.

### Risk 2: README content validation
**Description:** One repo has `readme_content` populated; one may not. The `RepoAnalyzer._detect_ci()` and `_detect_tests()` methods check the README for hints about CI/CD and tests. If the README is empty when it shouldn't be, these checks will fail.

**Mitigation:**
- Repo 1 (portfolio-tracker): include realistic README with sections like "## Testing" and "## CI/CD".
- Repo 2 (weather-app): keep README minimal to test the `has_readme=false` branch.
- Manually trace through `_detect_ci()` and `_detect_tests()` logic to confirm the expectations.

### Risk 3: Completeness of fixture
**Description:** The fixture should be self-contained (no external API calls to GitHub to fetch live data). If any part is missing, the eval pipeline has a gap.

**Mitigation:**
- All data is inline JSON — no external references.
- Both repos are complete objects (no "ID only" references).
- Resume text is inline, not a file path.

### Risk 4: Windows line endings
**Description:** On Windows, Git might auto-convert line endings (CRLF vs LF). If the JSON is committed with CRLF and the CI runs on Linux, the tests may see whitespace noise.

**Mitigation:**
- Check `.gitattributes` for `*.json` settings.
- Use `git config core.autocrlf` to verify behavior.
- If needed, explicitly commit with `git add --renormalize` to force LF.

### Risk 5: Unknown consumer expectations
**Description:** The issue says "multiple integration tests were skipped," but no such tests exist in `tests/integration/`. The fixture may need a different shape than I've designed.

**Mitigation:**
- Post a clarification on GitHub Issue #106 before finalizing the fixture.
- Ask: "Is the fixture shape I've planned aligned with how the eval runner or future tests will use it?"
- Be prepared to adjust keys or structure based on feedback.

---

## Edge Cases

### Edge Case 1: Minimal resume text
**Scenario:** A resume with only 100 words (very short).
**Expected behavior:** The fixture should still be valid. The chunker will create fewer chunks, but ingestion should succeed.
**Handling:** Include a realistic but concise resume in the fixture (250–400 words).

### Edge Case 2: Repository with no README
**Scenario:** Repo 2 (weather-app) has no `readme_content` or an empty string.
**Expected behavior:** `RepoAnalyzer._detect_ci()` and `_detect_tests()` should return `false`; `has_readme` should be `false`.
**Handling:** Set `"readme_content": ""` for repo 2 and confirm the parser logic handles empty strings.

### Edge Case 3: Repository with very high star count
**Scenario:** A repo with 10,000 stars (e.g., a popular open-source project).
**Expected behavior:** The metadata should still parse and display correctly (no overflow).
**Handling:** Keep star counts realistic but modest (< 1000) to avoid confusion, but test with a realistic count (e.g., 47 stars, as in seed_db.py).

### Edge Case 4: Portfolio URL that is a social platform
**Scenario:** `portfolio_url` is a GitHub profile URL, not a personal portfolio.
**Expected behavior:** The code should accept any valid URL.
**Handling:** Use a realistic portfolio URL (e.g., `https://janedoe.dev`) but note that alternative URLs are valid.

### Edge Case 5: Special characters in resume or repo description
**Scenario:** Resume or description contains quotes, newlines, or non-ASCII characters.
**Expected behavior:** JSON serialization handles escaping; parsers handle Unicode.
**Handling:** Avoid special characters in the fixture to keep it simple, but avoid underestimating downstream parsing — use realistic but simple ASCII text.

---

## Success Criteria

By the end of Week 8, the fixture should:
-   Be created at `tests/fixtures/sample_profiles/basic_profile.json`.
-   Parse without JSON errors.
-   Contain all required keys (github_username, resume, repositories).
-   Include two repos with realistic metadata.
-   Pass through `RepoAnalyzer.parse()` without exceptions.
-   Be committed with a clear, conventional commit message.
-   Be documented in `JOURNAL.md` Week 8 section.

---

## Open Questions for Maintainer

**Comment on Issue #106:**
> Before I finalize the fixture structure, I have one clarifying question:
>
> The issue says "Multiple integration tests were skipped," but `tests/integration/` is currently empty. Is the scope of this issue:
> 1. **Data-only:** Just restore `tests/fixtures/sample_profiles/basic_profile.json`?
> 2. **Data + loader:** Data file + a minimal loader fixture in `tests/conftest.py`?
>
> I'm planning for data-only, but I want to confirm before finalizing the shape.

(This question was raised in Week 7; confirmation will refine the scope of this week's work.)
