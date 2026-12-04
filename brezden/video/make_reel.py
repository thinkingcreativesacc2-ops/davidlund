"""Render the 15-second vertical (9:16, TikTok / Reels) Brezden Pest Control ad.

usage: python make_reel.py <images_dir> <voiceover.wav> <out.mp4>
Text is kept out of TikTok's UI zones (top ~150px, bottom ~400px, right ~140px).
"""
import subprocess, sys, math, os
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

IMG, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS, DUR = 1080, 1920, 30, 15.0
NAVY, RED, WHITE = (47, 46, 125), (210, 35, 42), (255, 255, 255)
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
XB, BD, SB = "Inter-ExtraBold.otf", "Inter-Bold.otf", "Inter-SemiBold.otf"
CX = W / 2 - 30  # nudge content left of TikTok's right-side buttons

def load(name): return Image.open(f"{IMG}/{name}").convert("RGBA")
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def A(c, a): return c[:3] + (int(255 * a),)
def cover(im, scale=1.0, fx=0.5, fy=0.5):
    r = max(W / im.width, H / im.height) * scale
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))

def prep(name, maxside=3000):
    im = load(name); im.thumbnail((maxside, maxside), Image.LANCZOS); return im.convert("RGB")
spider = prep("Spider-SLO-Pest-Control-scaled-1.jpg")
tech = prep("IMG-1-10.jpg", 3520)
house = prep("Brezden-Pest-Control-BG.jpg")
badge = load("BEST-PEST-CONTROL-SERVICE.png").crop((265, 290, 812, 868))
logo = load("BrezdenPest-short-title-logo-white.png"); logo.thumbnail((880, 500), Image.LANCZOS)

def navy_bg():
    bg = Image.new("RGBA", (W, H), NAVY + (255,))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, 100, W + 300, 1300), fill=80)
    return Image.composite(Image.new("RGBA", (W, H), (85, 85, 175, 255)), bg, g.filter(ImageFilter.GaussianBlur(200)))
NAVY_BG = navy_bg()

def text_c(d, xy, s, f, fill=WHITE, anchor="mm", shadow=True):
    if shadow: d.text((xy[0] + 4, xy[1] + 5), s, font=f, fill=(0, 0, 0, int(170 * fill[3] / 255) if len(fill) == 4 else 170), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def pill(d, cx, cy, s, f, bg, fg=WHITE, pad=(36, 18)):
    b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    d.rounded_rectangle((cx - w / 2 - pad[0], cy - h / 2 - pad[1], cx + w / 2 + pad[0], cy + h / 2 + pad[1] + 6), radius=(h + 2 * pad[1]) // 2, fill=bg)
    d.text((cx, cy + 3), s, font=f, fill=fg, anchor="mm")

def layer(): ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return ov, ImageDraw.Draw(ov)

def s_spider(t, T):
    fr = cover(spider, 1.0 + 0.15 * t / T, 0.5, 0.5).convert("RGBA")
    ov, d = layer(); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 60))
    a = ease((t - 0.1) / 0.3); b = ease((t - 0.35) / 0.3)
    text_c(d, (CX, 620 + 40 * (1 - a)), "PESTS", font(XB, 190), fill=A(WHITE, a))
    text_c(d, (CX, 800 + 40 * (1 - b)), "TAKING OVER?", font(XB, 118), fill=A(WHITE, b))
    return Image.alpha_composite(fr, ov)

def s_tech(t, T):
    fr = cover(tech, 1.1 - 0.08 * t / T, 0.74, 0.45).convert("RGBA")
    ov, d = layer()
    d.rectangle((0, 1080, W, 1440), fill=NAVY + (230,))
    a1 = ease((t - 0.05) / 0.3); a2 = ease((t - 1.0) / 0.3); s = 0.6 + 0.4 * ease((t - 1.0) / 0.25)
    text_c(d, (CX, 1170), "Don't get the run around…", font(BD, 62), fill=A(WHITE, a1))
    if a2 > 0: pill(d, CX, 1325, 'Have the "BREZ" around!', font(XB, int(68 * s)), A(RED, a2), A(WHITE, a2))
    return Image.alpha_composite(fr, ov)

def s_best(t, T):
    fr = NAVY_BG.copy()
    s = 0.7 + 0.3 * ease(t / 0.4) + 0.03 * t / T
    b = badge.resize((int(badge.width * 1.3 * s), int(badge.height * 1.3 * s)), Image.LANCZOS)
    fr.alpha_composite(b, (int(CX - b.width / 2), int(640 - b.height / 2)))
    d = ImageDraw.Draw(fr)
    a = ease((t - 0.25) / 0.35); a2 = ease((t - 0.6) / 0.35)
    text_c(d, (CX, 1130 + 40 * (1 - a)), "VOTED BEST IN SLO", font(XB, 88), fill=A(WHITE, a))
    if a2 > 0: pill(d, CX, 1270, "9 YEARS IN A ROW", font(XB, 76), A(RED, a2), A(WHITE, a2))
    return fr

def s_family(t, T):
    fr = ImageEnhance.Brightness(cover(house, 1.0 + 0.1 * t / T, 0.42, 0.5)).enhance(0.6).convert("RGBA")
    ov, d = layer(); d.rectangle((0, 0, W, H), fill=NAVY + (90,))
    a = ease((t - 0.05) / 0.35)
    text_c(d, (CX, 520 + 40 * (1 - a)), "FAMILY OWNED", font(XB, 112), fill=A(WHITE, a))
    text_c(d, (CX, 650 + 40 * (1 - a)), "SINCE 1980", font(XB, 112), fill=A(WHITE, a))
    items = ["100% Satisfaction Guarantee", "QualityPro Certified", "Homes & Businesses", "24/7 Emergency Service"]
    for i, s in enumerate(items):
        k = ease((t - 1.2 - 0.3 * i) / 0.3)
        if k <= 0: continue
        y = 880 + i * 120; x0 = 110 + 50 * (1 - k)
        tw = d.textlength(s, font=font(BD, 48))
        d.rounded_rectangle((x0, y - 46, x0 + 100 + tw + 40, y + 46), radius=46, fill=(255, 255, 255, int(235 * k)))
        d.ellipse((x0 + 18, y - 30, x0 + 78, y + 30), fill=A(RED, k))
        d.line([(x0 + 33, y + 2), (x0 + 45, y + 15), (x0 + 64, y - 12)], fill=A(WHITE, k), width=8, joint="curve")
        d.text((x0 + 100, y + 2), s, font=font(BD, 48), fill=A(NAVY, k), anchor="lm")
    return Image.alpha_composite(fr, ov)

def s_end(t, T):
    fr = NAVY_BG.copy(); d = ImageDraw.Draw(fr)
    a = ease(t / 0.45)
    lg = logo.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(lg, (int(CX - lg.width / 2), int(330 + 30 * (1 - a))))
    a2 = ease((t - 0.4) / 0.35)
    pill(d, CX, 880, "FREE ESTIMATES", font(XB, 64), A(RED, a2), A(WHITE, a2), pad=(40, 16))
    a3 = ease((t - 0.7) / 0.35); sc = 1 + 0.03 * math.sin(max(t - 1.3, 0) * 5) * (t > 1.3)
    text_c(d, (CX, 1040), "CALL NOW", font(BD, 56), fill=(200, 205, 255, int(255 * a3)), shadow=False)
    text_c(d, (CX, 1160), "805-544-9446", font(XB, int(124 * sc)), fill=A(WHITE, a3))
    a4 = ease((t - 1.0) / 0.35)
    text_c(d, (CX, 1310), "brezdenpest.com", font(SB, 54), fill=(225, 228, 255, int(255 * a4)), shadow=False)
    text_c(d, (CX, 1385), "San Luis Obispo & Paso Robles", font(SB, 44), fill=(190, 195, 240, int(255 * a4)), shadow=False)
    return fr

SCENES = [(0.0, 1.55, s_spider), (1.55, 4.0, s_tech), (4.0, 7.0, s_best), (7.0, 10.35, s_family), (10.35, DUR, s_end)]
XF = 0.2

def frame(t):
    for i, (s, e, fn) in enumerate(SCENES):
        if s <= t < e or (i == len(SCENES) - 1 and t >= s):
            im = fn(t - s, e - s)
            if i > 0 and t - s < XF:
                ps, pe, pf = SCENES[i - 1]
                im = Image.blend(pf(t - ps, pe - ps).convert("RGB"), im.convert("RGB"), (t - s) / XF)
            return im.convert("RGB")

# ---- music bed (120 bpm kick/hat/bass), ducked under the voice ----
SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; music = np.zeros(n); beat = 0.5
for k in range(int(DUR / beat) + 1):
    i = int(k * beat * SR); m = min(n - i, int(0.25 * SR))
    if m > 0:
        x = np.arange(m) / SR
        music[i:i + m] += 0.9 * np.sin(2 * np.pi * (50 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 12)
    j = int((k * beat + beat / 2) * SR); mh = min(n - j, int(0.05 * SR))
    if mh > 0: music[j:j + mh] += 0.12 * np.random.default_rng(k).standard_normal(mh) * np.exp(-np.arange(mh) / SR * 80)
notes = [55.0, 55.0, 65.41, 73.42]
for k in range(int(DUR / (beat / 2)) + 1):
    i = int(k * beat / 2 * SR); m = min(n - i, int(0.22 * SR))
    if m > 0:
        x = np.arange(m) / SR; f0 = notes[(k // 8) % 4] * 2
        music[i:i + m] += 0.35 * np.tanh(2 * np.sin(2 * np.pi * f0 * x)) * np.exp(-x * 9)
music /= np.abs(music).max()
music *= np.clip(np.minimum(tt / 0.3, (DUR - tt) / 0.8), 0, 1)
vo, vsr = sf.read(VO)
if vo.ndim > 1: vo = vo.mean(1)
vo = np.interp(np.arange(int(len(vo) * SR / vsr)) / SR, np.arange(len(vo)) / vsr, vo)
voice = np.zeros(n); voice[:min(n, len(vo))] = vo[:n]
env = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = 0.22 * music * (1 - 0.6 * np.clip(env / 0.03, 0, 1)) + 0.9 * voice / max(np.abs(voice).max(), 1e-6)
mix /= max(1.0, np.abs(mix).max() / 0.98)
sf.write(OUT + ".audio.wav", mix.astype(np.float32), SR)

ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", OUT + ".audio.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for fi in range(int(DUR * FPS)):
    ff.stdin.write(frame(fi / FPS).tobytes())
ff.stdin.close(); ff.wait(); os.remove(OUT + ".audio.wav")
print("done", OUT)
