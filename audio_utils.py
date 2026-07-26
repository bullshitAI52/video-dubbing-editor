import os
import subprocess
from moviepy import VideoFileClip
from pydub import AudioSegment
from pydub.effects import speedup

def extract_audio(video_path, output_audio_path):
    """提取视频中的音频"""
    print(f"Extracting audio from {video_path}...")
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(output_audio_path)
    print(f"Audio saved to {output_audio_path}")

def separate_bgm(audio_path, output_dir):
    """
    分离背景音乐和人声。
    使用 Demucs 模型进行高质量分离。
    """
    print(f"Separating audio {audio_path} using Demucs...")
    
    # Demucs output structure: output_dir/mdx_extra_q/audio_filename/vocals.wav
    # 我们使用 htdemucs 模型，输出到 output_dir
    # -j 2: 限制并行线程数为 2，避免系统卡顿
    command = [
        "demucs", "-n", "htdemucs", "-j", "2",
        "-o", output_dir,
        audio_path
    ]
    
    # 获取音频文件名（不含扩展名）
    audio_basename = os.path.splitext(os.path.basename(audio_path))[0]
    
    # 结果路径预测
    expected_vocal = os.path.join(output_dir, "htdemucs", audio_basename, "vocals.wav")
    expected_no_vocal = os.path.join(output_dir, "htdemucs", audio_basename, "no_vocals.wav")
    
    # 如果已经由于缓存存在，直接跳过
    if os.path.exists(expected_vocal) and os.path.exists(expected_no_vocal):
        print("Demucs output already exists, skipping...")
        return expected_vocal, expected_no_vocal

    # 运行分离命令 (需要确保在 venv 下，或者 python 调用)
    subprocess.run(command, check=True)
    
    if not os.path.exists(expected_vocal):
        # 兜底：如果 htdemucs 没产生对应的，报错
        raise Exception("Demucs separation failed - output vocal file not found.")
        
    print(f"Vocal separation completed. \nVocals: {expected_vocal}\nBGM: {expected_no_vocal}")
    return expected_vocal, expected_no_vocal

def stitch_audio_segments(segments, output_path, total_duration_ms=None):
    """
    将多个音频片段按时间戳定位并合成。
    改进点：
    1. 强制排序：确保片段按时间顺序排列。
    2. 绝对时隙隔离：下一句开始前，当前句必须淡出截断。
    """
    if not segments:
        print("No segments to stitch.")
        return None
        
    print(f"Stitching {len(segments)} segments with strict slot isolation...")
    
    # 强制按开始时间排序
    segments = sorted(segments, key=lambda x: x['start'])
    
    if total_duration_ms is None:
        total_duration_ms = int(max(seg['end'] for seg in segments) * 1000) + 1000

    combined = AudioSegment.silent(duration=total_duration_ms)

    for i, seg in enumerate(segments):
        if 'voice_path' not in seg or not os.path.exists(seg['voice_path']):
            continue
            
        audio_seg = AudioSegment.from_file(seg['voice_path'])
        start_ms = int(seg['start'] * 1000)
        
        # 计算该片段的最大允许终点：下一句的起点
        if i < len(segments) - 1:
            next_start_ms = int(segments[i+1]['start'] * 1000)
        else:
            next_start_ms = total_duration_ms
            
        max_available_allotted_ms = next_start_ms - start_ms
        actual_duration_ms = len(audio_seg)
        
        # 如果语音过长，尝试加速
        if actual_duration_ms > max_available_allotted_ms:
            speed_ratio = actual_duration_ms / max_available_allotted_ms
            # 限制加速倍数，防止失真过大
            if speed_ratio > 1.5:
                # 依然太长，强制截断
                audio_seg = speedup(audio_seg, playback_speed=1.5, chunk_size=150)
                audio_seg = audio_seg[:max_available_allotted_ms].fade_out(20)
                print(f"DEBUG: Seg {i} forced truncation (too long even at 1.5x)")
            else:
                audio_seg = speedup(audio_seg, playback_speed=speed_ratio, chunk_size=150)
                print(f"DEBUG: Seg {i} sped up to {speed_ratio:.2f}x")
        else:
            # 即使没超长，也稍微检查下边界，防止浮点数误差导致的重叠
            if actual_duration_ms > max_available_allotted_ms:
                 audio_seg = audio_seg[:max_available_allotted_ms].fade_out(10)
        
        # 叠加到音轨（指定 position 确保时间同步）
        combined = combined.overlay(audio_seg, position=start_ms)
        
    combined.export(output_path, format="wav")
    print(f"Final audio (STRICT SYNC) saved to {output_path}")
    return output_path

if __name__ == "__main__":
    # Test logic
    pass
