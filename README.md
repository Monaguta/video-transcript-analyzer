# Video Transcript Analyzer

**自动转录、翻译和分析 TikTok 和 Instagram 视频**

## 功能特点

✅ **双平台支持**：TikTok + Instagram Reels
✅ **智能转录**：基于 Whisper 的本地转录（零 API 成本）
✅ **双语翻译**：自动翻译为中文 + 英文
✅ **内容分析**：分类、主题、情绪、爆点分析
✅ **批量处理**：支持单个或多个视频
✅ **双重输出**：JSON（程序化）+ Markdown（人类可读）

## 三种工作模式

### 模式 1：仅转录（免费）
**Token 消耗**：0
**用途**：只需要视频的文字稿

```
"只转录这个视频，不要分析"
"只要 transcript"
```

### 模式 2：转录 + 翻译
**Token 消耗**：500-1000 per video
**成本**：100 个视频 ≈ $0.015-0.03
**用途**：需要中英双语翻译

```
"转录并翻译这个视频"
"需要中英文字幕"
```

### 模式 3：完整分析（默认）
**Token 消耗**：1000-2500 per video
**成本**：100 个视频 ≈ $0.03-0.075
**用途**：需要内容分析和爆点研究

```
"分析这个视频"
"完整分析这个 TikTok"
```

---

## Token 成本预估

| 处理量 | 模式 1（仅转录） | 模式 2（+翻译） | 模式 3（+分析） |
|--------|----------------|----------------|----------------|
| 1 个视频 | **免费** | ~$0.00015-0.0003 | ~$0.0003-0.00075 |
| 10 个视频 | **免费** | ~$0.0015-0.003 | ~$0.003-0.0075 |
| 100 个视频 | **免费** | ~$0.015-0.03 | ~$0.03-0.075 |

**注**：Whisper 转录本地运行，0 API 成本

## 快速开始

### 安装依赖

```bash
pip install yt-dlp faster-whisper openai
```

确保系统已安装 `ffmpeg`：
```bash
brew install ffmpeg  # macOS
```

### 使用方法

**方式 1：通过 Claude 触发（推荐）**

**模式 1 - 仅转录（免费）：**
```
"只转录这个视频，不要分析：https://www.tiktok.com/@user/video/123"
"Just transcribe this Instagram reel: [URL]"
```

**模式 2 - 转录 + 翻译：**
```
"转录并翻译这个视频：https://www.instagram.com/reels/DWbqXkBBAeB/"
"Transcribe and translate: [URL]"
```

**模式 3 - 完整分析（默认）：**
```
"分析这个 TikTok：https://www.tiktok.com/@user/video/123"
"Analyze this video: [URL]"
```

**方式 2：直接使用脚本**
```bash
python scripts/transcribe_and_analyze.py <URL> [输出目录] [模式]

# 示例
python scripts/transcribe_and_analyze.py "https://www.instagram.com/reels/DWbqXkBBAeB/" ./output
```

### 输出示例

**JSON 输出** (`result.json`)：
```json
{
  "video_url": "https://www.instagram.com/reels/DWbqXkBBAeB/",
  "platform": "instagram",
  "video_id": "DWbqXkBBAeB",
  "transcript": {
    "original": "isso aqui um pudouzinho de um centímetro...",
    "chinese": "这里一点点一厘米的奶油色...",
    "english": "So here's a little bit of one-inch cream color...",
    "language_detected": "pt"
  },
  "analysis": {
    "category": "Lifestyle & Beauty",
    "themes": ["hair styling", "tutorial", "kids"],
    "tone": "Casual, tutorial-style",
    "viral_factors": [
      "Quick transformation (before/after)",
      "Cute subject (child)",
      "Simple, relatable topic"
    ],
    "insights": [
      "Short, actionable tutorial format",
      "Emotional appeal through cute content"
    ]
  }
}
```

**Markdown 报告** (`report.md`)：人类友好的格式化报告

## 批量处理

### 创建 URL 列表文件

```bash
# 创建 urls.txt
cat > urls.txt << EOF
https://www.instagram.com/reels/ABC123/
https://www.tiktok.com/@user1/video/456
https://www.instagram.com/reels/DEF789/
EOF
```

### 批量处理脚本

```bash
#!/bin/bash
while read url; do
  python scripts/transcribe_and_analyze.py "$url" "./output/$(date +%s)"
done < urls.txt
```

## 支持的平台

| 平台 | URL 格式 | 状态 |
|------|---------|------|
| Instagram Reels | `https://www.instagram.com/reels/...` | ✅ |
| TikTok | `https://www.tiktok.com/@user/video/...` | ✅ |
| Instagram Posts | `https://www.instagram.com/p/...` | ✅ |
| YouTube Shorts | `https://youtube.com/shorts/...` | 🔄 计划中 |

## 输出文件说明

```
output/
├── video.mp4          # 下载的原视频
├── result.json        # 结构化数据（JSON）
└── report.md          # 人类可读报告（Markdown）
```

## 配置选项

编辑 `scripts/transcribe_and_analyze.py`：

```python
# Whisper 模型大小
WHISPER_MODEL = "small"  # base, small, medium, large

# 分析使用的模型
OPENAI_MODEL = "gpt-4o-mini"  # gpt-4o, gpt-4o-mini
```

**模型选择建议：**
- `base`: 最快，准确度较低
- `small`: 平衡（推荐）✅
- `medium`: 更准确，更慢
- `large`: 最准确，最慢

## 常见问题

**Q: 下载失败怎么办？**
A: 检查 URL 是否有效，视频是否公开访问

**Q: 转录语言识别错误？**
A: 脚本支持自动检测，也可手动指定语言

**Q: 如何提高分析质量？**
A: 可以切换到 `gpt-4o` 模型（成本更高）

**Q: 能处理多长的视频？**
A: 建议短视频（< 3 分钟），长视频会显著增加处理时间

## 技术架构

```
用户 URL
    ↓
[yt-dlp] 下载视频
    ↓
[Whisper] 本地转录（0 token）
    ↓
[OpenAI API] 翻译（500-1000 tokens）
    ↓
[OpenAI API] 内容分析（500-1500 tokens）
    ↓
输出 JSON + Markdown
```

## 许可

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
