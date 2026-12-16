"""The quiet piano behind the Barat card (it starts with the tap on the seal; scripts/invite.js plays it).
The Walima has no recording: it plays the soft chime melody built into scripts/invite.js. Its piano piece
(Clair de lune) is kept here, switched off, in case it is wanted again.

    python tools/build_music.py            (needs ffmpeg on the PATH and: pip install numpy; re-runnable)

Both recordings are free to use without credit (checked on their Wikimedia Commons pages):
    Barat   J. S. Bach, Prelude No. 1 in C major (Well-Tempered Clavier, Book 1), played by Kimiko Ishizaka - CC0
            commons.wikimedia.org/wiki/File:Kimiko_Ishizaka_-_Bach_-_Well-Tempered_Clavier,_Book_1_-_01_Prelude_No._1_in_C_major,_BWV_846.ogg
    Walima  Claude Debussy, Clair de lune (Suite bergamasque), played by Laurens Goedhart, 2011 - public domain
            commons.wikimedia.org/wiki/File:Clair_de_lune_(Claude_Debussy)_Suite_bergamasque.ogg

Each is trimmed to the music, set to one quiet background level (an iPhone plays a page's sound at the level of
the file, so the level is made here), given a soft start and end so it can repeat, and saved as a small MP3:
    barat/public/assets/music/prelude-in-c.mp3          walima-silver/public/assets/music/clair-de-lune.mp3
Clair de lune moves between very soft and full; its slow swell is evened out (never note by note) so the soft
pages can still be heard on a phone.
"""
import json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CACHE = os.path.join(tempfile.gettempdir(), "cheema-wedding-music"); os.makedirs(CACHE, exist_ok=True)
SR = 44100
LEVEL = -20.0            # LUFS: background level (ordinary music is about -14)
TRACKS = [
    dict(card="barat", out="prelude-in-c.mp3", even=0,
         title="File:Kimiko Ishizaka - Bach - Well-Tempered Clavier, Book 1 - 01 Prelude No. 1 in C major, BWV 846.ogg"),
    # not in use (the Walima plays the chime melody in scripts/invite.js); uncomment to make it again
    # dict(card="walima-silver", out="clair-de-lune.mp3", even=.55,
    #      title="File:Clair de lune (Claude Debussy) Suite bergamasque.ogg"),
]

def run(*a): return subprocess.run(a, capture_output=True)
def loudness(path):
    err = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode("utf-8", "replace")
    s = err[err.rfind("Summary:"):]
    f = lambda pat: float(re.search(pat, s).group(1))
    return f(r"I:\s*(-?[\d.]+) LUFS"), f(r"LRA:\s*([\d.]+) LU"), f(r"Peak:\s*(-?[\d.]+) dBFS")
def smooth(v, n):                                            # gaussian smoothing of a 1-D curve
    k = np.exp(-.5 * (np.arange(-3 * n, 3 * n + 1) / n) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, 3 * n, mode="edge"), k, mode="valid")

for T in TRACKS:
    src = os.path.join(CACHE, T["out"] + ".src.ogg")
    if not os.path.exists(src):
        ua = {"User-Agent": "wedding-invite-music/1.0 (personal project)"}       # the file's address, asked from Wikipedia
        q = urllib.parse.urlencode(dict(action="query", format="json", titles=T["title"], prop="imageinfo", iiprop="url"))
        with urllib.request.urlopen(urllib.request.Request("https://en.wikipedia.org/w/api.php?" + q, headers=ua), timeout=60) as r:
            url = next(iter(json.load(r)["query"]["pages"].values()))["imageinfo"][0]["url"]
        with urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=180) as r, open(src, "wb") as f: f.write(r.read())
    x = np.frombuffer(run("ffmpeg", "-v", "error", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-").stdout, np.float32).reshape(-1, 2).astype(np.float64)
    if len(x) < SR * 30: sys.exit(T["out"] + ": could not read the recording")
    # trim to the music: from just before the first note to a moment after the last one has died away
    env = np.abs(x).max(1); pk = env.max()
    win = SR // 20; blocks = env[:len(env) // win * win].reshape(-1, win).max(1)
    loud = np.nonzero(blocks > pk * 10 ** (-46 / 20))[0]
    a = max(0, loud[0] * win - int(.12 * SR)); b = min(len(x), (loud[-1] + 1) * win + int(1.0 * SR))
    x = x[a:b]
    # even out the slow swell (several seconds at a time, like a hand on the volume)
    if T["even"]:
        hop = SR // 2; n = len(x) // hop
        rms = np.sqrt((x[:n * hop] ** 2).mean(1).reshape(n, hop).mean(1)) + 1e-7
        db = smooth(20 * np.log10(rms), 8)                                  # ~4 s either side
        gain = np.clip((np.median(db) - db) * T["even"], -9, 9)
        gain = smooth(gain, 4)
        x *= (10 ** (np.interp(np.arange(len(x)), (np.arange(n) + .5) * hop, gain) / 20))[:, None]
        print(f"  {T['out']}: slow swell evened by {gain.min():+.1f} to {gain.max():+.1f} dB")
    # a soft start, the last second and a half fades to nothing, then a breath of silence before it repeats
    fi, fo = int(.35 * SR), int(1.5 * SR)
    x[:fi] *= (np.linspace(0, 1, fi) ** 2)[:, None]; x[-fo:] *= (np.linspace(1, 0, fo) ** 2)[:, None]
    x = np.vstack([x, np.zeros((int(1.2 * SR), 2))])
    wav = os.path.join(CACHE, T["out"] + ".wav")
    def write(sig):
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", wav], stdin=subprocess.PIPE)
        p.communicate(sig.astype(np.float32).tobytes())
    write(x / np.abs(x).max() * .5)
    I, _, _ = loudness(wav)
    x = x / np.abs(x).max() * .5 * 10 ** ((LEVEL - I) / 20)
    over = np.abs(x).max() / 10 ** (-2.5 / 20)                 # keep clear of full scale: ease only the few highest peaks
    if over > 1:
        k = 10 ** (-2.5 / 20); soft = k * .7
        m = np.abs(x); hi = m > soft
        x[hi] = np.sign(x[hi]) * (soft + (k - soft) * np.tanh((m[hi] - soft) / (k - soft)))
    write(x)
    dst_dir = os.path.join(ROOT, T["card"], "public", "assets", "music"); os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, T["out"])
    r = run("ffmpeg", "-v", "error", "-y", "-i", wav, "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "80k", "-ar", str(SR), "-write_xing", "1", "-id3v2_version", "0", dst)
    if r.returncode: sys.exit(r.stderr.decode())
    I, LRA, TP = loudness(dst)
    print(f"made      {T['card']}/public/assets/music/{T['out']}  {len(x) / SR:.0f} s, {os.path.getsize(dst) / 1e6:.2f} MB | "
          f"level {I:.1f} LUFS, range {LRA:.1f} LU, highest peak {TP:.1f} dBFS")
