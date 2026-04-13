#!/usr/bin/env python3
"""
Video Transcription and Analysis Script
Supports TikTok and Instagram Reels
"""

import sys
import json
import asyncio
import subprocess
from pathlib import Path
from datetime import datetime
from faster_whisper import WhisperModel
from openai import AsyncOpenAI

# Configuration
WHISPER_MODEL = "small"  # Options: base, small, medium, large
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"
OPENAI_MODEL = "gpt-4o-mini"

async def download_video(url: str, output_dir: Path) -> dict:
    """Download video using yt-dlp"""
    print(f"📥 Downloading: {url}")

    output_path = output_dir / "video.mp4"
    result = subprocess.run([
        "yt-dlp",
        "-f", "best",
        url,
        "-o", str(output_path),
        "--no-playlist"
    ], capture_output=True, text=True)

    if result.returncode != 0:
        return {"success": False, "error": result.stderr}

    # Get video info
    info_result = subprocess.run([
        "yt-dlp",
        "-J",
        url
    ], capture_output=True, text=True)

    video_info = {}
    if info_result.returncode == 0:
        info = json.loads(info_result.stdout)
        video_info = {
            "id": info.get("id"),
            "title": info.get("title"),
            "duration": info.get("duration"),
            "uploader": info.get("uploader")
        }

    return {
        "success": True,
        "path": str(output_path),
        "info": video_info
    }

def transcribe_video(video_path: str) -> dict:
    """Transcribe video audio using faster-whisper"""
    print("🎙️  Transcribing...")

    model = WhisperModel(
        WHISPER_MODEL,
        device=WHISPER_DEVICE,
        compute_type=WHISPER_COMPUTE_TYPE
    )

    segments, info = model.transcribe(video_path)

    transcript_parts = []
    full_text = []

    for segment in segments:
        text = segment.text.strip()
        start = segment.start
        end = segment.end
        transcript_parts.append({
            "start": start,
            "end": end,
            "text": text
        })
        full_text.append(text)

    return {
        "language": info.language,
        "language_probability": info.language_probability,
        "segments": transcript_parts,
        "full_text": " ".join(full_text)
    }

async def translate_text(text: str, source_lang: str) -> dict:
    """Translate text to Chinese and English"""
    print("🌐 Translating...")

    client = AsyncOpenAI()

    prompt = f"""Translate this text to both Chinese (natural, social media style) and English (casual, authentic). Preserve the original meaning and tone.

Original text ({source_lang}):
{text}

Return JSON format:
{{
  "chinese": "中文翻译",
  "english": "English translation"
}}"""

    response = await client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a professional translator specializing in social media content."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.3
    )

    result = json.loads(response.choices[0].message.content)
    return result

async def analyze_content(transcript: str, translation: dict) -> dict:
    """Analyze video content"""
    print("🔍 Analyzing content...")

    client = AsyncOpenAI()

    prompt = f"""Analyze this social media video transcript:

Original: {transcript}

Chinese Translation: {translation.get('chinese', '')}

English Translation: {translation.get('english', '')}

Provide analysis in JSON format:
{{
  "category": "Content category (e.g., Beauty, Fitness, Food, Education, Comedy)",
  "themes": ["theme1", "theme2"],
  "tone": "Content tone (e.g., Casual, Educational, Promotional)",
  "viral_factors": ["factor1", "factor2"],
  "insights": ["insight1", "insight2"],
  "content_summary": "Brief 1-2 sentence summary"
}}"""

    response = await client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a social media content analyst specializing in short-form video content."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.5
    )

    return json.loads(response.choices[0].message.content)

def create_markdown_report(data: dict) -> str:
    """Create markdown report"""
    md = f"""# Video Analysis Report

## Video Information
- **URL**: {data.get('video_url', 'N/A')}
- **Platform**: {data.get('platform', 'N/A')}
- **Video ID**: {data.get('video_id', 'N/A')}
- **Duration**: {data.get('metadata', {}).get('duration_seconds', 0)}s

## Transcript

### Original Language ({data.get('transcript', {}).get('language_detected', 'unknown')})
{data.get('transcript', {}).get('original', 'N/A')}

### 中文翻译
{data.get('transcript', {}).get('chinese', 'N/A')}

### English Translation
{data.get('transcript', {}).get('english', 'N/A')}

## Content Analysis

**Category**: {data.get('analysis', {}).get('category', 'N/A')}
**Themes**: {', '.join(data.get('analysis', {}).get('themes', []))}
**Tone**: {data.get('analysis', {}).get('tone', 'N/A')}

### Viral Factors
"""
    for factor in data.get('analysis', {}).get('viral_factors', []):
        md += f"- {factor}\n"

    md += "\n### Key Insights\n"
    for insight in data.get('analysis', {}).get('insights', []):
        md += f"1. {insight}\n"

    md += f"\n**Summary**: {data.get('analysis', {}).get('content_summary', 'N/A')}\n"
    md += f"\n---\n\n**Generated**: {data.get('metadata', {}).get('processed_at', 'N/A')}\n"

    return md

async def process_video(url: str, output_dir: Path) -> dict:
    """Complete workflow: download → transcribe → translate → analyze"""

    # Create output directory
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Download
    download_result = await download_video(url, output_dir)
    if not download_result["success"]:
        return {
            "video_url": url,
            "status": "failed",
            "error": download_result.get("error")
        }

    video_path = download_result["path"]
    video_info = download_result.get("info", {})

    # Step 2: Transcribe
    transcript_result = transcribe_video(video_path)

    # Step 3: Translate
    translation = await translate_text(
        transcript_result["full_text"],
        transcript_result["language"]
    )

    # Step 4: Analyze
    analysis = await analyze_content(
        transcript_result["full_text"],
        translation
    )

    # Compile result
    result = {
        "video_url": url,
        "platform": "tiktok" if "tiktok.com" in url else "instagram",
        "video_id": video_info.get("id", "unknown"),
        "transcript": {
            "original": transcript_result["full_text"],
            "chinese": translation["chinese"],
            "english": translation["english"],
            "language_detected": transcript_result["language"]
        },
        "analysis": analysis,
        "metadata": {
            "duration_seconds": video_info.get("duration", 0),
            "word_count": len(transcript_result["full_text"].split()),
            "processed_at": datetime.now().isoformat()
        }
    }

    # Save outputs
    json_path = output_dir / "result.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    md_path = output_dir / "report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(create_markdown_report(result))

    print(f"✅ Complete! Results saved to {output_dir}")

    return result

async def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python transcribe_and_analyze.py <URL> [output_dir]")
        print("Example: python transcribe_and_analyze.py https://www.instagram.com/reels/ABC123/")
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output"

    result = await process_video(url, output_dir)

    # Print summary
    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    print(f"Status: {result.get('status', 'success')}")
    if result.get('status') != 'failed':
        print(f"Language: {result['transcript']['language_detected']}")
        print(f"Category: {result['analysis']['category']}")
        print(f"Summary: {result['analysis']['content_summary']}")

if __name__ == "__main__":
    asyncio.run(main())
