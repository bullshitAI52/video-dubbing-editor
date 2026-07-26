import os
import torch

# Monkeypatch torch.load to fix XTTS loading on newer PyTorch (weights_only issue)
_original_load = torch.load
def safe_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_load(*args, **kwargs)
torch.load = safe_load

from TTS.api import TTS

# 全局模型实例
_xtts_model = None

def get_xtts_model():
    global _xtts_model
    if _xtts_model is None:
        print("Loading XTTS-v2 model (this may take a while for the first time)...")
        # 自动选择 MPS (Mac GPU) 或 CPU
        device = "mps" if torch.backends.mps.is_available() else "cpu"
        # 注意：第一次运行会下载约 2GB 模型
        _xtts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
    return _xtts_model

def clone_voice(text, reference_audio, output_path, language="en"):
    """
    使用 XTTS-v2 进行声音克隆。
    text: 要合成的文本
    reference_audio: 参考原声片段路径
    output_path: 输出路径
    language: 目标语言 (en, jp, zh-cn 等)
    """
    model = get_xtts_model()
    
    # XTTS 语言映射
    lang_map = {
        "English": "en",
        "Japanese": "jp",
        "Chinese": "zh-cn"
    }
    target_lang = lang_map.get(language, language)
    
    print(f"Cloning voice for '{text[:30]}...' using ref {reference_audio}")
    
    model.tts_to_file(
        text=text,
        speaker_wav=reference_audio,
        language=target_lang,
        file_path=output_path
    )
    
    return output_path

def tts_per_segment(processed_segments, output_folder, reference_audio, target_lang="English"):
    """
    批量进行克隆配音。
    reference_audio: 提取出的干净原人声。
    """
    for i, seg in enumerate(processed_segments):
        voice_filename = f"segment_{i}.wav"
        voice_path = os.path.join(output_folder, voice_filename)
        
        # 缓存逻辑：如果已存在则跳过
        if os.path.exists(voice_path):
            seg['voice_path'] = voice_path
            continue
            
        text = seg.get('translated_text', '')
        if not text:
            continue
            
        try:
            clone_voice(text, reference_audio, voice_path, language=target_lang)
            seg['voice_path'] = voice_path
        except Exception as e:
            print(f"Error cloning segment {i}: {e}")
            #TODO: 增加重试或 fallback 到 edge-tts
            
    return processed_segments
