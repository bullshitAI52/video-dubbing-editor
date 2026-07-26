import os

def format_timestamp(seconds):
    """将秒数转为 SRT 格式 (HH:MM:SS,mmm)"""
    milliseconds = int((seconds % 1) * 1000)
    seconds = int(seconds)
    minutes = seconds // 60
    hours = minutes // 60
    minutes = minutes % 60
    seconds = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

def generate_bilingual_srt(segments, output_path):
    """
    生成双语字幕 SRT 文件。
    segments: 包含 'start', 'end', 'text' (中文), 'translated_text' (英文/日文) 的列表
    """
    print(f"Generating bilingual SRT to {output_path}...")
    with open(output_path, 'w', encoding='utf-8') as f:
        for i, seg in enumerate(segments):
            start_str = format_timestamp(seg['start'])
            end_str = format_timestamp(seg['end'])
            
            f.write(f"{i + 1}\n")
            f.write(f"{start_str} --> {end_str}\n")
            
            # 这里的 text 是中文，translated_text 是目标语言
            chinese_text = seg.get('text', '').strip()
            translated_text = seg.get('translated_text', '').strip()
            
            # 双语排列：目标语言在上，中文在下（或相反，根据喜好）
            f.write(f"{translated_text}\n")
            f.write(f"{chinese_text}\n\n")
            
    print(f"SRT generated: {output_path}")
    return output_path
