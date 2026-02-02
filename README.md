# -

[![Validate extracted JSON](https://github.com/haggishambel23-ui/-/actions/workflows/validate-extracted-json.yml/badge.svg)](https://github.com/haggishambel23-ui/-/actions/workflows/validate-extracted-json.yml)

---

## scripts/extract_fields.py 🔧

Extract meta tags, forms, and links from saved HTML files produced by headless fetches.

**Usage:**

```bash
python3 scripts/extract_fields.py [--no-per-file] [--slugify] [--out-dir PATH]
```

**Flags:**
- `--per-file` / `--no-per-file` — write one JSON per input file (default: enabled)
- `--slugify` — slugify per-file basenames for safe filenames (default: enabled)
- `--out-dir PATH` — where outputs are written (default: `artifacts/playwright`)

**Outputs:**
- `artifacts/playwright/extracted_fields.json` — consolidated results
- `artifacts/playwright/*_extracted.json` — per-page extracts (if enabled)

**CI:**
A GitHub Actions workflow is included to run the extractor and validate that generated JSON files parse correctly on push and pull requests.

**Content audit:**
The workflow also runs a content audit that checks per-page extracts for missing meta descriptions and pages with zero links. The audit prints a summary and will fail the job only if the number of issues exceeds configurable thresholds (environment variables `MAX_MISSING_DESC` and `MAX_ZERO_LINKS`, defaults: 5 each).
