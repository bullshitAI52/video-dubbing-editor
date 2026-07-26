import os
import subprocess

def run_lip_sync(video_path, audio_path, output_path):
    """
    使用 Wav2Lip 将视频唇形与新音频同步。
    注意：这通常需要下载 checkpoint 文件。
    """
    print(f"Running lip-sync for {video_path} with {audio_path}...")
    
    # 假设 Wav2Lip 环境已经配置好或作为一个 CLI 工具可用
    # command = [
    #     "python", "Wav2Lip/inference.py",
    #     "--checkpoint_path", "checkpoints/wav2lip_gan.pth",
    #     "--face", video_path,
    #     "--audio", audio_path,
    #     "--outfile", output_path
    # ]
    # subprocess.run(command)
    
    print(f"Lip-sync completed. Output: {output_path} (Placeholder)")
    return output_path

def merge_audio_video(video_path, audio_path, bgm_path, final_output, subtitle_path=None):
    """
    合并处理后的视频和新生成的语音。
    可选：混入背景音乐，烧录双语字幕。
    """
    print(f"Merging final video with BGM to {final_output}...")
    
    # 基础输入
    command = [
        "ffmpeg", "-y",
        "-i", video_path,       # 0:v
        "-i", audio_path,       # 1:a (配音)
    ]
    
    if bgm_path and os.path.exists(bgm_path):
        command += ["-i", bgm_path] # 2:a (背景音)
        audio_filter = "[1:a][2:a]amix=inputs=2:duration=first[aout]"
        audio_map = "[aout]"
    else:
        audio_map = "1:a"
    
    # 视频流处理：如果带字幕，需要 vf filter
    # 注意：FFmpeg 的 subtitles 滤镜对路径中的冒号等特殊字符敏感，需要转义
    if subtitle_path:
        # 由于当前环境的 ffmpeg 可能未编译 --enable-libass (导致没有 subtitles 过滤器)
        # 我们采用“软字幕”方案：将 SRT 作为视频的一个轨道封装进去
        # 这不需要重编码视频，速度快，且支持大多数现代化播放器
        command += [
            "-i", subtitle_path,
            "-c:v", "copy",
        ]
        
        # 组装 map
        if bgm_path:
            # 带混合音轨的 map 需要两步，这里我们直接在命令行用 filter_complex 简化
            # 为了兼容性，重新构建一个带 filter_complex 的 soft-sub merge
            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-i", audio_path,
                "-i", bgm_path,
                "-i", subtitle_path,
                "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first[aout]",
                "-map", "0:v:0",
                "-map", "[aout]",
                "-map", "3:s:0",
                "-c:v", "copy",
                "-c:s", "mov_text",
                "-shortest",
                final_output
            ]
            print(f"Executing complex mix + soft-sub: {' '.join(cmd)}")
            subprocess.run(cmd, check=True)
            return final_output
        else:
            command += [
                "-c:a", "copy",
                "-c:s", "mov_text",
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-map", "2:s:0",
                "-shortest",
                final_output
            ]
            print(f"Executing soft-subtitle merge: {' '.join(command)}")
            subprocess.run(command, check=True)
            return final_output

    # Fallback / Audio-only merge
    command_fallback = command + [
        "-c:v", "copy",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        final_output
    ]
    print(f"Executing audio-only fallback: {' '.join(command_fallback)}")
    subprocess.run(command_fallback, capture_output=True)
    print(f"Final merge (Audio Only) completed: {final_output}")
    return final_output
