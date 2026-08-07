#!/usr/bin/env python3
"""Validate the basic_profile.json fixture against parser contracts."""

import json
import sys
from ingestion.parsers.repo_analyzer import RepoAnalyzer
from ingestion.parsers.resume_parser import ResumeParser

print("=" * 70)
print("FIXTURE VALIDATION: tests/fixtures/sample_profiles/basic_profile.json")
print("=" * 70)

try:
    with open('tests/fixtures/sample_profiles/basic_profile.json') as f:
        fixture = json.load(f)
except Exception as e:
    print(f"❌ Failed to load fixture: {e}")
    sys.exit(1)

# Validate required top-level keys
print("\n1. Top-level structure:")
required_top_level = ['github_username', 'portfolio_url', 'resume', 'repositories']
all_valid = True
for key in required_top_level:
    if key in fixture:
        value_preview = str(fixture[key])[:60]
        print(f"   ✅ {key}: {value_preview}")
    else:
        print(f"   ❌ {key}: MISSING")
        all_valid = False

if not all_valid:
    sys.exit(1)

# Validate resume structure
print("\n2. Resume validation:")
resume = fixture['resume']
required_resume = ['filename', 'text']
for key in required_resume:
    if key in resume:
        if key == 'text':
            print(f"   ✅ resume.{key}: {len(resume[key])} characters")
        else:
            print(f"   ✅ resume.{key}: {resume[key]}")
    else:
        print(f"   ❌ resume.{key}: MISSING")
        all_valid = False

# Test resume parser
try:
    parser = ResumeParser()
    result = parser.parse(resume['text'])
    print(f"   ✅ ResumeParser accepts markdown resume")
    detected = result.metadata.get('detected_sections', [])
    print(f"      - Detected sections: {len(detected)} found")
except Exception as e:
    print(f"   ❌ ResumeParser failed: {e}")
    all_valid = False

# Validate repositories
print("\n3. Repository validation:")
required_repo_keys = [
    'name', 'description', 'language', 'html_url',
    'stargazers_count', 'forks_count', 'open_issues_count',
    'pushed_at', 'readme_content', 'file_structure'
]

repos_valid = True
for i, repo in enumerate(fixture['repositories'], 1):
    repo_name = repo.get('name', 'UNNAMED')
    print(f"\n   Repo {i}: {repo_name}")

    # Check required fields
    repo_all_present = True
    for key in required_repo_keys:
        if key in repo:
            if key in ['readme_content', 'description', 'file_structure']:
                preview = str(repo[key])[:40].replace('\n', ' ')
                print(f"      ✅ {key}: {preview}...")
            else:
                print(f"      ✅ {key}: {repo[key]}")
        else:
            print(f"      ❌ {key}: MISSING")
            repo_all_present = False
            repos_valid = False

    # Test RepoAnalyzer
    if repo_all_present:
        try:
            analyzer = RepoAnalyzer()
            result = analyzer.parse(json.dumps(repo))
            meta = result.metadata
            print(f"      ✅ RepoAnalyzer.parse() succeeded")
            print(f"         - has_readme: {meta['has_readme']}")
            print(f"         - has_tests: {meta['has_tests']}")
            print(f"         - has_ci: {meta['has_ci']}")
            print(f"         - star_count: {meta['star_count']}")
            print(f"         - primary_language: {meta['primary_language']}")
        except Exception as e:
            print(f"      ❌ RepoAnalyzer.parse() failed: {e}")
            repos_valid = False

# Final report
print("\n" + "=" * 70)
if all_valid and repos_valid:
    print("✅ ALL VALIDATIONS PASSED")
    print("=" * 70)
    sys.exit(0)
else:
    print("❌ VALIDATION FAILED")
    print("=" * 70)
    sys.exit(1)
