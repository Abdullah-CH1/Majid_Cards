"""Walima theme: recolour the ivory & gold artwork to blush rose & rose-gold.

Re-runnable: the untouched originals are kept in tools_theme/originals/ (copied there on the
first run); every run reads those and writes the recoloured files back to public/ under the
same names.  Usage:  python tools_theme/recolor.py
Method: each pixel's luminance is mapped through two ramps - a blush-paper ramp for the
neutral (ivory/grey) parts and a rose-gold ramp for the saturated (gold) parts - blended by
the pixel's original saturation, so all shading and texture survive.  Alpha is kept.
"""
import os, shutil, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "..", "public")
ORIG = os.path.join(HERE, "originals")

FILES = [
    "assets/envelope/ivory-envelope-body.webp",
    "assets/envelope/ivory-envelope-flap.webp",
    "assets/envelope/ivory-envelope-flap-dim.webp",
    "assets/envelope/ivory-envelope-flap-back.webp",
    "assets/envelope/ivory-envelope-flap-shadow.webp",
    "assets/card/ivory-card.webp",
    "assets/card/ivory-organza.webp",
    "assets/card/ivory-fold.webp",
    ("assets/card/ivory-pearl.webp", .3),   # satin marble: mostly blush paper, only a hint of metal
    "assets/card/satin.jpg",
]

def hexes(stops):
    return [(p, np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255) for p, h in stops]

# blush paper / rose quartz: rosewood shadows -> dusty rose -> pale blush paper
PAPER = hexes([(0, "#24141a"), (.22, "#5a3540"), (.45, "#9c6f72"), (.65, "#c89e9c"),
               (.80, "#e3c4bf"), (.90, "#f1dcd7"), (1, "#fdf4f1")])
# rose-gold metal: deep copper -> warm pink-gold -> pale champagne-rose highlight
METAL = hexes([(0, "#2e1612"), (.25, "#6e3d31"), (.48, "#a86b58"), (.66, "#cc917c"),
               (.82, "#e8b9a4"), (.93, "#f7dccd"), (1, "#fff4ec")])

def ramp(L, stops):
    xs = np.array([s[0] for s in stops], np.float32)
    out = np.empty(L.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(L, xs, np.array([s[1][c] for s in stops], np.float32))
    return out

def recolor(img, metal_boost=1.0):
    a = np.asarray(img.convert("RGBA"), np.float32) / 255
    rgb, al = a[..., :3], a[..., 3:]
    L = rgb @ np.array([.299, .587, .114], np.float32)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    w = np.clip((sat - .14) / .22 * metal_boost, 0, 1)[..., None]
    out = ramp(L, PAPER) * (1 - w) + ramp(L, METAL) * w
    return Image.fromarray((np.concatenate([out, al], -1) * 255 + .5).clip(0, 255).astype(np.uint8), "RGBA")

def main():
    for item in FILES:
        rel, boost = item if isinstance(item, tuple) else (item, 1.0)
        src = os.path.join(ORIG, rel)
        dst = os.path.join(PUB, rel)
        if not os.path.exists(src):
            os.makedirs(os.path.dirname(src), exist_ok=True)
            shutil.copy2(dst, src)
        im = Image.open(src)
        has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
        out = recolor(im, boost)
        if rel.endswith(".jpg"):
            out.convert("RGB").save(dst, quality=90)
        else:
            (out if has_alpha else out.convert("RGB")).save(dst, quality=92, method=6)
        print("recoloured", rel, im.size)

if __name__ == "__main__":
    main()
