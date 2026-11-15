#!/usr/bin/env python3
"""Generate demo narration with ElevenLabs Adam; credentials stay in the local env.
Run with the backend uv environment. This is a recording tool, not a product feature.
"""
from pathlib import Path
import argparse
import os
from dotenv import load_dotenv
from elevenlabs import ElevenLabs, VoiceSettings

ROOT = Path(__file__).resolve().parents[1]

def client():
    load_dotenv(ROOT / '.env.local', override=True)
    return ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

def generate(text: str, output: Path):
    api = client()
    voices = api.voices.get_all().voices
    matches = [v for v in voices if v.name.split(' - ')[0].strip().casefold() == 'adam']
    if not matches:
        raise RuntimeError('Adam is not available in this account; no substitute voice was selected.')
    voice = matches[0]
    audio = api.text_to_speech.convert(
        text=text, voice_id=voice.voice_id,
        model_id=os.getenv('ELEVENLABS_MODEL_ID', 'eleven_v4'),
        output_format='mp3_44100_128',
        voice_settings=VoiceSettings(stability=0.5, similarity_boost=0.75),
    )
    # Keep a completed file only after the response has been successfully consumed.
    data = b''.join(audio)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    return {'voice_name': voice.name, 'voice_id': voice.voice_id, 'bytes': len(data)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('text_file', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        print(generate(args.text_file.read_text(), args.output))
    except Exception as exc:
        # Never echo authenticated requests, headers or credentials.
        print(f'Voice generation failed: {type(exc).__name__}; status={getattr(exc, "status_code", "unknown")}')
        raise SystemExit(1)
