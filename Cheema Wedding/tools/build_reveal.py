"""The picture under the scratch foil: the heart-shaped calligraphy of Qur'an 78:8, "And We created you in pairs".

    python tools/build_reveal.py walima-silver    silver on deep plum        (needs: pip install playwright pillow numpy opencv-python)
    python tools/build_reveal.py barat            gold on black - not in use: the Barat keeps its red-thread picture

The lettering is traced from tools/reveal-source.png (the picture the family chose; it is small, so the
letter shapes are lifted from it as a clean mask and never redrawn), given a foil finish and set in the
oval of the cameo. Writes <card>/public/assets/card/pairs-reveal.webp (736 x 1064, the cameo's own shape).
"""
import asyncio, base64, io, os, sys
import numpy as np, cv2
from PIL import Image
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
W, H = 736, 1064

# foil: gradient stops (dark, mid, light, highlight) for the metal, background (centre, edge), caption, ring
THEMES = {
    "barat": dict(metal=[(118, 82, 14), (201, 152, 38), (240, 205, 96), (255, 244, 190)],
                  bg=("#1d1811", "#070604"), caption="#e7c66a", small="#c9a24a", ring="#c9a24a"),
    "walima-silver": dict(metal=[(108, 100, 118), (172, 165, 182), (224, 219, 231), (255, 255, 255)],
                          bg=("#3b3242", "#18131c"), caption="#e3deea", small="#b9b1c4", ring="#b9b1c4"),
}

def lettering(scale=8):
    """The calligraphy alone, as a clean anti-aliased mask (scale x the source), from the gold on black."""
    src = np.asarray(Image.open(os.path.join(HERE, "reveal-source.png")).convert("RGB")).astype(np.float32)
    x0, y0, x1, y1 = 86, 74, 302, 272                       # the heart of lettering, without the caption below it
    red = src[y0:y1, x0:x1, 0]                              # gold is bright in red, the black disc is not
    cov = np.clip(red / 205.0, 0, 1)
    big = cv2.resize(cov, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), scale * 0.42)       # rounds off the pixel steps, keeps the pen shapes
    a = np.clip((big - 0.44) / 0.12, 0, 1)                  # a firm edge again
    a = a * a * (3 - 2 * a)
    ys, xs = np.nonzero(a > 0.5)
    return a[ys.min() - 4:ys.max() + 5, xs.min() - 4:xs.max() + 5]

def foil(a, stops):
    """Colour the mask like pressed foil: a slow diagonal sweep of the metal, a bevel lit from the upper left."""
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / w * 0.55 + yy / h * 0.75)                     # 0 .. 1.3 across the heart
    band = 0.5 + 0.5 * np.sin(t * 7.0 + 0.6) * 0.55 + 0.18 * np.sin(t * 19.0)   # soft bright and dark bands
    band = np.clip(band, 0, 1)
    soft = cv2.GaussianBlur(a, (0, 0), max(1.5, w / 260))   # the bevel: slope of a softened copy of the shape
    gx = cv2.Sobel(soft, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(soft, cv2.CV_32F, 0, 1, ksize=3)
    lit = np.clip((-gx - gy) * (w / 60.0), -1, 1)           # light from the upper left
    v = np.clip(band * 0.74 + 0.15 + lit * 0.33, 0, 1)
    st = np.array(stops, np.float32); pos = np.array([0, .42, .8, 1], np.float32)
    rgb = np.stack([np.interp(v, pos, st[:, i]) for i in range(3)], -1)
    return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)

def b64(data, mime): return f"data:{mime};base64," + base64.b64encode(data).decode()

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,600&display=swap">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 736px; height: 1064px; overflow: hidden; }
body { position: relative; background: radial-gradient(ellipse 62% 56% at 50% 45%, __BG_A__, __BG_B__ 100%); }
.ring { position: absolute; inset: 30px; border-radius: 50%; border: 3px solid __RING__; opacity: .5; }
.ring::after { content: ""; position: absolute; inset: 9px; border-radius: 50%; border: 1.5px solid __RING__; opacity: .7; }
.glow { position: absolute; left: 50%; top: 452px; width: 620px; height: 560px; translate: -50% -50%;
  background: radial-gradient(closest-side, __RING__, transparent); opacity: .13; }
img { position: absolute; left: 50%; top: 452px; width: 500px; height: auto; translate: -50% -50%;
  filter: drop-shadow(0 2px 3px rgba(0,0,0,.55)); }
.cap { position: absolute; left: 0; right: 0; top: 736px; text-align: center; white-space: nowrap;
  font: italic 600 44px/1 "Cormorant Garamond", Georgia, serif; color: __CAP__; letter-spacing: .01em; text-shadow: 0 1px 2px rgba(0,0,0,.5); }
.ref { position: absolute; left: 0; right: 0; top: 800px; text-align: center;
  font: 600 30px/1 "Cormorant Garamond", Georgia, serif; color: __SMALL__; letter-spacing: .22em; padding-left: .22em; }
.ref::before, .ref::after { content: ""; display: inline-block; vertical-align: middle; width: 54px; height: 1.5px; background: __SMALL__; opacity: .7; margin: 0 18px; }
</style></head><body>
<div class="ring"></div><div class="glow"></div>
<img src="__ART__">
<p class="cap">&ldquo;And We created you in pairs&rdquo;</p>
<p class="ref">78 : 8</p>
</body></html>"""

async def main(card):
    if card not in THEMES: sys.exit("card must be one of: " + ", ".join(THEMES))
    T = THEMES[card]
    art = Image.fromarray(foil(lettering(), T["metal"]), "RGBA")
    art = art.resize((1500, round(art.height * 1500 / art.width)), Image.LANCZOS)      # 3x the 500 px it is shown at
    buf = io.BytesIO(); art.save(buf, "PNG")
    html = PAGE
    for k, v in {"__ART__": b64(buf.getvalue(), "image/png"), "__BG_A__": T["bg"][0], "__BG_B__": T["bg"][1],
                 "__RING__": T["ring"], "__CAP__": T["caption"], "__SMALL__": T["small"]}.items():
        html = html.replace(k, v)
    out = os.path.join(ROOT, card, "public", "assets", "card", "pairs-reveal.webp")
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.set_content(html, wait_until="load")
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500)
        if not await pg.evaluate("document.fonts.check('italic 600 44px \"Cormorant Garamond\"')"):
            sys.exit("caption font did not load - nothing written")
        shot = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
        await br.close()
    shot.resize((W, H), Image.LANCZOS).save(out, "WEBP", quality=90, method=6)
    print(f"made      {card}/public/assets/card/pairs-reveal.webp ({W} x {H}, {os.path.getsize(out) // 1024} KB)")

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else ""))
