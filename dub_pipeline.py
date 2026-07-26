import os
import json
import time
from audio_utils import extract_audio, separate_bgm, stitch_audio_segments
from transcription_utils import transcribe_audio
from translation_utils import translate_segments
from tts_engine import tts_per_segment
from video_utils import run_lip_sync, merge_audio_video
from subtitle_utils import generate_bilingual_srt

class DubVoxPipeline:
    def __init__(self, input_video, target_lang="English", style="General"):
        self.input_video = input_video
        self.target_lang = target_lang
        self.style = style
        
        # Create a unique output folder for this video based on its name
        video_name = os.path.splitext(os.path.basename(input_video))[0]
        self.output_root = "output"
        self.output_folder = os.path.join(self.output_root, video_name)
        os.makedirs(self.output_folder, exist_ok=True)
        
        self.audio_path = os.path.join(self.output_folder, "original_audio.wav")
        self.vocal_path = os.path.join(self.output_folder, "vocals.wav")
        self.bgm_path = os.path.join(self.output_folder, "background.wav")
        self.final_video = os.path.join(self.output_folder, f"final_{target_lang}_{style}.mp4")

    def run(self):
        # 1. 提取音频
        if not os.path.exists(self.audio_path):
            extract_audio(self.input_video, self.audio_path)
        
        # PREVIEW MODE OPTIMIZATION: Slice audio for separation to save time
        separation_input_audio = self.audio_path
        # We deduce preview mode if we are limiting segments later, but for clarity let's define it
        # Since I hardcoded the segment limit below, I will hardcode this optimization here too.
        IS_PREVIEW_MODE = True
        
        if IS_PREVIEW_MODE:
            print("⚠️ PREVIEW MODE: Slicing source audio to 60s for fast separation...")
            try:
                from pydub import AudioSegment
                preview_audio_path = os.path.join(self.output_folder, "original_audio_preview.wav")
                if not os.path.exists(preview_audio_path):
                    full_audio = AudioSegment.from_file(self.audio_path)
                    # Slice first 60 seconds (buffer for 10 segments)
                    full_audio[:60000].export(preview_audio_path, format="wav")
                separation_input_audio = preview_audio_path
            except Exception as e:
                print(f"Warning: Could not create preview audio slice: {e}")

        # 2. 音频分离 (为了人声克隆参考和背景音保留)
        vocal_path, bgm_path = separate_bgm(separation_input_audio, self.output_folder)
            
        # 3. 语音识别 (Whisper)
        transcription_path = os.path.join(self.output_folder, "transcription.json")
        if not os.path.exists(transcription_path):
            print("Transcribing...")
            segments = transcribe_audio(vocal_path) # 使用干净的人声识效果更好
            with open(transcription_path, "w", encoding="utf-8") as f:
                json.dump(segments, f, ensure_ascii=False, indent=4)
        else:
            print("Loading transcription from cache...")
            with open(transcription_path, "r", encoding="utf-8") as f:
                segments = json.load(f)

        # 4. 文本翻译
        translation_path = os.path.join(self.output_folder, "translation.json")
        if not os.path.exists(translation_path):
            print(f"Translating to {self.target_lang}...")
            processed_segments = translate_segments(segments, target_lang=self.target_lang, style=self.style)
            with open(translation_path, "w", encoding="utf-8") as f:
                json.dump(processed_segments, f, ensure_ascii=False, indent=4)
        else:
            with open(translation_path, "r", encoding="utf-8") as f:
                processed_segments = json.load(f)

        # USER REQUEST: PREVIEW MODE (Limit to 10 segments)
        print("⚠️ PREVIEW MODE: Limiting to first 10 segments only!")
        processed_segments = processed_segments[:10]

        # 5. 语音克隆合成 (使用提取出的原声作为参考)
        print("Generating TTS segments...")
        # 限制 PyTorch 线程数，防止满载卡顿
        try:
            import torch
            torch.set_num_threads(4)
        except:
            pass
            
        processed_segments = tts_per_segment(processed_segments, self.output_folder, vocal_path, target_lang=self.target_lang)
        
        # 5. 合并语音片段
        new_audio_path = os.path.join(self.output_folder, "translated_vocal.wav")
        
        # 强制清理旧的合成功品，防止缓存残留
        if os.path.exists(new_audio_path):
            os.remove(new_audio_path)
        if os.path.exists(self.final_video):
            os.remove(self.final_video)
        
        # 获取原视频音频的总长度 (ms) 确保对齐
        try:
            from pydub import AudioSegment
            original_audio = AudioSegment.from_file(self.audio_path)
            # For preview mode, we only want the duration of the processed segments
            if len(processed_segments) < 15: # Arbitrary check for preview mode
                 total_duration_ms = int(processed_segments[-1]['end'] * 1000) + 1000
            else:
                 total_duration_ms = len(original_audio)
        except:
            total_duration_ms = None
            
        stitch_audio_segments(processed_segments, new_audio_path, total_duration_ms=total_duration_ms)
        
        # 7. 生成双语字幕
        srt_path = os.path.join(self.output_folder, "bilingual.srt")
        generate_bilingual_srt(processed_segments, srt_path)
            
        # 8. 最终合成 (混入背景音 + 双语字幕)
        merge_audio_video(self.input_video, new_audio_path, bgm_path, self.final_video, subtitle_path=srt_path)
        
        print(f"\n✨ Workflow finished! \nFinal video saved at: {self.final_video}")


if __name__ == "__main__":
    input_dir = "input"
    output_dir = "output"
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    print("=== DubVox Pipeline One-Click Execution ===")
    print("Please select the target language:")
    print("1. Chinese (中文)")
    print("2. English (英语)")
    print("3. Japanese (日语)")
    
    choice = input("Enter your choice (1/2/3): ").strip()
    
    lang_map = {
        "1": "Chinese",
        "2": "English",
        "3": "Japanese"
    }
    
    target_lang = lang_map.get(choice)
    
    if not target_lang:
        print("Invalid choice. Exiting.")
    else:
        # Supported video formats
        video_extensions = ('.mp4', '.mkv', '.avi', '.mov', '.flv')
        
        videos = [f for f in os.listdir(input_dir) if f.lower().endswith(video_extensions)]
        
        if not videos:
            print(f"No video files found in '{input_dir}' folder. Please place your videos there.")
        else:
            print(f"Found {len(videos)} videos to process for language: {target_lang}")
            for video_file in videos:
                input_path = os.path.join(input_dir, video_file)
                print(f"\nProcessing: {video_file}")
                try:
                    pipeline = DubVoxPipeline(input_path, target_lang=target_lang)
                    pipeline.run()
                except Exception as e:
                    print(f"Error processing {video_file}: {e}")
