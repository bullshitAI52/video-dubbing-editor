import asyncio
import os
from tts_engine import generate_natural_en_voice

async def main():
    text = "Hello! This is a test of the natural English text-to-speech system. I hope you find the pronunciation smooth and realistic, not stiff at all."
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    output_path = os.path.join(output_dir, "test_en.mp3")
    print("Testing natural English TTS...")
    await generate_natural_en_voice(text, output_path)
    print(f"Test complete. Audio saved to: {output_path}")
    print("Please play the file to verify the quality.")

if __name__ == "__main__":
    asyncio.run(main())
