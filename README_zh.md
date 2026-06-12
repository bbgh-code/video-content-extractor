# Video Content Extractor

**一行命令提取任何视频的字幕和内容。**

全本地运行 | 无需 API Key | 无需登录 | 支持 1000+ 视频平台

---

## 快速开始

### 安装

```bash
# 方式一：pip 安装（推荐）
pip install video-content-extractor

# 方式二：从源码安装
git clone https://github.com/user/video-content-extractor
cd video-content-extractor
pip install .
```

### 使用

```bash
# 抖音 / B站 / YouTube 等在线视频
video-extract "https://www.douyin.com/video/7649006399359573937"

# 指定语言（英文视频）
video-extract "https://www.youtube.com/watch?v=xxx" -l en

# 本地视频文件
video-extract ./我的视频.mp4

# 只用别名（更短）
vext "https://www.bilibili.com/video/BV1xx411c7mD"

# 仅查看视频信息（不下载）
video-extract "URL" --metadata-only

# 使用更高质量的转录模型
video-extract "URL" -m medium

# 保留中间文件（调试用）
video-extract "URL" --keep-audio --keep-video

# 指定输出目录
video-extract "URL" -o ./my_output/
```

### 输出

运行结束后会在输出目录生成 `transcript.txt`，包含：

- **完整字幕文本** — 带标点的中文/英文全文
- **带时间戳的分段** — 格式 `[MM:SS - MM:SS] 文本内容`

---

## 工作原理

```
视频链接/本地文件
    │
    ▼ [yt-dlp]
下载视频文件 (MP4)
    │
    ▼ [ffmpeg]
提取音频 (WAV, 16kHz, 单声道)
    │
    ▼ [OpenAI Whisper]
语音识别 → 文本
    │
    ▼
transcript.txt (UTF-8, 完整字幕)
```

全程本地运行：
- **文字数据始终在用户本地处理** — 不发送到任何云端
- **Whisper 模型本地推理** — 首次运行下载 ~500MB 模型文件
- **无需任何 API Key** — yt-dlp 自动处理平台反爬

---

## 在其他 Agent 软件中使用

本工具是一个标准 Python CLI 包，安装后可在任何支持执行命令的 Agent 中调用：

### CodeBuddy / WorkBuddy
```python
import subprocess
result = subprocess.run(["video-extract", URL, "-l", "zh"], capture_output=True, text=True)
with open("transcript.txt", "r") as f:
    content = f.read()
```

### Codex / Cursor / Copilot
直接在终端运行：
```bash
video-extract "https://www.douyin.com/video/xxx" -o ./output/
```

### 其他 AI Coding Agent
只要 Agent 能执行 shell 命令，就可以调用。安装后 `video-extract` 是一个全局命令。

---

## Python API

也可以在代码中直接调用：

```python
from video_extractor import Pipeline

# 处理在线视频
pipe = Pipeline(work_dir="./output")
result = pipe.run_url("https://www.douyin.com/video/xxx", language="zh")
print(result["transcript"])        # 完整字幕文本
print(result["metadata"]["title"]) # 视频标题

# 处理本地文件
result = pipe.run_file("./my_video.mp4", language="zh")
```

---

## 系统要求

| 依赖 | 最低版本 | 用途 |
|------|----------|------|
| Python | ≥ 3.10 | 运行环境 |
| pip | ≥ 23.0 | 包管理 |
| 磁盘空间 | ~3 GB | Whisper 模型 + 临时文件 |
| 内存 | ≥ 4 GB | Whisper small 模型推理 |

---

## 支持的平台

通过 yt-dlp 支持 **1000+** 视频网站，包括：

| 平台 | 是否需要登录 | 备注 |
|------|-------------|------|
| 抖音 (Douyin) | 否 | 公开视频 |
| B站 (Bilibili) | 否 | 公开视频 |
| YouTube | 否 | 公开视频 |
| 小红书 | 部分需要 | — |
| Twitter/X | 部分需要 | — |

---

## 常见问题

| 问题 | 解决方法 |
|------|----------|
| `ffmpeg not found` | `pip install imageio-ffmpeg` 或 `brew install ffmpeg` |
| `No module named 'whisper'` | `pip install openai-whisper` |
| Transcript 乱码 | 用 `-l zh` 明确指定语言 |
| 下载速度慢 | 正常的，yt-dlp 部分平台限速 |
| 内存不足 | 用 `-m tiny` 或 `-m base` 更小模型 |

---

## License

MIT
