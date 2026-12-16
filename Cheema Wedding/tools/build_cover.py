"""The link-preview picture (what WhatsApp shows when the link is shared).

    python tools/build_cover.py barat
    python tools/build_cover.py walima-silver        (needs: pip install playwright pillow numpy opencv-python; re-runnable)

Both are made from tools/cover-base.jpg: the textured cover of the Nikkah card (cream paper, ginkgo leaves in
two corners, the envelope lying on it), already carrying "Barat Invitation" and the U & M seal.
    - the small ornament under the title makes way for the two names (read from <card>/public/scripts/config.js),
      and the envelope moves down a little to give them room
    - walima-silver: the whole picture is turned to the silver clay of that card (paper light, envelope darker,
      gold edges and lettering pewter), the title is rewritten "Walima Invitation" in the same script, and the
      seal is that card's own pewter U & A seal
Writes <card>/public/assets/envelope/og-preview.jpg (1086 x 1448, kept under 300 KB so WhatsApp shows it large).
"""
import asyncio, io, os, re, sys
import numpy as np, cv2
from PIL import Image
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
W, H = 1086, 1448
ENV = (261.0, 306.0, 824.5, 1129.0)        # the envelope in the base picture: left, top, right, bottom
BLOCK = (214, 286, 882, 1188)              # the envelope with the shadow round it
DOWN = 28                                  # how far the envelope moves down
TITLE_BOX = (128, 88, 967, 224)            # where the title sits (its foot stays on the bottom edge)
NAMES_Y = 271                              # middle of the names line
SEAL = (0.292, 455.2, 643.8)               # the seal artwork (600 x 660) in the base picture: scale, left, top

THEMES = {
    "barat": dict(silver=False, names=((122, 93, 50), (104, 79, 42))),
    "walima-silver": dict(silver=True, title=((58, 48, 61), (44, 36, 47)), names=((66, 56, 70), (54, 45, 58))),
}

def wording(pub):
    js = open(os.path.join(pub, "scripts", "config.js"), encoding="utf-8").read()
    def get(key):
        m = re.search(r'^\s*%s:\s*"([^"]*)"' % key, js, re.M)
        if not m: sys.exit(f"config.js: no {key}")
        return m.group(1)
    return get("eventName"), get("name1"), get("joiner"), get("name2")

# ---------- the paper ----------
def grain(shape, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32), (0, 0), 0.7)
    return n / n.std()

def erase_ink(img, title_too):
    """Paint out the ornament under the title (and the title itself) with paper: filled in from the paper round it,
    smoothed, and given the same fine grain as the rest of the sheet."""
    L = img.mean(2)
    bg = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 31).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    reg = (yy >= 58) & (yy < 264) & (xx >= 60) & (xx < 1000) & (90 * xx + 116 * yy > 25000)     # not the leaf in the corner
    ink = ((bg - L) > 10) & reg
    n, lab, stats, cent = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    orn = np.isin(lab, [i for i in range(1, n) if stats[i][cv2.CC_STAT_TOP] >= 221])     # the rule and the little flower (every letter starts higher)
    title = ink & ~orn
    kill = cv2.dilate((ink if title_too else orn).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    keep = cv2.dilate(title.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (not title_too)     # the Barat title keeps every pixel
    kill &= ~keep
    inp = cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), kill.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
    hf = L - cv2.GaussianBlur(L, (0, 0), 2)
    clean = hf[reg & ~cv2.dilate(ink.astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)]              # plain paper, well away from any lettering
    sigma = 1.4826 * np.median(np.abs(clean - np.median(clean)))
    fill = cv2.GaussianBlur(inp, (0, 0), 5) + (grain((H, W), 5) * sigma)[..., None]
    w = np.maximum(cv2.GaussianBlur(kill.astype(np.float32), (0, 0), 2.2), kill.astype(np.float32))
    w[keep] = 0
    return img * (1 - w[..., None]) + fill * w[..., None], int(orn.sum()), int(title.sum())

def feather(h, w, px, sides="tblr"):
    m = np.ones((h, w), np.float32); r = np.linspace(0, 1, px, dtype=np.float32); r = r * r * (3 - 2 * r)
    if "t" in sides: m[:px] *= r[:, None]
    if "b" in sides: m[-px:] *= r[::-1][:, None]
    if "l" in sides: m[:, :px] *= r[None, :]
    if "r" in sides: m[:, -px:] *= r[::-1][None, :]
    return m[..., None]

def move_envelope(base, plate):
    """The envelope, with its shadow, set DOWN px lower on the cleaned sheet."""
    x0, y0, x1, y1 = BLOCK
    out = plate.copy()
    # paper where the top of the envelope used to be: the clean strip from just above it
    sh = DOWN + 6; top = y0 + 10                                            # rows 296-330, from rows 262-296 (below the old ornament)
    src = plate[top - sh:top, x0:x1]
    m = feather(sh, x1 - x0, 6, "tlr")
    out[top:top + sh, x0:x1] = out[top:top + sh, x0:x1] * (1 - m) + src * m
    blk = base[y0:y1, x0:x1]; m = feather(y1 - y0, x1 - x0, 14)
    out[y0 + DOWN:y1 + DOWN, x0:x1] = out[y0 + DOWN:y1 + DOWN, x0:x1] * (1 - m) + blk * m
    return out

# ---------- silver ----------
def lum(a): return (a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114) / 255.0

def ramp(v, stops):
    pos = np.array([s[0] for s in stops], np.float32)
    return np.stack([np.interp(v, pos, np.array([s[1][i] for s in stops], np.float32)) for i in range(3)], -1)

PAPER = [(0, (38, 32, 42)), (.2, (70, 62, 77)), (.4, (112, 104, 120)), (.6, (160, 153, 169)), (.75, (198, 192, 205)),
         (.87, (229, 226, 234)), (.94, (241, 239, 245)), (1, (250, 249, 252))]

def silver(img, card_pub):
    """Cream and gold to silver clay. The paper, leaves, lettering and shadows keep their light and shade and take the
    card's lilac-grey; gold (strongly coloured) parts come out as darker pewter. The envelope takes the tones of the
    card's real silver envelope artwork."""
    L = lum(img); mx = img.max(2); sat = (mx - img.min(2)) / np.maximum(mx, 1)
    v = np.clip(L - .5 * np.clip(sat - .30, 0, 1), 0, 1)
    out = ramp(v, PAPER)
    # the envelope: tones matched to the real silver envelope, coloured with its own light-to-colour table
    ref = np.asarray(Image.open(os.path.join(card_pub, "assets", "envelope", "ivory-envelope-body.webp")).convert("RGBA")).astype(np.float32)
    ok = ref[..., 3] > 250; rl = lum(ref[..., :3])[ok]; rc = ref[..., :3][ok]
    bins = np.clip((rl * 255).astype(int), 0, 255)
    cnt = np.bincount(bins, minlength=256).astype(np.float32)
    table = np.stack([np.bincount(bins, weights=rc[:, i], minlength=256) / np.maximum(cnt, 1) for i in range(3)], -1)
    have = cnt > 30; xs = np.arange(256)
    table = np.stack([np.interp(xs, xs[have], table[have, i]) for i in range(3)], -1)
    table = cv2.GaussianBlur(table[None].astype(np.float32), (0, 0), 3, borderType=cv2.BORDER_REPLICATE)[0]
    ex0, ey0, ex1, ey1 = ENV[0], ENV[1] + DOWN, ENV[2], ENV[3] + DOWN
    k = 4; big = np.zeros((H * k, W * k), np.uint8)
    cv2.rectangle(big, (round(ex0 * k), round(ey0 * k)), (round(ex1 * k) - 1, round(ey1 * k) - 1), 255, -1)
    mask = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    inside = mask > .99
    q = np.linspace(0, 1, 512); src_q = np.quantile(L[inside], q); ref_q = np.quantile(rl, q)
    Lm = np.interp(L, src_q, ref_q)
    Lm = Lm * .86 + L * .14 * (ref_q.mean() / max(src_q.mean(), 1e-3))             # keep a little of the picture's own light
    env = np.stack([np.interp(Lm * 255, xs, table[:, i]) for i in range(3)], -1)
    return out * (1 - mask[..., None]) + env * mask[..., None]

def put_seal(img, card_pub):
    s, ox, oy = SEAL; oy += DOWN
    seal = np.asarray(Image.open(os.path.join(card_pub, "assets", "envelope", "seal.webp")).convert("RGBA")).astype(np.float32)
    M = np.float32([[s, 0, ox], [0, s, oy]])
    pre = seal.copy(); pre[..., :3] *= pre[..., 3:4] / 255
    w = cv2.warpAffine(pre, M, (W, H), flags=cv2.INTER_AREA)
    a = w[..., 3:4] / 255
    # the gold seal underneath is a touch wider: a soft pewter rim under the edge hides it
    under = cv2.GaussianBlur(cv2.dilate(a[..., 0], np.ones((7, 7), np.uint8)), (0, 0), 1.2)[..., None]
    img = img * (1 - under * .9) + np.array([92, 84, 99], np.float32) * under * .9
    return img * (1 - a) + w[..., :3]

# ---------- lettering ----------
FONTS = "https://fonts.googleapis.com/css2?family=Great+Vibes&family=Cormorant+Garamond:ital,wght@1,600&display=block"

async def ink(pg, html, css, check):
    await pg.set_content(f'<html><head><link rel="stylesheet" href="{FONTS}"><style>html,body{{margin:0;background:transparent}}'
                         f'div{{display:inline-block;white-space:nowrap;padding:90px 120px;line-height:1.3;color:#000;{css}}}</style></head><body><div>{html}</div></body></html>', wait_until="load")
    await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500)
    if not await pg.evaluate(f"document.fonts.check('{check}')"): sys.exit(f"font did not load ({check}) - nothing written")
    a = np.asarray(Image.open(io.BytesIO(await pg.screenshot(omit_background=True, full_page=True))).convert("RGBA"))[..., 3]
    ys, xs = np.nonzero(a > 8)
    return Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

def stamp(img, alpha, box, colours):
    """Lay lettering (an alpha picture) into box = (x, y, w, h), coloured top to bottom."""
    x, y, w, h = [int(round(v)) for v in box]
    a = np.asarray(alpha.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    col = np.array(colours[0], np.float32) * (1 - t) + np.array(colours[1], np.float32) * t
    img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - a) + col * a
    return (x, y, x + w, y + h)

async def main(card):
    if card not in THEMES: sys.exit("card must be one of: " + ", ".join(THEMES))
    T = THEMES[card]; pub = os.path.join(ROOT, card, "public")
    event, n1, join, n2 = wording(pub)
    base = np.asarray(Image.open(os.path.join(HERE, "cover-base.jpg")).convert("RGB")).astype(np.float32)
    if base.shape[:2] != (H, W): sys.exit("cover-base.jpg is not 1086 x 1448")
    plate, orn_px, title_px = erase_ink(base, title_too=T["silver"])
    if orn_px < 800 or title_px < 20000: sys.exit(f"could not find the title and ornament in the base picture ({title_px}, {orn_px})")
    img = move_envelope(base, plate)
    if T["silver"]:
        img = put_seal(silver(img, pub), pub)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={"width": 2400, "height": 700}, device_scale_factor=2)).new_page()
        if T["silver"]:
            t = await ink(pg, f'{event}<span style="display:inline-block;width:.3em"></span>Invitation',
                          "font:400 180px 'Great Vibes';-webkit-text-stroke:1.6px #000", "180px \"Great Vibes\"")
            x0, y0, x1, y1 = TITLE_BOX
            th = y1 - y0 + 14; tw = th * t.width / t.height
            if tw > x1 - x0: tw = x1 - x0; th = tw * t.height / t.width
            tb = stamp(img, t, ((x0 + x1) / 2 - tw / 2, y1 - th, tw, th), T["title"])
        size = 47
        n = await ink(pg, f'{n1}<span style="padding:0 .34em;font-weight:500">{join.replace("&", "&amp;")}</span>{n2}',
                      "font:italic 600 188px 'Cormorant Garamond';letter-spacing:.015em", "italic 600 188px \"Cormorant Garamond\"")
        await br.close()
    nh = n.height * size / 188 / 2; nw = n.width * size / 188 / 2
    if nw > 900: nh *= 900 / nw; nw = 900                                   # long names: the line shrinks to stay clear of the corner leaf
    nb = stamp(img, n, (W / 2 - nw / 2, NAMES_Y - nh / 2, nw, nh), T["names"])
    res = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    out = os.path.join(pub, "assets", "envelope", "og-preview.jpg")
    for q in range(92, 60, -2):
        res.save(out, quality=q, optimize=True, progressive=True)
        if os.path.getsize(out) <= 295 * 1024: break
    print(f"made      {card}/public/assets/envelope/og-preview.jpg {res.size} {os.path.getsize(out) // 1024} KB (quality {q}) | "
          f"{event} Invitation | {n1} {join} {n2} | names at {nb}" + (f" | title at {tb}" if T['silver'] else ""))

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else ""))
