"""The link-preview picture (what WhatsApp shows when the link is shared), made from the real page.

    python tools/build_cover.py barat
    python tools/build_cover.py walima-silver        (needs: pip install playwright pillow; re-runnable)

It reads the event and the two names from <card>/public/scripts/config.js, photographs that card's closed
envelope exactly as a guest sees it, and writes <card>/public/assets/envelope/og-preview.jpg (1086 x 1448):
    "<Event> Invitation", the two names, the envelope, "Tap to open the envelope".
"""
import asyncio, base64, io, os, re, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
from playwright.async_api import async_playwright

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

# colours per card: paper (centre, edge), title, names, small line, rules/ornament, shadow (r,g,b), grain tint
THEMES = {
    "barat": dict(paper=("#fbf5ea", "#e9dcc5"), title="#8a6a3c", names="#4a3820", tap="#6b5230", rule="#9a7a48",
                  shadow="70,48,20", grain=".42 0 0 0 0 .31 0 0 0 0 .17"),
    "walima-silver": dict(paper=("#ebe8f0", "#d3cdd9"), title="#352c37", names="#352c37", tap="#46414c", rule="#6c6573",
                          shadow="35,22,38", grain=".45 0 0 0 0 .4 0 0 0 0 .5"),
}

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def b64(data, mime): return f"data:{mime};base64," + base64.b64encode(data).decode()

OG = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500;1,600&display=swap">
<style>
@font-face { font-family: "Alex Brush"; src: url("__FONT__") format("truetype"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1086px; height: 1448px; overflow: hidden; }
body { position: relative;
  background:
    radial-gradient(ellipse 75% 55% at 50% 44%, rgba(255,255,255,.75), rgba(255,255,255,0) 70%),
    radial-gradient(ellipse 120% 100% at 50% 50%, __PAPER_A__ 40%, __PAPER_B__ 100%); }
/* fine paper grain */
body::before { content: ""; position: absolute; inset: 0; opacity: .5; mix-blend-mode: multiply;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 __GRAIN__ 0 0 0 .1 0'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)'/%3E%3C/svg%3E"); }
/* engraved double rule round the edge, like the date panel on the page */
.frame { position: absolute; inset: 34px; border: 1.5px solid __RULE__; opacity: .55; }
.frame::before { content: ""; position: absolute; inset: 9px; border: 1px solid __RULE__; opacity: .6; }
h1 { position: absolute; left: 0; right: 0; top: 80px; text-align: center; font: 400 128px/1 "Alex Brush", cursive; color: __TITLE__; letter-spacing: .01em; }
h2 { position: absolute; left: 0; right: 0; top: 232px; text-align: center; white-space: nowrap;
  font: italic 600 54px/1 "Cormorant Garamond", Georgia, serif; color: __NAMES__; letter-spacing: .015em; }
h2 i { font-weight: 500; padding: 0 .12em; opacity: .8; }
.orn { position: absolute; left: 50%; width: 420px; height: 26px; margin-left: -210px; }
.orn.a { top: 312px; } .orn.b { top: 1322px; }
.env { position: absolute; left: 50%; top: 364px; width: 536px; height: 785px; margin-left: -268px; border-radius: 6px; overflow: hidden;
  box-shadow: 0 1px 2px rgba(__SHADOW__,.35), 0 18px 36px rgba(__SHADOW__,.3), 0 44px 80px rgba(__SHADOW__,.22); }
.env img { display: block; width: 100%; height: 100%; }
p { position: absolute; left: 0; right: 0; top: 1218px; text-align: center; font: italic 500 56px/1 "Cormorant Garamond", Georgia, serif; color: __TAP__; letter-spacing: .02em; }
</style></head><body>
<div class="frame"></div>
<h1>__EVENT__ Invitation</h1>
<h2 id="names">__NAME1__ <i>__JOIN__</i> __NAME2__</h2>
__ORN_A__
<div class="env"><img src="__ENV__"></div>
<p>Tap to open the envelope</p>
__ORN_B__
</body></html>"""

ORN = """<svg class="orn %s" viewBox="0 0 420 26"><g fill="none" stroke="__RULE__" stroke-width="1.4" stroke-linecap="round">
<path d="M0 13H180M240 13H420"/></g><g fill="__RULE__"><path d="M210 1l5 12-5 12-5-12Z"/><path d="M198 13l12-5 12 5-12 5Z" opacity=".75"/>
<circle cx="188" cy="13" r="2"/><circle cx="232" cy="13" r="2"/></g></svg>"""

def wording(pub):
    js = open(os.path.join(pub, "scripts", "config.js"), encoding="utf-8").read()
    def get(key):
        m = re.search(r'^\s*%s:\s*"([^"]*)"' % key, js, re.M)
        if not m: sys.exit(f"config.js: no {key}")
        return m.group(1)
    return get("eventName"), get("name1"), get("joiner"), get("name2")

async def main(card):
    if card not in THEMES: sys.exit("card must be one of: " + ", ".join(THEMES))
    T = THEMES[card]
    pub = os.path.join(ROOT, card, "public")
    out = os.path.join(pub, "assets", "envelope", "og-preview.jpg")
    event, n1, join, n2 = wording(pub)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=pub))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    async with async_playwright() as p:
        br = await p.chromium.launch()
        # the closed envelope, still (no pulse, no sheen): 800 px column, the artwork drawn 900 x 1950 behind it
        ctx = await br.new_context(viewport={"width": 800, "height": 1950}, device_scale_factor=2, reduced_motion="reduce")
        pg = await ctx.new_page()
        await pg.goto(url, wait_until="load"); await pg.wait_for_timeout(2500)
        box = await pg.evaluate("(() => { const r = document.querySelector('#seal').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width]; })()")
        shot = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
        await ctx.close()
        k = shot.width / 800; cy = box[1] * k

        # the envelope cropped round the seal (536 x 785), set on the card's own paper
        w = shot.width; h = w * 785 / 536
        env = shot.crop((0, round(cy - h / 2), w, round(cy + h / 2))).resize((1072, 1570), Image.LANCZOS)
        buf = io.BytesIO(); env.save(buf, "JPEG", quality=92)
        font = open(os.path.join(pub, "assets", "card", "AlexBrush-Regular.ttf"), "rb").read()
        html = OG.replace("__ORN_A__", ORN % "a").replace("__ORN_B__", ORN % "b")
        for key, val in {"__FONT__": b64(font, "font/ttf"), "__ENV__": b64(buf.getvalue(), "image/jpeg"),
                         "__PAPER_A__": T["paper"][0], "__PAPER_B__": T["paper"][1], "__TITLE__": T["title"], "__NAMES__": T["names"],
                         "__TAP__": T["tap"], "__RULE__": T["rule"], "__SHADOW__": T["shadow"], "__GRAIN__": T["grain"],
                         "__EVENT__": event, "__NAME1__": n1, "__JOIN__": join.replace("&", "&amp;"), "__NAME2__": n2}.items():
            html = html.replace(key, val)
        ctx = await br.new_context(viewport={"width": 1086, "height": 1448}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.set_content(html, wait_until="load")
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(600)
        fonts = await pg.evaluate("[document.fonts.check('128px \"Alex Brush\"'), document.fonts.check('italic 600 54px \"Cormorant Garamond\"')]")
        if not all(fonts): sys.exit(f"fonts did not load (script, serif): {fonts} - nothing written")
        # long names: shrink the line until it sits inside the frame
        size = await pg.evaluate("""(() => { const e = document.getElementById('names'); let s = 54;
            const wide = () => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().width; };
            while (wide() > 930 && s > 30) { s -= 1; e.style.fontSize = s + 'px'; } return [s, Math.round(wide())]; })()""")
        og = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
        og.save(out, quality=88, optimize=True, progressive=True)
        print(f"made      {card}/public/assets/envelope/og-preview.jpg {og.size} {os.path.getsize(out) // 1024} KB | "
              f"{event} Invitation | {n1} {join} {n2} | names {size[0]}px, {size[1]}px wide")
        await br.close()
    srv.shutdown()

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else ""))
