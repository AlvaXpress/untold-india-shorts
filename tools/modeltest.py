import json, os, urllib.request
T = os.environ["GITHUB_TOKEN"]
tests = [("https://models.github.ai/inference/chat/completions", "openai/gpt-4.1"),
         ("https://models.inference.ai.azure.com/chat/completions", "gpt-4o"),
         ("https://models.github.ai/inference/chat/completions", "openai/gpt-4o-mini")]
for url, model in tests:
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": "Reply with the single word: pong"}], "max_tokens": 10}).encode()
    for hdr in ({"Authorization": "Bearer " + T, "Content-Type": "application/json"},):
        req = urllib.request.Request(url, data=body, method="POST", headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=60) as f:
                print("TEST", url, model, f.status, repr(f.read().decode()[:300]))
        except Exception as e:
            print("TEST", url, model, "ERR", repr(e)[:200], getattr(e, "read", lambda: b"")()[:300])
