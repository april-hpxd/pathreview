# Issue #106 Reproduction Notes

## Problem Statement
Multiple integration tests depend on `tests/fixtures/sample_profiles/basic_profile.json`, which is currently missing. The entire `tests/fixtures/` directory does not exist.

## Reproduction Steps

### 1. Verify the fixture directory is missing
```bash
$ ls -la tests/fixtures
ls: cannot access 'tests/fixtures': No such directory
```

### 2. Search for references to the fixture
```bash
$ grep -rn "basic_profile\|sample_profiles" --include="*.py"
./scripts/run_evals.py:8: # 1. Load benchmark portfolios from tests/fixtures/sample_profiles/
./scripts/issues_manifest.json:1613-1620: [issue definition G-01]
```

### 3. Attempt to run eval suite (would consume fixture)
```bash
$ make eval
# Runs scripts/run_evals.py which has this TODO:
# "1. Load benchmark portfolios from tests/fixtures/sample_profiles/"
# Currently a no-op stub, but the intent is clear.
```

## What's Missing

The fixture file `tests/fixtures/sample_profiles/basic_profile.json` should contain:
- **GitHub username:** A realistic GitHub handle
- **Resume:** Markdown or text resume content
- **Two repositories:** With realistic metadata (language, star count, README content, last push date, etc.)

## Expected Structure (Based on Domain Models)

Per analysis of:
- `core/models/profile.py` — Profile model fields
- `core/models/ingested_source.py` — IngestedSource model fields
- `ingestion/parsers/repo_analyzer.py` — Repository metadata expected keys

The fixture should be a JSON object with:
```json
{
  "github_username": "<string>",
  "portfolio_url": "<url>",
  "resume": {
    "filename": "<string>",
    "text": "<string>"
  },
  "repositories": [
    {
      "name": "<string>",
      "description": "<string>",
      "language": "<string>",
      "html_url": "<string>",
      "stargazers_count": <integer>,
      "forks_count": <integer>,
      "open_issues_count": <integer>,
      "pushed_at": "<ISO 8601 datetime>",
      "readme_content": "<string>"
    },
    { ... }  // second repo
  ]
}
```

## Current Impact

1. **Eval runner is blocked** — `scripts/run_evals.py` cannot load benchmark profiles.
2. **Integration tests cannot run** — No golden input to test against.
3. **No schema violation** — The code doesn't fail; it just has nothing to load.

## Verification Approach

Once restored, the fixture will be validated by:
1. JSON parses without error: `python -c "import json; json.load(open('tests/fixtures/sample_profiles/basic_profile.json'))"`
2. Repo dicts can be fed through `RepoAnalyzer.parse()` without raising exceptions.
3. Keys match domain model expectations.
4. All required fields are present and realistic.
