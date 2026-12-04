"""Render the 10-second Brezden Pest Control ad.

usage: python make_video.py <images_dir> <voiceover.wav> <out.mp4>
Frames are drawn with Pillow and piped to ffmpeg; a simple music bed is synthesized with numpy.
"""
import subprocess, sys, math
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

IMG, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS, DUR = 1920, 1080, 30, 10.0
NAVY, RED, WHITE = (47, 46, 125), (210, 35, 42), (255, 255, 255)
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
XB, BD, SB = "Inter-ExtraBold.otf", "Inter-Bold.otf", "Inter-SemiBold.otf"

def load(name): return Image.open(f"{IMG}/{name}").convert("RGBA")
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def cover(im, scale=1.0, fx=0.5, fy=0.5):
    """Resize to cover the frame at `scale`, cropped around focus point."""
    r = max(W / im.width, H / im.height) * scale
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))

spider = load("Spider-SLO-Pest-Control-scaled-1.jpg")
tech = load("IMG-1-10.jpg")
house = load("Brezden-Pest-Control-BG.jpg")
badge = load("BEST-PEST-CONTROL-SERVICE.png").crop((265, 290, 812, 868))
logo = load("BrezdenPest-short-title-logo-white.png")
logo.thumbnail((900, 400), Image.LANCZOS)
# pre-scale big sources once for speed
for nm in ("spider", "tech", "house"):
    im = globals()[nm]; im.thumbnail((2600, 2600), Image.LANCZOS); globals()[nm] = im.convert("RGB")
house_bg = ImageEnhance.Brightness(cover(house, 1.0).filter(ImageFilter.GaussianBlur(6))).enhance(0.55)

def text_c(d, xy, s, f, fill=WHITE, anchor="mm", shadow=True):
    if shadow: d.text((xy[0] + 4, xy[1] + 5), s, font=f, fill=(0, 0, 0, 170), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def pill(d, cx, cy, s, f, bg, fg=WHITE, pad=(38, 18)):
    b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    d.rounded_rectangle((cx - w / 2 - pad[0], cy - h / 2 - pad[1], cx + w / 2 + pad[0], cy + h / 2 + pad[1] + 6), radius=(h + 2 * pad[1]) // 2, fill=bg)
    d.text((cx, cy + 3), s, font=f, fill=fg, anchor="mm")

def scene_spider(t):  # 0 – 1.4 s
    fr = cover(spider, 1.05 + 0.12 * t / 1.4, 0.5, 0.45).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, 70))
    a = ease((t - 0.15) / 0.35)
    text_c(d, (W / 2, H / 2 + 40 * (1 - a)), "PESTS TAKING OVER?", font(XB, 150), fill=(255, 255, 255, int(255 * a)))
    return Image.alpha_composite(fr, ov)

def scene_tech(t):  # 1.4 – 3.8 s
    fr = cover(tech, 1.12 - 0.08 * t / 2.4, 0.35, 0.4).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # lower band
    d.rectangle((0, H - 300, W, H), fill=NAVY + (225,))
    a1 = ease((t - 0.05) / 0.3); a2 = ease((t - 1.05) / 0.3)
    text_c(d, (W / 2, H - 205), "Don't get the run around…", font(BD, 72), fill=(255, 255, 255, int(255 * a1)))
    s = 0.6 + 0.4 * ease((t - 1.05) / 0.25)
    if a2 > 0:
        f = font(XB, int(104 * s))
        pill(d, W / 2, H - 95, 'Have the "BREZ" around!', f, RED + (int(255 * a2),), (255, 255, 255, int(255 * a2)))
    return Image.alpha_composite(fr, ov)

def scene_best(t):  # 3.8 – 5.95 s
    fr = house_bg.copy().convert("RGBA")
    s = 0.75 + 0.25 * ease(t / 0.4)
    b = badge.resize((int(badge.width * 1.25 * s), int(badge.height * 1.25 * s)), Image.LANCZOS)
    fr.alpha_composite(b, (int(500 - b.width / 2), int(H / 2 - b.height / 2)))
    d = ImageDraw.Draw(fr)
    a = ease((t - 0.2) / 0.35); x = 1300 + 60 * (1 - a); c = (255, 255, 255, int(255 * a))
    text_c(d, (x, 330), "VOTED BEST IN SLO", font(XB, 92), fill=c)
    pill(d, x, 470, "9 YEARS IN A ROW", font(XB, 78), RED + (int(255 * a),), c)
    a2 = ease((t - 0.8) / 0.35)
    c2 = (255, 255, 255, int(255 * a2))
    text_c(d, (x, 650), "QualityPro Certified", font(SB, 56), fill=c2)
    text_c(d, (x, 740), "100% Satisfaction Guarantee", font(SB, 56), fill=c2)
    text_c(d, (x, 830), "Family Owned Since 1980", font(SB, 56), fill=c2)
    return fr

def scene_end(t):  # 5.95 – 10 s
    fr = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(fr)
    # subtle radial glow
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((360, -200, 1560, 900), fill=70)
    fr = Image.composite(Image.new("RGBA", (W, H), (80, 80, 170, 255)), fr, g.filter(ImageFilter.GaussianBlur(160)))
    d = ImageDraw.Draw(fr)
    a = ease(t / 0.45)
    lg = logo.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(lg, ((W - lg.width) // 2, int(130 + 30 * (1 - a))))
    a2 = ease((t - 0.4) / 0.35)
    pill(d, W / 2, 680, "FREE ESTIMATES", font(XB, 58), RED + (int(255 * a2),), (255, 255, 255, int(255 * a2)), pad=(34, 14))
    a3 = ease((t - 0.7) / 0.35); sc = 1 + 0.03 * math.sin(max(t - 1.2, 0) * 5) * (t > 1.2)
    text_c(d, (W / 2, 830), "805-544-9446", font(XB, int(150 * sc)), fill=(255, 255, 255, int(255 * a3)))
    a4 = ease((t - 1.0) / 0.35)
    text_c(d, (W / 2, 965), "brezdenpest.com  •  San Luis Obispo & Paso Robles", font(SB, 44), fill=(220, 225, 255, int(255 * a4)), shadow=False)
    return fr

SCENES = [(0.0, 1.4, scene_spider), (1.4, 3.8, scene_tech), (3.8, 5.95, scene_best), (5.95, DUR, scene_end)]
XF = 0.2  # crossfade length

def frame(t):
    for i, (s, e, fn) in enumerate(SCENES):
        if s <= t < e or (i == len(SCENES) - 1 and t >= s):
            im = fn(t - s)
            if i > 0 and t - s < XF:  # crossfade from previous scene
                ps, pe, pf = SCENES[i - 1]
                im = Image.blend(pf(t - ps).convert("RGB"), im.convert("RGB"), (t - s) / XF)
            return im.convert("RGB")

# ---- music bed: 120 bpm kick + bass + hat, ducked under voice ----
SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; music = np.zeros(n)
beat = 0.5
for k in range(int(DUR / beat) + 1):
    i = int(k * beat * SR); m = min(n - i, int(0.25 * SR))
    if m <= 0: continue
    x = np.arange(m) / SR
    music[i:i + m] += 0.9 * np.sin(2 * np.pi * (50 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 12)  # kick
    j = int((k * beat + beat / 2) * SR); mh = min(n - j, int(0.05 * SR))
    if mh > 0: music[j:j + mh] += 0.12 * np.random.default_rng(k).standard_normal(mh) * np.exp(-np.arange(mh) / SR * 80)  # hat
notes = [55.0, 55.0, 65.41, 73.42]  # A1 A1 C2 D2, one per bar
for k in range(int(DUR / (beat / 2)) + 1):
    i = int(k * beat / 2 * SR); m = min(n - i, int(0.22 * SR))
    if m <= 0: continue
    x = np.arange(m) / SR; f0 = notes[(k // 8) % 4] * 2
    music[i:i + m] += 0.35 * np.tanh(2 * np.sin(2 * np.pi * f0 * x)) * np.exp(-x * 9)
music /= np.abs(music).max()
music *= np.clip(np.minimum(tt / 0.3, (DUR - tt) / 0.8), 0, 1)  # fade in/out
vo, vsr = sf.read(VO)
if vo.ndim > 1: vo = vo.mean(1)
vo = np.interp(np.arange(int(len(vo) * SR / vsr)) / SR, np.arange(len(vo)) / vsr, vo)
voice = np.zeros(n); voice[:min(n, len(vo))] = vo[:n]
env = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = 1 - 0.6 * np.clip(env / 0.03, 0, 1)
mix = 0.22 * music * duck + 1.0 * voice / max(np.abs(voice).max(), 1e-6) * 0.9
mix /= max(1.0, np.abs(mix).max() / 0.98)
sf.write(OUT + ".audio.wav", mix.astype(np.float32), SR)

ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", OUT + ".audio.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for fi in range(int(DUR * FPS)):
    ff.stdin.write(frame(fi / FPS).tobytes())
ff.stdin.close(); ff.wait()
import os; os.remove(OUT + ".audio.wav")
print("done", OUT)
