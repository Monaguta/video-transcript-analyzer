# Video Transcript Analyzer - Data Schemas

This document describes the exact data structures used by the video-transcript-analyzer skill. All outputs from `scripts/process_video.py` follow these schemas.

## Output JSON Schema

### Complete Result (Mode 3)

```json
{
  "video_url": "string (https://...)",
  "platform": "tiktok|instagram",
  "video_id": "string (unique ID from platform)",
  "mode": "mode-1|mode-2|mode-3",
  "status": "success|failed",
  "processed_at": "ISO 8601 timestamp",

  "transcript": {
    "original": "string (original language transcript)",
    "language_detected": "string (ISO 639-1 code: en, zh, pt, es, etc.)",
    "language_probability": "float (0.0-1.0)",
    "duration": "float (seconds)",
    "chinese": "string (Chinese translation - mode 2/3 only)",
    "english": "string (English translation - mode 2/3 only)"
  },

  "analysis": {
    "category": "string (Tech Tutorial, Lifestyle, Product Demo, etc.)",
    "themes": ["string", "string", "string"],
    "tone": "string (Educational, Promotional, Hype, Tutorial, etc.)",
    "viral_factors": [
      "string (Factor 1: explanation)",
      "string (Factor 2: explanation)"
    ],
    "insights": [
      "string (Insight 1)",
      "string (Insight 2)"
    ],
    "content_summary": "string (one-sentence summary)",
    "hook_strength": "string (Strong/Medium/Weak - explanation)",
    "cta_effectiveness": "string (Strong/Medium/Weak - explanation)",
    "target_audience": "string (demographics, interests, skill level)",
    "replicability": "string (how easy to recreate)"
  },

  "metadata": {
    "uploader": "string (@username)",
    "title": "string (video title if available)",
    "duration_seconds": "float",
    "like_count": "integer",
    "comment_count": "integer"
  },

  "saved_files": {
    "json_path": "string (absolute path to JSON file)",
    "md_path": "string (absolute path to Markdown report)"
  }
}
```

### Mode 1 Result (Transcript Only)

Excludes `analysis` and translations in `transcript`.

### Mode 2 Result (Transcript + Translation)

Includes `transcript.chinese` and `transcript.english` but excludes `analysis`.

### Error Result

```json
{
  "video_url": "string",
  "status": "failed",
  "error": "string (error message)",
  "processed_at": "ISO 8601 timestamp"
}
```

## Evaluation Schema

Used in `evals/evals.json` for testing.

```json
{
  "skill_name": "video-transcript-analyzer",
  "evals": [
    {
      "id": "integer (unique)",
      "name": "string (descriptive name)",
      "prompt": "string (user's test prompt)",
      "expected_output": "string (description of expected result)",
      "mode": "mode-1|mode-2|mode-3",
      "platform": "tiktok|instagram",
      "assertions": [
        {
          "name": "string (descriptive assertion name)",
          "check": "string (what this assertion checks)",
          "type": "string (assertion type)",
          "field": "string (JSON field path, for field-based checks)",
          "extension": "string (file extension, for file checks)",
          "text": "string (text to look for, for content checks)",
          "min_count": "integer (minimum count, for count checks)"
        }
      ]
    }
  ]
}
```

### Assertion Types

- `file_exists`: Checks if a file was created
- `file_extension`: Checks if file has specific extension
- `file_count`: Checks minimum number of files created
- `json_field_exists`: Checks if JSON field exists
- `json_field_missing`: Checks if JSON field does NOT exist
- `output_contains`: Checks if output contains specific text
- `process_completes`: Checks if process didn't crash

## Grading Schema

Used by `agents/grader.md` for automated grading.

```json
{
  "run_id": "string (eval ID with configuration)",
  "eval_name": "string (descriptive name)",
  "assertions": [
    {
      "text": "string (assertion description)",
      "passed": "boolean",
      "evidence": "string (why it passed/failed)"
    }
  ],
  "overall_pass_rate": "float (0.0-1.0)"
}
```

## Benchmark Schema

Used for aggregating multiple test runs.

```json
{
  "skill_name": "string",
  "benchmark_timestamp": "ISO 8601 timestamp",
  "iterations": [
    {
      "iteration_id": "string (e.g., iteration-1)",
      "configuration": [
        {
          "name": "string (e.g., with_skill)",
          "evals": [
            {
              "eval_id": "integer",
              "eval_name": "string",
              "pass_rate": "float (0.0-1.0)",
              "total_tokens": "integer",
              "duration_ms": "integer"
            }
          ]
        }
      ]
    }
  ]
}
```

## File Naming Conventions

All output files follow these naming patterns:

**Video files:**
- Pattern: `{video_id}.mp4`
- Example: `DW6TUFwycas.mp4`

**JSON results:**
- Pattern: `{video_id}_analysis.json`
- Example: `DW6TUFwycas_analysis.json`

**Markdown reports:**
- Pattern: `{video_id}_report.md`
- Example: `DW6TUFwycas_report.md`

**Batch processing:**
- Directory: `{timestamp}_batch/`
- Individual files follow patterns above within the directory

## Language Codes

Used in `transcript.language_detected` field.

Common codes:
- `en`: English
- `zh`: Chinese
- `pt`: Portuguese
- `es`: Spanish
- `ja`: Japanese
- `ko`: Korean
- `fr`: French
- `de`: German
- `ru`: Russian
- `ar`: Arabic

Full ISO 639-1 standard: https://en.wikipedia.org/wiki/ISO_639-1

## Platform Identifiers

Used in `platform` field:
- `tiktok`: tiktok.com URLs
- `instagram`: instagram.com URLs (including reels)

## Mode Identifiers

Used in `mode` field:
- `mode-1`: Transcript only (no API calls)
- `mode-2`: Transcript + translation (requires OPENAI_API_KEY)
- `mode-3`: Full analysis with viral factors (requires OPENAI_API_KEY)

## Cost Estimation

Approximate costs per video (USD, using gpt-4o-mini):

**Mode 1**: $0.00 (local processing only)
**Mode 2**: $0.00015-0.00030 per video
**Mode 3**: $0.00030-0.00075 per video

Costs vary based on:
- Video duration (longer = more text to translate/analyze)
- Transcript length
- OpenAI API pricing at time of processing
