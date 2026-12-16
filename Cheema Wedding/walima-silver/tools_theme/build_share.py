"""Walima, silver version: the home-screen icons, made from the real page.

    python tools_theme/build_share.py        (needs: pip install playwright pillow; re-runnable)

It serves public/ on a private port, photographs the closed envelope exactly as a guest sees it, and makes
    assets/envelope/app-512.png, app-192.png, app-180.png   the seal on the leaves (same framing as the Barat's)

The link-preview picture (assets/envelope/og-preview.jpg, with the title and the names) is made by the shared
tool one folder up:   python tools/build_cover.py walima-silver
"""
import asyncio, io, os, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.normpath(os.path.join(HERE, "..", "public"))
ENV = os.path.join(PUB, "assets", "envelope")

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

async def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=PUB))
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
        await br.close()
    srv.shutdown()
    k = shot.width / 800; cx, cy, sw = (v * k for v in box)

    # the seal fills about 61% of the width, as on the Barat's icon
    side = sw / .61
    sq = shot.crop((round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)))
    for n in (512, 192, 180):
        sq.resize((n, n), Image.LANCZOS).save(os.path.join(ENV, f"app-{n}.png"), optimize=True)
        print("made      assets/envelope/app-%d.png" % n)

if __name__ == "__main__":
    asyncio.run(main())
