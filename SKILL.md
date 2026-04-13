---
name: video-transcript-analyzer
description: Transcribe, translate, and analyze TikTok and Instagram videos. MUST use this skill whenever the user asks to download, transcribe, translate, or analyze TikTok or Instagram videos (Reels). Also trigger for batch video analysis, content research from social platforms, or when users share TikTok/Instagram URLs and want to extract text/audio content or understand viral factors. This includes phrases like "analyze this video", "transcribe and translate", "get the captions", "what makes this viral", "研究这个视频", "视频分析", "提取字幕", or any request involving TikTok/Instagram video content extraction.
---

# Video Transcript Analyzer

Automatically transcribe, translate, and analyze TikTok and Instagram Reels videos. Use the bundled `scripts/process_video.py` script for all processing to ensure consistent output format.

## When to Use This Skill

Trigger this skill whenever users:
- Share TikTok or Instagram URLs
- Ask to transcribe, translate, or analyze social media videos
- Want to extract captions/subtitles from videos
- Need to understand what makes a video viral
- Request batch processing of multiple videos
- Mention "video analysis", "content research", "竞品分析", or similar

## Quick Start

The bundled script at `scripts/process_video.py` handles the complete workflow:

```bash
python scripts/process_video.py <url> <mode> <output_dir>
```

**Modes:**
- `mode-1`: Transcript only (FREE, no API calls)
- `mode-2`: Transcript + Translation (~$0.0003/video)
- `mode-3`: Full analysis with viral factors (~$0.00075/video)

## How It Works

### Step 1: Detect User Intent

Analyze the user's request to determine which mode they need:

**Mode 1 (just transcript):**
- User says: "Just transcribe", "Only need transcript", "只要字幕", "只要转录"
- Keywords: "transcribe only", "no analysis", "不要分析", "只要文字"

**Mode 2 (transcript + translation):**
- User says: "Transcribe and translate", "Need Chinese translation", "转录并翻译"
- Keywords: "translate", "翻译", "bilingual", "双语"

**Mode 3 (full analysis - default):**
- User says: "Analyze this video", "What makes it viral?", "分析爆点", "完整分析"
- Keywords: "analyze", "viral", "analysis", "分析", "爆点", "洞察"

**Batch processing:**
- User provides multiple URLs
- Phrases like "these videos", "batch", "批量", "这些视频"

### Step 2: Download Video

Use `yt-dlp` to download the video:
```bash
yt-dlp -f best "<url>" -o "%(id)s.%(ext)s"
```

**Why yt-dlp?** It's the most reliable tool for downloading from TikTok and Instagram, handling authentication and format conversion automatically.

### Step 3: Transcribe Audio

Use the bundled `scripts/process_video.py` which uses `faster-whisper`:
- Model size: `small` (balances speed and accuracy)
- Device: `cpu` with `int8` compute type (works everywhere)
- Auto-detects language from audio

**Why faster-whisper?** It's 4x faster than original Whisper with similar accuracy, and runs locally without API costs.

### Step 4: Process According to Mode

**Mode 1**: Return just the transcript with detected language
**Mode 2**: Add Chinese and English translations using OpenAI API
**Mode 3**: Add comprehensive content analysis including:
- Viral factors (what makes it engaging)
- Target audience (who is this for)
- Content category and themes
- Hook strength and CTA effectiveness
- Actionable insights

### Step 5: Save Results

Always save results in BOTH formats:
1. **JSON** (`{video_id}_analysis.json`) - For programmatic use
2. **Markdown** (`{video_id}_report.md`) - For human reading

See `scripts/process_video.py` for the exact output structure. The script generates both formats automatically.

## Output Format

The bundled script ensures consistent output across all invocations:

```json
{
  "video_url": "...",
  "platform": "tiktok|instagram",
  "video_id": "...",
  "mode": "mode-1|mode-2|mode-3",
  "transcript": {
    "original": "Original language transcript",
    "language_detected": "en|zh|pt|...",
    "chinese": "中文翻译 (mode 2/3)",
    "english": "English translation (mode 2/3)"
  },
  "analysis": {
    "category": "...",
    "themes": ["...", "..."],
    "viral_factors": ["...", "..."],
    "target_audience": "...",
    "insights": ["...", "..."]
  },
  "metadata": {
    "uploader": "...",
    "duration_seconds": 35.6,
    "like_count": 1000,
    "processed_at": "2026-04-13T..."
  }
}
```

## Batch Processing

For multiple URLs, process them in parallel (max 3-5 concurrent transcriptions due to CPU usage):

```python
import asyncio

async def process_batch(urls, mode, output_dir):
    tasks = [process_video(url, mode, output_dir) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

**Why limit concurrency?** Whisper transcription is CPU-intensive. More than 5 concurrent transcriptions will slow down all processes.

## Error Handling

The bundled script handles common errors gracefully:

1. **Private/deleted videos**: Skip with clear error message, don't crash
2. **No audio track**: Return empty transcript with warning
3. **API failures**: Log error but return partial results if possible
4. **Language detection fails**: Default to English and continue

**Why graceful degradation?** Users often process batches where some videos might fail. It's better to get 9/10 results than to crash on one bad URL.

## Best Practices

1. **Use the bundled script** - Don't reimplement the workflow. The script handles edge cases and ensures consistent output.

2. **Show progress** - When processing multiple videos, display which video is currently being processed.

3. **Save intermediate files** - Downloaded videos and raw transcripts are saved automatically by the script.

4. **Cache results** - The script generates files with `{video_id}` in the name. Check if results already exist before reprocessing.

5. **Validate URLs** - Check that URLs are from tiktok.com or instagram.com before attempting download.

## Dependencies

- `yt-dlp` - Video downloader
- `faster-whisper` - Local transcription (no API costs)
- `openai` - Translation and analysis (mode 2/3 only)
- `python >= 3.10` - Script runtime
- `ffmpeg` - Required by yt-dlp for audio processing

Install with:
```bash
pip install yt-dlp faster-whisper openai
```

## Example Workflows

See `evals/evals.json` for test cases covering all modes and edge cases.

**Example 1 - Mode 3 (Full Analysis):**
```
User: "分析这个Instagram视频的内容和爆点：https://www.instagram.com/p/ABC123/"

Action:
1. Detect: User wants full analysis (Chinese request, mentions "爆点")
2. Run: python scripts/process_video.py <url> mode-3 ./output
3. Output: JSON + Markdown saved to ./output
4. Report: Show file locations and key insights
```

**Example 2 - Mode 2 (Translation):**
```
User: "Transcribe and translate this TikTok: https://www.tiktok.com/@user/video/123"

Action:
1. Detect: User wants translation (says "transcribe and translate")
2. Run: python scripts/process_video.py <url> mode-2 ./output
3. Output: Transcript with Chinese + English
4. Report: Show translation results
```

**Example 3 - Batch Processing:**
```
User: "批量分析这些视频，只要转录：url1 url2 url3"

Action:
1. Detect: Mode 1 (says "只要转录"), multiple URLs
2. Run: Process each URL in parallel with mode-1
3. Output: Individual result files for each video
4. Report: Summary of all processed videos with any errors
```

## Troubleshooting

See `scripts/process_video.py` source code for detailed implementation. Common issues:

- **OPENAI_API_KEY not set** → Required for mode 2/3. User must set this environment variable.
- **Video download fails** → Video might be private, deleted, or region-locked. Script will log error and continue.
- **Transcription is slow** → First run downloads Whisper model (~500MB). Subsequent runs are faster.
- **Out of memory** - Reduce batch size or use a smaller Whisper model (`base` instead of `small`).
