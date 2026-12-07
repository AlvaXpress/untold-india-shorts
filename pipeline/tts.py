"""Free AI narration with Microsoft Edge neural voices (edge-tts, no API key).

Returns word timings so captions stay in sync with the voice.
"""
import asyncio


async def _speak(text, voice, rate, pitch, mp3_path):
    import edge_tts

    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError:  # older edge-tts versions send word boundaries by default
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)

    words = []
    with open(mp3_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7  # 100-nanosecond units -> seconds
                words.append({"word": chunk["text"], "start": start,
                              "end": start + chunk["duration"] / 1e7})
    return words


BACKUP_VOICE = {"hi-IN-MadhurNeural": "hi-IN-SwaraNeural", "hi-IN-SwaraNeural": "hi-IN-MadhurNeural"}


def synthesize(text, cfg, mp3_path, retries=6):
    """The free voice service sometimes drops the connection for a while: wait longer
    between tries, and for the last two tries use the other Hindi voice."""
    import time

    last = None
    for i in range(retries):
        voice = cfg["voice"]
        if i >= retries - 2:
            voice = BACKUP_VOICE.get(voice, voice)
        try:
            return asyncio.run(_speak(text, voice, cfg["voice_rate"], cfg["voice_pitch"], mp3_path))
        except Exception as e:  # network hiccups happen; retry
            last = e
            print(f"   voice try {i + 1}/{retries} failed ({voice}): {str(e)[:100]}")
            time.sleep(min(10 * 2 ** i, 120))
    raise RuntimeError(f"TTS failed after {retries} tries: {last}")
