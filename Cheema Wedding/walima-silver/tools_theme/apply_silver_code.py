"""Walima, silver version: the few colours that live in the page markup and scripts rather than in theme.css.

    python tools_theme/apply_silver_code.py        (run once on a fresh copy of the walima source; safe to re-run)

Every replacement is listed below and checked: the script stops if a line it expects is not there, so it can
never half-apply.  What it touches:
  index.html              browser bar colour, share-image description, the map's route / pin layer
  scripts/invite.js       the seal's light while the flap lifts (the first build's values: no gold tint)
  scripts/sections/savedate.js   rods, tassel and ornament in silver; petals in ivory, blush, mauve and silver leaf
  scripts/sections/day.js        the embossing light and shade on the drapes
  manifest.webmanifest, sw.js    install / offline colours
  preview.py              its own port (8023), so it never collides with the Barat (8021) or the Walima (8022)
"""
import os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def silver(hexcol):
    """A gold tone -> the pewter of the same brightness. The faint rose-lilac cast of the original seal is
    strongest in the shadows and fades to plain silver-white in the highlights. Colours that are not warm
    (so: already silver) are returned untouched, which makes a second run change nothing."""
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    if r - b <= 12:
        return hexcol
    L = .299 * r + .587 * g + .114 * b
    s = 1 - .8 * L / 255
    t = (1.0, 1 - .065 * s, 1 + .02 * s); k = L / (.299 * t[0] + .587 * t[1] + .114 * t[2])
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(k * c))) for c in t)

def edit(rel, pairs, regex_lines=None, subs=()):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8", newline="").read(); o = s      # line endings are kept exactly as they are
    if "\r\n" in s:
        pairs = [(a.replace("\n", "\r\n"), b.replace("\n", "\r\n")) for a, b in pairs]
    for old, new in pairs:
        if old not in s:
            if new in s: continue                     # already applied
            sys.exit(f"{rel}: expected text not found:\n  {old[:110]}")
        s = s.replace(old, new)
    for pattern, new in subs:                         # whole-line replacements, whatever the line holds now
        s, n = re.subn(pattern, lambda m: new, s)
        if n != 1: sys.exit(f"{rel}: expected exactly one line matching {pattern!r}, found {n}")
    if regex_lines:                                   # every gold hex on the lines containing these markers -> pewter
        out = []
        for line in s.split("\n"):
            if any(m in line for m in regex_lines):
                line = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: m.group(0) if m.group(0).lower() in KEEP else silver(m.group(0)), line)
            out.append(line)
        s = "\n".join(out)
    if s != o:
        open(p, "w", encoding="utf-8", newline="").write(s)
    print(("updated  " if s != o else "unchanged"), rel)

KEEP = set()

# ---------- index.html ----------
edit("public/index.html", [
    ('<meta name="theme-color" content="#f7f0e3">', '<meta name="theme-color" content="#8f7f8c">'),
    ('content="An emerald green envelope with a gold wax seal."', 'content="A silver ginkgo-leaf envelope with a pewter wax seal."'),
    # the map's foreground layer (route, start dot, pin): pewter on the pale map
    ('<linearGradient id="locPinFillGold" x1="0" y1="0" x2="1" y2="1">\n                <stop offset="0" stop-color="#f1dca4"/><stop offset=".55" stop-color="#c9a45f"/><stop offset="1" stop-color="#8a6630"/>',
     '<linearGradient id="locPinFillGold" x1="0" y1="0" x2="1" y2="1">\n                <stop offset="0" stop-color="#a79fb1"/><stop offset=".55" stop-color="#6c6573"/><stop offset="1" stop-color="#463f50"/>'),
    ('fill="none" stroke="#0b271d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>',
     'fill="none" stroke="#fbfafc" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'),
    ('fill="none" stroke="#d4b170" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 9"/>',
     'fill="none" stroke="#564e60" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 9"/>'),
    ('<circle r="11" fill="#d4b170" opacity=".14"/>', '<circle r="11" fill="#564e60" opacity=".14"/>'),
    ('<circle r="6" fill="#0b271d" stroke="#d4b170" stroke-width="2.4"/>', '<circle r="6" fill="#fbfafc" stroke="#564e60" stroke-width="2.4"/>'),
    ('<ellipse class="loc-ripple" rx="10" ry="3.6" fill="none" stroke="#d4b170" stroke-width="1.6"/>', '<ellipse class="loc-ripple" rx="10" ry="3.6" fill="none" stroke="#564e60" stroke-width="1.6"/>'),
    ('<ellipse class="loc-ripple loc-ripple-2" rx="10" ry="3.6" fill="none" stroke="#d4b170" stroke-width="1.6"/>', '<ellipse class="loc-ripple loc-ripple-2" rx="10" ry="3.6" fill="none" stroke="#564e60" stroke-width="1.6"/>'),
    ('<ellipse class="loc-pin-shadow" rx="8" ry="3" fill="#000" opacity=".3"/>', '<ellipse class="loc-pin-shadow" rx="8" ry="3" fill="#2b2530" opacity=".3"/>'),
    ('fill="url(#locPinFillGold)" stroke="#5a4220" stroke-width="1.2"/>', 'fill="url(#locPinFillGold)" stroke="#352c37" stroke-width="1.2"/>'),
    ('fill="none" stroke="#fff1c6" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>', 'fill="none" stroke="#e9e4ee" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>'),
    ('<circle cy="-33" r="6.5" fill="#0f3a2c" stroke="#5a4220" stroke-width="1"/>', '<circle cy="-33" r="6.5" fill="#f6f4f8" stroke="#352c37" stroke-width="1"/>'),
])

# ---------- invite.js: the seal while the flap lifts ----------
edit("public/scripts/invite.js", [
    ("seal.style.filter = `saturate(1.55) contrast(1.07) brightness(${(lerpTab(SEAL_LIGHT, deg) * 1.04).toFixed(3)}) drop-shadow(0 1px 1.5px rgba(40,24,10,.52)) drop-shadow(3px ${(7 + deg / 14).toFixed(1)}px 9px rgba(48,30,12,.55)) drop-shadow(6px ${(14 + deg / 7).toFixed(1)}px ${(18 + deg / 9).toFixed(1)}px rgba(48,30,12,.38))`;",
     "seal.style.filter = `brightness(${lerpTab(SEAL_LIGHT, deg).toFixed(3)}) drop-shadow(0 1px 1.5px rgba(30,16,26,.5)) drop-shadow(3px ${(7 + deg / 14).toFixed(1)}px 8px rgba(34,18,30,.62)) drop-shadow(6px ${(14 + deg / 7).toFixed(1)}px ${(18 + deg / 9).toFixed(1)}px rgba(34,18,30,.44))`;"),
])

# ---------- savedate.js ----------
edit("public/scripts/sections/savedate.js", [
    # the bead on the tassel: a deep amethyst instead of ruby
    ('<stop offset="0" stop-color="#e2867a"/><stop offset=".35" stop-color="#a5312e"/><stop offset=".8" stop-color="#6b1719"/><stop offset="1" stop-color="#480d10"/>',
     '<stop offset="0" stop-color="#c7b3cf"/><stop offset=".35" stop-color="#7b5f88"/><stop offset=".8" stop-color="#4a3556"/><stop offset="1" stop-color="#2f2038"/>'),
], subs=[
    # the falling petals (this line differs between the Barat and Walima sources, so it is replaced whole)
    (r'const cols = \[\[[^\n\r]*',
     'const cols = [["#fbfafc", "#d6d0dd"], ["#f1dfe6", "#cfaebd"], ["#d9c9da", "#a88fae"], ["#cfcbe0", "#9a94b4"], ["#ecebf1", "#b4aebf"], ["#dcd8e3", "#958d9f"], ["#f4f2f7", "#aaa3b4"]];   // ivory, blush, mauve, lilac, pearl petal | silver leaf'),
], regex_lines=['class="sd-rodsvg"', 'id="${id}b"', '<stop offset=".4" stop-color=', 'id="${id}s"', '<stop offset=".68" stop-color=',
                '<path d="M53 16v20M807 16v20M60 20v12M800 20v12"/>', '<ellipse cx="14" cy="19"', '<rect x="60" y="21.5"',
                'id="sdTc"', 'id="sdTf"', 'id="sdTfL"', '<path d="M30 0 C34 14 26 24 30 36', '<path d="M24.5 88 L22 98',
                '<path d="M20 103 L13 155', '<path d="M19.5 102h21"', 'class="sd-orn"', '<path d="M60 3 L66 12 L60 21 L54 12 Z"',
                '<circle cx="4" cy="12" r="1.6"'])

# ---------- day.js: embossing on the drapes ----------
edit("public/scripts/sections/day.js", [
    ('<feFlood flood-color="#fffdf7" flood-opacity=".95"/>', '<feFlood flood-color="#fefdff" flood-opacity=".95"/>'),
    ('<feFlood flood-color="#8a6e48" flood-opacity=".42"/>', '<feFlood flood-color="#6f667a" flood-opacity=".42"/>'),
    ('<feFlood flood-color="#5a4426" flood-opacity=".22"/>', '<feFlood flood-color="#3f3548" flood-opacity=".22"/>'),
])

# ---------- install / offline colours ----------
edit("public/manifest.webmanifest", [
    ('"background_color": "#f7f0e3"', '"background_color": "#8f7f8c"'),
    ('"theme_color": "#f7f0e3"', '"theme_color": "#8f7f8c"'),
])
edit("public/sw.js", [
    ('<meta name="theme-color" content="#f7f0e3">', '<meta name="theme-color" content="#8f7f8c">'),
    ("background:#f7f0e3;color:#513c27;", "background:#ebe8f0;color:#352c37;"),
])

# ---------- preview on its own port ----------
edit("preview.py", [
    ('ThreadingHTTPServer(("127.0.0.1", 8022), Preview)', 'ThreadingHTTPServer(("127.0.0.1", 8023), Preview)'),
    ('print("Wedding card: http://127.0.0.1:8022/", flush=True)', 'print("Walima (silver): http://127.0.0.1:8023/", flush=True)'),
])
