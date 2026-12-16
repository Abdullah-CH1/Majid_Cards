"""Walima, silver version: put the ORIGINAL silver-clay artwork back (the colour of the reference video).

Nothing is recoloured here. The first build of this invitation was made in this colour and its artwork is
still in  F:/Wedding Card/Wedding Website/assets ; the ivory & gold Barat artwork was derived from it, so
every file has the same size and the same cut-outs and drops straight in under the name the page expects.

    python tools_theme/build_silver.py            (re-runnable; reads the originals, writes public/assets)

The only thing made new is the wax seal: the original pewter seal carries the sample initials, so the
"U & A" lettering of the Walima seal is taken from the gold seal and re-toned into the same pewter.
"""
import os, shutil
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.normpath(os.path.join(HERE, "..", "public", "assets"))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Wedding Website", "assets"))
GOLD_SEAL = os.path.join(HERE, "seal-gold-ua.webp")       # the gold "U & A" seal, kept here as the lettering source

# original file (silver)                      -> name the page loads
COPY = [
    ("gemini/envelope-body.webp",        "envelope/ivory-envelope-body.webp"),
    ("gemini/envelope-flap.webp",        "envelope/ivory-envelope-flap.webp"),
    ("gemini/envelope-flap-dim.webp",    "envelope/ivory-envelope-flap-dim.webp"),
    ("gemini/envelope-flap-back.webp",   "envelope/ivory-envelope-flap-back.webp"),
    ("gemini/envelope-flap-shadow.webp", "envelope/ivory-envelope-flap-shadow.webp"),
    ("organza.webp",                     "card/ivory-organza.webp"),
    ("fold.webp",                        "card/ivory-fold.webp"),
    ("satin.jpg",                        "card/satin.jpg"),
]
# originals that are JPEG where the page expects WebP: re-encoded once, nothing else changed
CONVERT = [
    ("card.jpg",  "card/ivory-card.webp", 92),
    ("pearl.jpg", "card/ivory-pearl.webp", 90),
]

def artwork():
    for src, dst in COPY:
        shutil.copyfile(os.path.join(SRC, src), os.path.join(PUB, dst))
        print("copied   ", src, "->", dst)
    for src, dst, q in CONVERT:
        Image.open(os.path.join(SRC, src)).convert("RGB").save(os.path.join(PUB, dst), quality=q, method=6)
        print("converted", src, "->", dst)

def seal():
    """Pewter seal with U & A: the original pewter wax everywhere, and inside the oval field the gold seal's
    lettering, its light and shade matched to the pewter's and coloured with the pewter's own tones."""
    pew = np.asarray(Image.open(os.path.join(SRC, "seal.webp")).convert("RGBA")).astype(np.float32)
    gold = np.asarray(Image.open(GOLD_SEAL).convert("RGBA")).astype(np.float32)
    assert pew.shape == gold.shape == (660, 600, 4), (pew.shape, gold.shape)
    lum = lambda a: a[..., :3] @ np.array([.299, .587, .114], np.float32)
    Lp, Lg = lum(pew), lum(gold)
    yy, xx = np.mgrid[0:660, 0:600].astype(np.float32)
    r = np.sqrt(((xx - 299) / 147.) ** 2 + ((yy - 337) / 229.) ** 2)     # 1 = the edge of the flat oval field
    field = r < 1.035
    # 1) match the gold field's light and shade to the pewter field's (same wax, same light, different metal)
    gs, ps = np.sort(Lg[field]), np.sort(Lp[field])
    q = np.linspace(0, 1, 512)
    Lm = np.interp(Lg, np.quantile(gs, q), np.quantile(ps, q))
    # the gold seal still carries a faint ghost of an older letter's tail beside the ring (lower right);
    # the stronger pewter contrast would bring it out, so that short stroke is smoothed away
    import cv2
    ghost = np.zeros(Lm.shape, np.uint8); cv2.line(ghost, (465, 421), (475, 413), 255, 7)
    Lm = np.where(ghost > 0, cv2.inpaint(np.clip(Lm, 0, 255).astype(np.uint8), ghost, 5, cv2.INPAINT_TELEA).astype(np.float32), Lm)
    # 2) colour: the pewter's own colour at each brightness
    bins = np.clip(Lp[field].astype(int), 0, 255)
    lut = np.zeros((256, 3), np.float32); n = np.bincount(bins, minlength=256).astype(np.float32)
    for c in range(3):
        lut[:, c] = np.bincount(bins, weights=pew[..., c][field], minlength=256)
    have = n > 20
    xs = np.arange(256)
    for c in range(3):
        v = lut[have, c] / n[have]
        lut[:, c] = np.interp(xs, xs[have], v)
        lut[:, c] = np.convolve(np.pad(lut[:, c], 4, mode="edge"), np.ones(9) / 9, mode="valid")
    lo = np.floor(np.clip(Lm, 0, 254)).astype(int); f = (np.clip(Lm, 0, 254) - lo)[..., None]
    new = lut[lo] * (1 - f) + lut[lo + 1] * f
    # 3) only the oval field changes. The soft edge sits just past the first engraved ring, because the tail of
    #    the sample "L" runs out onto that ring and would otherwise survive as a stray stroke
    w = np.clip((1.035 - r) / .02, 0, 1)[..., None]
    out = pew.copy(); out[..., :3] = pew[..., :3] * (1 - w) + new * w
    im = Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8), "RGBA")
    im.save(os.path.join(PUB, "envelope", "seal.webp"), quality=94, method=6)
    print("made      envelope/seal.webp  (pewter, U & A)")
    return im

if __name__ == "__main__":
    artwork()
    seal()
