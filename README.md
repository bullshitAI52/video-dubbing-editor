# video-dubbing-editor（DubVox 视频自动配音流水线）

把视频自动翻译并重新配音的流水线：提取音频 → 人声/背景音分离 → Whisper 转写 → 翻译 → 声音克隆配音 → 口型同步 → 合成成片并生成双语字幕。

## 主要功能

- **音频处理**（`audio_utils.py`）：从视频提取音频，分离人声与背景音乐，配音片段按时间轴拼接。
- **语音转写**（`transcription_utils.py`）：用 OpenAI Whisper 把人声转成带时间戳的文本段。
- **文本翻译**（`translation_utils.py`）：调用 GPT 翻译（Google 翻译兜底），内置纪录片、戏剧、周星驰式等风格预设。
- **声音克隆配音**（`tts_engine.py`）：用 XTTS-v2 以原视频人声为参考逐段克隆配音。
- **口型同步与合成**（`video_utils.py`、`subtitle_utils.py`）：口型同步后把新配音、背景音与画面合并，并生成双语 SRT 字幕。
- 流水线主控为 `dub_pipeline.py` 中的 `DubVoxPipeline`，每个视频的中间结果与成片输出到 `output/<视频名>/`。

## 运行方式

需要 Python 3.12 与 FFmpeg。把待处理视频放进入口脚本约定的输入目录后运行：

```bash
./run.sh                  # 一键：装依赖并启动流水线
# 或
python3.12 dub_pipeline.py  # 运行时按提示选择目标语言（中文/英文/日文）
```

`test_tts.py` 可单独测试 TTS 声音克隆是否正常。

> 注意：当前 `dub_pipeline.py` 写死了预览模式（`IS_PREVIEW_MODE`），只处理音频前 60 秒、最多 10 个片段；处理完整视频需先改这处代码。

## 文件说明

`dub_pipeline.py` 为流水线主控，`audio_utils.py` / `transcription_utils.py` / `translation_utils.py` / `tts_engine.py` / `video_utils.py` / `subtitle_utils.py` 分别负责音频、转写、翻译、配音、视频合成与字幕，`requirements.txt` 为依赖清单，`run.sh` 为一键运行脚本。
