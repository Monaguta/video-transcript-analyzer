#!/usr/bin/env python3
"""
Video Transcript Analyzer - Core Processing Script

This script handles the complete workflow for analyzing TikTok and Instagram videos:
1. Download video using yt-dlp
2. Transcribe audio using faster-whisper
3. Translate transcript (optional)
4. Analyze content (optional)

Usage:
    python process_video.py <url> <mode> <output_dir>

Modes:
    - mode-1: Transcript only
    - mode-2: Transcript + Translation
    - mode-3: Full analysis (default)
"""

import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime

def download_video(url, output_dir):
    """Download video using yt-dlp"""
    import yt_dlp

    ydl_opts = {
        'format': 'best',
        'outtmpl': str(Path(output_dir) / '%(id)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_path = ydl.prepare_filename(info)
            return {
                'success': True,
                'video_path': video_path,
                'video_id': info.get('id', ''),
                'platform': 'tiktok' if 'tiktok.com' in url else 'instagram',
                'metadata': {
                    'uploader': info.get('uploader', ''),
                    'title': info.get('title', ''),
                    'duration': info.get('duration', 0),
                    'like_count': info.get('like_count', 0),
                    'comment_count': info.get('comment_count', 0),
                }
            }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'url': url
        }

def transcribe_audio(video_path):
    """Transcribe audio using faster-whisper"""
    from faster_whisper import WhisperModel

    model = WhisperModel('small', device='cpu', compute_type='int8')

    segments, info = model.transcribe(video_path, beam_size=5)

    transcript_text = []
    segment_data = []

    for segment in segments:
        transcript_text.append(segment.text)
        segment_data.append({
            'start': segment.start,
            'end': segment.end,
            'text': segment.text
        })

    return {
        'success': True,
        'original': ''.join(transcript_text).strip(),
        'language_detected': info.language,
        'language_probability': info.language_probability,
        'duration': info.duration,
        'segments': segment_data
    }

def translate_transcript(transcript, target_lang='chinese'):
    """Translate transcript using OpenAI API"""
    from openai import OpenAI

    client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

    if target_lang == 'chinese':
        prompt = f"""Translate the following transcript to natural, social-media-style Chinese:

Original (English):
{transcript}

Requirements:
- Use natural, colloquial Chinese suitable for social media
- Keep the excitement and tutorial-style tone
- Make it sound like a tech influencer speaking

Provide ONLY the Chinese translation, no explanations."""
    else:
        prompt = f"""Polish this transcript to natural, authentic English:

Original:
{transcript}

Provide ONLY the polished English version."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional translator specializing in social media content."},
                {"role": "user", "content": prompt}
            ]
        )
        return {
            'success': True,
            'translation': response.choices[0].message.content.strip()
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def analyze_content(transcript, translation=None):
    """Analyze video content using OpenAI API"""
    from openai import OpenAI

    client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

    analysis_prompt = f"""Analyze this social media video transcript:

Original: {transcript}
"""
    if translation:
        analysis_prompt += f"Chinese Translation: {translation}\n"

    analysis_prompt += """
Provide comprehensive analysis in JSON format:
{
  "category": "Main content category (e.g., Tech Tutorial, AI Tools, Product Demo)",
  "themes": ["theme1", "theme2", "theme3"],
  "tone": "Content tone (e.g., Educational, Hype, Tutorial, Promotional)",
  "viral_factors": [
    "Factor 1: Why it grabs attention",
    "Factor 2: Emotional or psychological trigger",
    "Factor 3: Trend or novelty aspect",
    "Factor 4: CTA strategy"
  ],
  "insights": [
    "What makes this content work",
    "Target audience motivation",
    "Actionable takeaway for viewers",
    "Production quality assessment"
  ],
  "content_summary": "One-sentence summary of what this video is about",
  "hook_strength": "Strong/Medium/Weak - explain why",
  "cta_effectiveness": "Strong/Medium/Weak - explain why",
  "target_audience": "Who is this content for (demographics, interests, skill level)",
  "replicability": "How easy is it to recreate this content type"
}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "You are a social media content analyst specializing in viral content and engagement patterns."},
                {"role": "user", "content": analysis_prompt}
            ]
        )
        return {
            'success': True,
            'analysis': json.loads(response.choices[0].message.content)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def save_results(result, output_dir, video_id):
    """Save results to JSON and Markdown files"""
    output_path = Path(output_dir)

    # Save JSON
    json_path = output_path / f"{video_id}_analysis.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # Save Markdown report
    md_path = output_path / f"{video_id}_report.md"
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(generate_markdown_report(result))

    return {
        'json_path': str(json_path),
        'md_path': str(md_path)
    }

def generate_markdown_report(result):
    """Generate human-readable Markdown report"""
    report = f"""# 📊 视频分析报告

## 🎥 视频信息

- **URL**: {result.get('video_url', 'N/A')}
- **平台**: {result.get('platform', 'N/A')}
- **视频ID**: {result.get('video_id', 'N/A')}
"""

    if 'metadata' in result:
        metadata = result['metadata']
        if metadata:
            report += f"""
- **作者**: {metadata.get('uploader', 'N/A')}
- **时长**: {metadata.get('duration', 'N/A')}秒
- **互动**: {metadata.get('like_count', 0)} 赞 | {metadata.get('comment_count', 0)} 评论
"""

    # Transcript section
    if 'transcript' in result:
        transcript = result['transcript']
        report += "\n## 📝 字幕内容\n\n"

        if 'original' in transcript:
            report += f"### 🌍 原始内容\n> {transcript['original']}\n\n"

        if 'chinese' in transcript:
            report += f"### 🇨🇳 中文翻译\n> {transcript['chinese']}\n\n"

        if 'english' in transcript and transcript['english'] != transcript.get('original'):
            report += f"### 🇺🇸 英文\n> {transcript['english']}\n\n"

    # Analysis section
    if 'analysis' in result:
        analysis = result['analysis']
        report += "\n## 🔍 内容分析\n\n"

        if 'category' in analysis:
            report += f"### 📌 分类\n**{analysis['category']}**\n\n"

        if 'themes' in analysis:
            report += "### 🎯 核心主题\n"
            for theme in analysis['themes']:
                report += f"- {theme}\n"
            report += "\n"

        if 'tone' in analysis:
            report += f"### 💬 语调风格\n**{analysis['tone']}**\n\n"

        if 'viral_factors' in analysis:
            report += "## 🚀 爆款因素分析\n\n"
            for i, factor in enumerate(analysis['viral_factors'], 1):
                report += f"### {i}. {factor}\n"
            report += "\n"

        if 'insights' in analysis:
            report += "## 💡 关键洞察\n\n"
            for insight in analysis['insights']:
                report += f"- {insight}\n"
            report += "\n"

        if 'content_summary' in analysis:
            report += f"## 🎬 内容总结\n{analysis['content_summary']}\n\n"

    report += f"\n---\n\n**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

    return report

def main():
    parser = argparse.ArgumentParser(description='Process video transcript analysis')
    parser.add_argument('url', help='Video URL to analyze')
    parser.add_argument('mode', choices=['mode-1', 'mode-2', 'mode-3'],
                       default='mode-3', help='Analysis mode')
    parser.add_argument('output_dir', help='Output directory for results')

    args = parser.parse_args()

    # Create output directory
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)

    result = {
        'video_url': args.url,
        'mode': args.mode,
        'processed_at': datetime.now().isoformat()
    }

    # Step 1: Download video
    print(f"📥 正在下载视频...")
    download_result = download_video(args.url, args.output_dir)

    if not download_result['success']:
        result['status'] = 'failed'
        result['error'] = download_result['error']
        print(f"❌ 下载失败: {download_result['error']}")
        return 1

    print(f"✅ 视频下载成功")
    result.update(download_result)
    video_path = download_result['video_path']

    # Step 2: Transcribe audio
    print(f"🎧 正在转录音频...")
    transcript_result = transcribe_audio(video_path)

    if transcript_result['success']:
        print(f"✅ 转录成功 (检测到语言: {transcript_result['language_detected']})")
        result['transcript'] = {
            'original': transcript_result['original'],
            'language_detected': transcript_result['language_detected'],
            'language_probability': transcript_result['language_probability'],
        }
    else:
        result['status'] = 'failed'
        result['error'] = transcript_result['error']
        print(f"❌ 转录失败: {transcript_result['error']}")
        return 1

    # Step 3: Translate (if mode 2 or 3)
    if args.mode in ['mode-2', 'mode-3']:
        print(f"🌐 正在翻译成中文...")
        translate_result = translate_transcript(transcript_result['original'])

        if translate_result['success']:
            print(f"✅ 翻译成功")
            result['transcript']['chinese'] = translate_result['translation']
            result['transcript']['english'] = transcript_result['original']
        else:
            print(f"⚠️  翻译失败: {translate_result['error']}")
            result['translation_error'] = translate_result['error']

    # Step 4: Analyze content (if mode 3)
    if args.mode == 'mode-3':
        print(f"🔍 正在分析内容...")
        chinese_translation = result['transcript'].get('chinese')
        analyze_result = analyze_content(transcript_result['original'], chinese_translation)

        if analyze_result['success']:
            print(f"✅ 分析完成")
            result['analysis'] = analyze_result['analysis']
        else:
            print(f"⚠️  分析失败: {analyze_result['error']}")
            result['analysis_error'] = analyze_result['error']

    # Save results
    print(f"💾 正在保存结果...")
    video_id = result.get('video_id', 'unknown')
    saved_files = save_results(result, args.output_dir, video_id)

    result['status'] = 'success'
    result['saved_files'] = saved_files

    print(f"\n✅ 处理完成！")
    print(f"📁 结果已保存到:")
    print(f"   - JSON: {saved_files['json_path']}")
    print(f"   - Markdown: {saved_files['md_path']}")

    return 0

if __name__ == '__main__':
    sys.exit(main())
