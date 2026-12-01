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


def synthesize(text, cfg, mp3_path, retries=3):
    last = None
    for _ in range(retries):
        try:
            return asyncio.run(_speak(text, cfg["voice"], cfg["voice_rate"],
                                      cfg["voice_pitch"], mp3_path))
        except Exception as e:  # network hiccups happen; retry
            last = e
    raise RuntimeError(f"TTS failed after {retries} tries: {last}")
