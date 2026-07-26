import os
import time
from openai import OpenAI
from deep_translator import GoogleTranslator

STYLE_PRESETS = {
    "StephenChow": (
        "Style: Mo Lei Tau (Nonsensical comedy). "
        "Use exaggerated, rhythmic, and punchy language. "
        "In Japanese, consider using 'Manzai' style timing or anime-style exaggerated endings if appropriate. "
        "Keep the iconic rhythm of Stephen Chow's delivery."
    ),
    "Documentary": "Style: Calm, informative, professional, and clear.",
    "Dramatic": "Style: Emotional, slow-paced, emphasis on pauses."
}

def translate_text(text, target_lang="English", context="Video Dubbing", style="General"):
    """
    使用 GPT 或 Google Translate (作为 fallback) 将文本翻译为目标语言。
    """
    api_key = os.getenv("OPENAI_API_KEY")
    
    # 语言映射 (deep-translator 兼容性)
    lang_map = {
        "english": "en",
        "chinese": "zh-CN",
        "japanese": "ja"
    }
    target_code = lang_map.get(target_lang.lower(), target_lang.lower())
    
    if api_key:
        try:
            print(f"DEBUG: Attempting OpenAI translation for: {text[:20]}...")
            client = OpenAI(api_key=api_key)
            # ... (rest of OpenAI logic)
            style_guide = STYLE_PRESETS.get(style, "Use natural oral language.")
            system_prompt = (
                f"You are a professional video dubbing translator specializing in Chinese to {target_code}. {style_guide}\n"
                "CRITICAL REQUIREMENT: The translation MUST BE CONCISE. Many people speak quickly in the original video. "
                "The translated sentence must have fewer or equal number of syllables to the original Chinese to ensure it fits the time slot."
            )
            user_prompt = f"Context: {context}\nSource Text: \"{text}\"\nTranslate to {target_lang}. Output ONLY the result text, no quotes."
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=0.8
            )
            result = response.choices[0].message.content.strip().strip('"')
            print(f"DEBUG: OpenAI success: {result[:20]}...")
            return result
        except Exception as e:
            print(f"DEBUG: OpenAI Translation failed: {e}. Falling back...")

    # Fallback to Google Translate (Free)
    try:
        print(f"DEBUG: Attempting Google fallback (source=zh-CN, target={target_code}) for: {text[:20]}...")
        # Note: Google Translate doesn't support "brevity" instructions via simple API, 
        # so we rely on the stitching logic to handle long outputs.
        translated = GoogleTranslator(source='zh-CN', target=target_code).translate(text)
        print(f"DEBUG: Google success: {translated[:20]}...")
        return translated
    except Exception as e:
        print(f"DEBUG: Fallback translation failed: {e}")
        return text 

def translate_segments(segments, target_lang="English", context="General", style="General"):
    """逐句翻译及优化，并考虑上下文连贯性"""
    translated_segments = []
    print(f"Translating {len(segments)} segments...")
    for i, seg in enumerate(segments):
        translated_text = translate_text(seg['text'], target_lang, context, style)
        seg['translated_text'] = translated_text
        translated_segments.append(seg)
        # 增加一小段延迟，防止免费接口被封或返回原样
        time.sleep(0.5)
        if (i+1) % 10 == 0:
            print(f"Translated {i+1}/{len(segments)} segments...")
    return translated_segments


