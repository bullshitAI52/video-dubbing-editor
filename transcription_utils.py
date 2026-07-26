import whisper

def transcribe_audio(audio_path, model_name="base"):
    """
    使用 Whisper 进行语音转文字。
    返回包含 text 和 segments (带时间戳) 的字典。
    """
    print(f"Transcribing {audio_path} using whisper {model_name} model...")
    model = whisper.load_model(model_name)
    result = model.transcribe(audio_path)
    
    print("Transcription completed.")
    return result

def save_segments_to_srt(segments, output_srt):
    """将 Whisper 的 segments 转换为 SRT 格式"""
    with open(output_srt, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments):
            start = format_timestamp(seg['start'])
            end = format_timestamp(seg['end'])
            text = seg['text'].strip()
            f.write(f"{i+1}\n{start} --> {end}\n{text}\n\n")

def format_timestamp(seconds):
    """格式化时间戳为 HH:MM:SS,mmm"""
    td = float(seconds)
    hours = int(td // 3600)
    minutes = int((td % 3600) // 60)
    secs = int(td % 60)
    millis = int((td % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

if __name__ == "__main__":
    # Test logic
    # res = transcribe_audio("vocals.wav")
    # save_segments_to_srt(res['segments'], "subtitles.srt")
    pass
