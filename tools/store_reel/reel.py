"""AlvaXpress "how to shop" reel: films the real website on a phone-sized screen,
adds an AI voice-over, captions and light music. 1080x1920, 30 fps.

python tools/store_reel/reel.py --site https://alvaxpress.store --out out/store-reel.mp4
(--no-tts makes a silent test with estimated timings)
"""
import argparse, asyncio, base64, json, os, random, shutil, subprocess, time

STEPS = [  # (key, caption, voice line)
    ("home", "How to shop on AlvaXpress", "Shopping on AlvaXpress is super easy. Let me show you how."),
    ("pick", "1. Pick a product", "Scroll and pick any product you like."),
    ("opts", "2. Choose colour & size", "Choose your colour and your size."),
    ("cart", "3. Add to cart", "Tap Add to cart. Your bag shows the total right away."),
    ("addr", "4. Enter your address", "Now enter your name, phone and delivery address."),
    ("pay", "5. Pay by UPI or COD", "Pay easily by U P I, or choose cash on delivery. Done! Your order is placed."),
    ("dz", "Want your own design?", "Want something unique? Open Design Yourself."),
    ("dz2", "Add your photo or text", "Add your photo or your text, move it, zoom it, and see the mockup instantly."),
    ("end", "alvaxpress.store", "Shop now at alvaxpress dot store. Faith. Fit. Fearless."),
]
VOICE, RATE = "en-IN-NeerjaNeural", "+8%"
W, H = 1080, 1920


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


async def tts(text, path):
    import edge_tts
    for i in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
            return
        except Exception as e:  # network hiccup
            if i == 3:
                raise
            await asyncio.sleep(2)


TAP_JS = """([x,y])=>{const d=document.createElement('div');d.style.cssText=`position:fixed;left:${x-26}px;top:${y-26}px;width:52px;height:52px;border-radius:50%;background:rgba(224,4,12,.35);border:3px solid #e0040c;z-index:2147483647;pointer-events:none;transition:transform .45s,opacity .45s`;document.body.appendChild(d);requestAnimationFrame(()=>{d.style.transform='scale(1.6)';d.style.opacity='0'});setTimeout(()=>d.remove(),600)}"""
CLEAN_CSS = "#instBar,#cbPop,#gfBox,#gfChip,.ckb,#ckB,#appInst{display:none!important}"


class Film:
    def __init__(self, page, cdp, frames_dir):
        self.page, self.cdp, self.dir, self.frames, self.n = page, cdp, frames_dir, [], 0

    async def start(self):
        def on_frame(ev):
            self.n += 1
            p = os.path.join(self.dir, f"f{self.n:05d}.jpg")
            with open(p, "wb") as f:
                f.write(base64.b64decode(ev["data"]))
            self.frames.append((ev["metadata"]["timestamp"], p))
            asyncio.ensure_future(self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
        self.cdp.on("Page.screencastFrame", on_frame)
        await self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": W, "maxHeight": H, "everyNthFrame": 1})

    async def stop(self):
        await self.cdp.send("Page.stopScreencast")


async def tap(page, sel, nth=0):
    loc = page.locator(sel).nth(nth)
    await loc.scroll_into_view_if_needed(timeout=8000)
    await page.wait_for_timeout(250)
    b = await loc.bounding_box()
    if b:
        await page.evaluate(TAP_JS, [b["x"] + b["width"] / 2, b["y"] + b["height"] / 2])
        await page.wait_for_timeout(280)
    await loc.click(timeout=8000)


async def smooth_scroll(page, dy, ms=1400):
    steps = max(1, ms // 33)
    for _ in range(steps):
        await page.evaluate(f"window.scrollBy(0,{dy / steps})")
        await page.wait_for_timeout(33)


async def type_slow(page, sel, text):
    await tap(page, sel)
    await page.locator(sel).press_sequentially(text, delay=28)


async def clean(page):
    await page.add_style_tag(content=CLEAN_CSS)
    for s in ["#ckB button", "#instX", "#gfX", "#cbX", "#annx"]:
        try:
            if await page.locator(s).first.is_visible():
                await page.locator(s).first.click(timeout=1500)
        except Exception:
            pass


async def record(site, durs, work, logo_path):
    from playwright.async_api import async_playwright
    marks = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 432, "height": 768}, device_scale_factor=2.5, is_mobile=True, has_touch=True,
                                  user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
        await ctx.add_init_script("try{localStorage.setItem('ck:v1',JSON.stringify({a:0,t:Date.now()}))}catch(e){}")  # cookie banner answered: no analytics from this robot
        if os.environ.get("STUB_PRODUCTS"):  # local test only
            data = json.load(open(os.environ["STUB_PRODUCTS"]))
            async def api(route):
                u = route.request.url
                if "/api/products" in u: await route.fulfill(json=data)
                elif "/api/design" in u: await route.fulfill(json={"ok": True, "id": "dtest"})
                else: await route.fulfill(json={})
            await ctx.route("**/api/**", api)
            await ctx.route("**/tst/*", lambda r: r.fulfill(path="/home/claude/pod-app/img/" + r.request.url.split("/tst/")[1]))
            await ctx.route("**/fonts.g*/**", lambda r: r.abort())
        page = await ctx.new_page()
        await page.goto(site + "/", wait_until="networkidle", timeout=60000)
        await page.wait_for_timeout(1500)
        await clean(page)
        prods = await page.evaluate("fetch('/api/products').then(r=>r.json())")
        # a product with real photo, colours/sizes, in stock, not a design/calendar/print product
        def ok(x):
            cats = x.get("categories") or [x.get("category")]
            st = x.get("stock")
            return x.get("images") and not x.get("design") and not x.get("calendar") and not x.get("print") and not x.get("draft") \
                and not x.get("direct") and (st is None or st == "" or (isinstance(st, (int, float)) and st > 0)) \
                and "digital" not in cats and (x.get("sizes") or x.get("colors"))
        cand = [x for x in prods if ok(x)]
        cand.sort(key=lambda x: (not x.get("best"), not x.get("featured"), -(x.get("createdAt") or 0)))
        prod = cand[0] if cand else prods[0]
        dzp = next((x for x in prods if "alvax" in (x.get("name") or "").lower() and (x.get("design") or {}).get("enabled")), None)
        print("product:", prod.get("name"), "| design:", dzp and dzp.get("name"))

        cdp = await ctx.new_cdp_session(page)
        film = Film(page, cdp, os.path.join(work, "frames"))
        await film.start()

        async def step(key, body):
            t0 = time.time()
            marks[key] = t0
            await body()
            left = durs[key] + 0.35 - (time.time() - t0)
            if left > 0:
                await page.wait_for_timeout(int(left * 1000))
                # keep a frame coming on still screens
            await page.evaluate("document.body.style.outline=document.body.style.outline?'':'0px solid transparent'")

        async def s_home():
            await page.wait_for_timeout(600)
            await smooth_scroll(page, 900, 2200)
            await page.wait_for_timeout(300)
            await smooth_scroll(page, -900, 900)

        async def s_pick():
            await page.evaluate("id=>{location.hash='#/shop'}", prod["id"])
            await page.wait_for_timeout(1500)
            await clean(page)
            await smooth_scroll(page, 500, 1200)
            card = f'a[href="#/p/{prod["id"]}"]'
            if await page.locator(card).count():
                await tap(page, card)
            else:
                await page.evaluate("id=>{location.hash='#/p/'+encodeURIComponent(id)}", prod["id"])
            await page.wait_for_timeout(1500)
            await clean(page)

        async def s_opts():
            for opt in ["color", "size"]:
                pills = page.locator(f'[data-opt="{opt}"] .pill:not([disabled])')
                if await pills.count():
                    await tap(page, f'[data-opt="{opt}"] .pill:not([disabled])', min(1, await pills.count() - 1))
                    await page.wait_for_timeout(500)

        async def s_cart():
            sel = '.big [data-act="add"]' if await page.locator('.big [data-act="add"]').count() else '[data-act="add"][data-detail]'
            await tap(page, sel)
            await page.wait_for_timeout(1300)
            if not await page.locator("#panel.open").count():
                await page.evaluate("document.getElementById('cartBtn').click()")
            await page.wait_for_timeout(900)

        async def s_addr():
            await tap(page, "#toDetails")
            await page.wait_for_timeout(700)
            await type_slow(page, "#nm", "Kavya Shetty")
            await type_slow(page, "#ph", "9876543210")
            await type_slow(page, "#ad", "12, Temple Road, Udupi")
            await type_slow(page, "#pin", "576101")
            try:
                await page.select_option("#st", label="Karnataka")
            except Exception:
                pass

        async def s_pay():
            await tap(page, "#toPay")
            await page.wait_for_timeout(1500)
            await smooth_scroll(page, 400, 1500)
            await page.evaluate("()=>{const p=document.getElementById('panel');if(p)p.scrollBy({top:500,behavior:'smooth'})}")

        async def s_dz():
            r = await page.goto(site + "/design" + (f"#p={dzp['id']}" if dzp else ""), wait_until="networkidle", timeout=60000)
            if r and r.status >= 400: await page.goto(site + "/design.html" + (f"#p={dzp['id']}" if dzp else ""), wait_until="networkidle", timeout=60000)
            await page.add_style_tag(content=CLEAN_CSS)
            await page.wait_for_timeout(1200)
            if await page.locator('[data-col]').count():
                await tap(page, '[data-col]', min(1, await page.locator('[data-col]').count() - 1))
                await page.wait_for_timeout(500)
            if await page.locator('[data-size]').count():
                await tap(page, '[data-size]', min(2, await page.locator('[data-size]').count() - 1))
            await page.wait_for_timeout(400)
            if await page.locator('#cz').count():
                await tap(page, '#cz')

        async def s_dz2():
            await page.wait_for_timeout(500)
            if await page.locator('[data-side="back"]').count():
                await tap(page, '[data-side="back"]')
                await page.wait_for_timeout(400)
            async with page.expect_file_chooser() as fc:
                await tap(page, '#up')
            await (await fc.value).set_files(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alvax.png"))
            await page.wait_for_timeout(1600)
            await tap(page, '#at')
            await page.wait_for_timeout(400)
            await page.fill('#tx', '')
            await page.locator('#tx').press_sequentially('MY STYLE', delay=60)
            await page.wait_for_timeout(500)
            await tap(page, '#rv')
            await page.wait_for_timeout(1800)

        async def s_end():
            logo = base64.b64encode(open(logo_path, "rb").read()).decode()
            await page.set_content(f"""<html><body style="margin:0;height:100vh;background:#000;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Arial,sans-serif;text-align:center">
            <img src="data:image/png;base64,{logo}" style="width:62%;max-width:300px;border-radius:24px">
            <div style="font-size:34px;font-weight:800;margin-top:28px;letter-spacing:.5px">alvaxpress.store</div>
            <div style="margin-top:14px;font-size:18px;color:#ccc">Custom prints · Fashion · Gifts</div>
            <div style="margin-top:26px;background:#e0040c;color:#fff;font-weight:800;font-size:22px;padding:14px 34px;border-radius:999px">SHOP NOW</div></body></html>""")
            await page.wait_for_timeout(400)

        bodies = dict(home=s_home, pick=s_pick, opts=s_opts, cart=s_cart, addr=s_addr, pay=s_pay, dz=s_dz, dz2=s_dz2, end=s_end)
        for key, _, _ in STEPS:
            try:
                await step(key, bodies[key])
            except Exception as e:
                print("step", key, "problem:", repr(e)[:200])
                await page.wait_for_timeout(int(durs[key] * 1000))
        t_end = time.time()
        await film.stop()
        await b.close()
    return film.frames, marks, t_end


def build(frames, marks, t_end, durs, work, out, with_audio):
    t0 = marks[STEPS[0][0]]
    frames = [(t, p) for t, p in frames if t >= t0 - 0.05]
    total = t_end - t0
    lst = os.path.join(work, "frames.txt")
    with open(lst, "w") as f:
        for i, (t, p) in enumerate(frames):
            nxt = frames[i + 1][0] if i + 1 < len(frames) else t_end
            f.write(f"file '{p}'\nduration {max(0.001, nxt - max(t, t0)):.4f}\n")
        f.write(f"file '{frames[-1][1]}'\n")
    # captions (ASS), one per step
    def ts(x):
        return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    ass = os.path.join(work, "cap.ass")
    keys = [k for k, _, _ in STEPS]
    with open(ass, "w") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                "Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H000C04E0,&H000C04E0,1,0,0,0,100,100,0,0,3,18,0,2,60,60,330,1\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for i, (k, cap, _) in enumerate(STEPS):
            if k == "end":
                continue
            s = marks[k] - t0
            e = (marks[keys[i + 1]] - t0) if i + 1 < len(keys) else total
            f.write(f"Dialogue: 0,{ts(s)},{ts(e - 0.05)},Cap,,0,0,0,,{{\\fad(150,150)}}{cap}\n")
    silent = os.path.join(work, "video.mp4")
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=white,fps=30,ass={ass},format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-t", f"{total:.2f}", silent + ".tmp.mp4"])
    os.replace(silent + ".tmp.mp4", silent)
    if not with_audio:
        shutil.copy(silent, out)
        return
    # voice lines at their step start + upbeat light music
    ins, flt = ["-i", silent], []
    for i, (k, _, _) in enumerate(STEPS):
        ins += ["-i", os.path.join(work, f"v_{k}.mp3")]
        d = int((marks[k] - t0 + 0.15) * 1000)
        flt.append(f"[{i + 1}:a]adelay={d}|{d},volume=1.6[v{i}]")
    n = len(STEPS)
    rnd = random.Random(7)
    notes = [261.63, 329.63, 392.0, 523.25, 392.0, 329.63, 293.66, 349.23, 440.0, 587.33, 440.0, 349.23]
    beat = 0.25
    arp = "+".join(f"(between(mod(t,{beat * len(notes)}),{i * beat},{i * beat + beat})*sin(2*PI*{f}*t)*exp(-6*mod(t,{beat})))" for i, f in enumerate(notes))
    kick = f"0.9*sin(2*PI*55*t)*exp(-18*mod(t,{beat * 2}))"
    music = f"aevalsrc='0.10*({arp})+0.12*({kick})':s=44100:d={total + 1:.2f},lowpass=f=3500,afade=t=in:d=1,afade=t=out:st={max(0, total - 2):.2f}:d=2[m]"
    flt.append(music)
    mix = "".join(f"[v{i}]" for i in range(n))
    flt.append(f"{mix}amix=inputs={n}:normalize=0[vo];[m]volume=0.55[mm];[vo][mm]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    sh(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="https://alvaxpress.store")
    ap.add_argument("--out", default="out/store-reel.mp4")
    ap.add_argument("--logo", default=os.path.join(os.path.dirname(__file__), "logo.png"))
    ap.add_argument("--no-tts", action="store_true")
    a = ap.parse_args()
    work = os.path.abspath("work_reel")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(os.path.join(work, "frames"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    durs = {}
    for k, _, line in STEPS:
        if a.no_tts:
            durs[k] = 0.42 * len(line.split()) + 0.6
        else:
            p = os.path.join(work, f"v_{k}.mp3")
            asyncio.run(tts(line, p))
            durs[k] = dur(p)
    print("voice timings:", json.dumps({k: round(v, 2) for k, v in durs.items()}))
    frames, marks, t_end = asyncio.run(record(a.site.rstrip("/"), durs, work, a.logo))
    print("frames:", len(frames), "length:", round(t_end - marks["home"], 1), "s")
    build(frames, marks, t_end, durs, work, a.out, not a.no_tts)
    print("done:", a.out)


if __name__ == "__main__":
    main()
