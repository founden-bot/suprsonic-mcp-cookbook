"""Pipecat / Python audio pipeline: diarized video/audio transcription + voice synthesis on one key."""
import base64
import os
import requests

HEADERS = {
    "Authorization": f"Bearer {os.environ['SUPRSONIC_API_KEY']}",
    "Content-Type": "application/json",
}

def transcribe_and_narrate(audio_url: str, out_mp3: str = "narration.mp3") -> str:
    tx = requests.post(
        "https://suprsonic.ai/v1/audio/transcribe",
        headers=HEADERS,
        json={"audio_url": audio_url, "speaker_labels": True},
        timeout=60,
    ).json()
    transcript = (tx.get("data") or {}).get("transcript", "")

    tts = requests.post(
        "https://suprsonic.ai/v1/speech/synthesize",
        headers=HEADERS,
        json={"text": transcript[:400] or "Transcription complete.", "encoding": "mp3"},
        timeout=30,
    ).json()
    audio_b64 = (tts.get("data") or {}).get("audio_base64", "")
    if audio_b64:
        with open(out_mp3, "wb") as f:
            f.write(base64.b64decode(audio_b64))
    return transcript


if __name__ == "__main__":
    text = transcribe_and_narrate("https://www.youtube.com/watch?v=jNQXAC9IVRw")
    print(f"Transcribed {len(text)} chars -> saved narration.mp3")
