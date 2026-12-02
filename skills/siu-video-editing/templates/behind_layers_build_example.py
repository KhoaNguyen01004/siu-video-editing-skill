# EXAMPLE (SIU Alumni Nam reel, 4-scene text fix 2026-12-02): imports project modules (smooth, v3_assets, intro_v7,
# build3) from that project. Copy the method, not the paths. See references/layered-behind-text.md.
# build_4canh.py — "SIU Alumni: The Career Path – Lê Bá Thành Nam": ONLY the 4 text scenes the client asked to fix
# (feedbackVideoNam.docx, 2026-12-02), in her order, 1 s black between scenes, no music (voice + SFX only).
#   Cảnh 1 her 0:13.80–0:18.30  v7 S1 plate: giant SIU -> official SIU logo (S·I·U slam kept); "SIU ALUMNI" label -> logo + ALUMNI
#   Cảnh 2 her 1:08.80–1:12.93  NGHỀ CHỌN (beige) / NGƯỜI (red, no outline)
#   Cảnh 3 her 2:05.00–2:07.60  QUÂN · PHỤ (gold-beige) / SƯ (red, no outline)
#   Cảnh 4 her 2:37.77–2:46.70  CƠ HỘI / ƯỚC MƠ / HIỆN TẠI (no white, no outline, ~15 % smaller)
# Layers per scene (bottom -> top): word-free picture < logo letters / CapCut text < person cut-out (ProRes 4444) < titles.
# Assets: tools/assets_4canh.py.   python tools/build_4canh.py [--zip] [--qa]
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/siu-video-editing/scripts"))
import pycapcut as cc                                                           # noqa: E402
from capcut_kit import Project, F, KP, TO, FX, hexrgb, fit_px, text_width, font_file  # noqa: E402

ROOT = os.path.dirname(HERE); P = lambda *a: os.path.join(ROOT, *a); A = lambda *a: P("media", "4canh", *a)
W, H, FPS = 1080, 1920, 30
NAME = "SIU_Alumni_Nam_4Canh_SuaChu"
GAP = 1.0
# colours: no white, no outline (client guideline). Red = the official logo's red, sampled from SIU.png.
RED = hexrgb("#BA2029")
BEIGE = hexrgb("#EBD9BB")          # "be nhẹ"      (NGHỀ CHỌN, CƠ HỘI, HIỆN TẠI)
GOLDBEIGE = hexrgb("#E6C690")      # "vàng be nhẹ" (QUÂN, PHỤ)
CREAM = hexrgb("#FFF4DE")          # scene 1 titles stay exactly as they were (client: "giữ nguyên … chỉ đổi SIU")
SFX = lambda n: P("media", "sfx_real", n + ".wav")
LOGO = json.load(open(A("logo_meta.json")))

# scene: (key, her timeline start, length)
SCENES = [("s1", 13.80, 4.50), ("s2", 68.80, 124 / FPS), ("s3", 125.00, 78 / FPS), ("s4", 157.767, 268 / FPS)]
# words behind him (scene-local seconds; from v3_assets.BEHIND source times minus the scene's source start).
#   (scene, text, t0, t1, x, y, width_px, colour, fade_out)   t0 < 0 = already on screen when the scene starts (her cut)
S2, S3, S4 = 137.6667, 105.1667, 173.2333
WORDS = [
    ("s2", "NGHỀ CHỌN", 137.95 - S2, 140.80 - S2, 540, 298, 960, BEIGE, True),   # v5 y 330/610: -/+32 px so the
    ("s2", "NGƯỜI", 138.45 - S2, 140.80 - S2, 540, 642, 900, RED, True),     # Ờ accent no longer cuts CHỌN (v5 hid it with the white outline)
    ("s3", "QUÂN", 104.92 - S3, 107.7667 - S3, 215, 400, 370, GOLDBEIGE, False),
    ("s3", "SƯ", 105.88 - S3, 107.7667 - S3, 545, 400, 215, RED, False),
    ("s3", "PHỤ", 106.62 - S3, 107.7667 - S3, 870, 400, 320, GOLDBEIGE, False),
    ("s4", "CƠ HỘI", 174.80 - S4, 176.55 - S4, 540, 420, 840, BEIGE, True),
    ("s4", "ƯỚC MƠ", 176.65 - S4, 177.95 - S4, 540, 420, 840, RED, True),
    ("s4", "HIỆN TẠI", 179.30 - S4, 181.65 - S4, 540, 420, 840, BEIGE, True),
]
SPACING = 0.6                       # v3 words: +0.03 em between letters (CapCut letter_spacing unit = 0.05 em)
# scene 1 (plate-local seconds; v7 beats after the drop: B(k)-B(0))
B1, B2, B3 = 0.604, 1.184, 1.765
S1_END = 4.50
LOGO_H = 340                        # giant mark height px (Anton SIU was ~405 px tall incl. stroke; the mark is wider)
LOGO_C = (540, 728)                 # its centre = the v7 letters' centre (LY 735 on the wall, pushed ~3 %)
LABEL_Y, LABEL_PX, LABEL_SP = 222, 40, 4


def ink_offset(text, px):
    """CapCut centres the text's line box; the v3 words were centred on their ink. Returns ink_centre - box_centre (px)."""
    f = ImageFont.truetype(font_file("Anton-Regular.ttf"), 400); asc, desc = f.getmetrics()
    x0, y0, x1, y1 = f.getbbox(text, anchor="ls")                        # relative to the baseline (y down)
    return ((y0 + y1) / 2 - (desc - asc) / 2) * px / 400


def halo_png(text, x, y, px):
    """Soft dark halo behind ONE beige word (blurred rounded box, no edge). Sits under the word and under the person layer,
    so Nam stays bright and red words keep the bright wall they read on. Own layer: the client can switch it off."""
    tw = text_width(text, "Anton", px, SPACING); out = A(f"halo_{abs(hash((text, x, y))) % 10**8}.png")
    if not os.path.exists(out):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); hw, hh = tw / 2 + 40, px * 0.55
        d.rounded_rectangle([x - hw, y - hh, x + hw, y + hh], radius=int(hh), fill=(10, 8, 18, 150))
        im.filter(ImageFilter.GaussianBlur(55)).save(out)
    return out


def glyph_mask(text, px, x, y):
    """Boolean canvas mask of the word's ink, ink-centred on (x, y) like the v3 words."""
    f = ImageFont.truetype(font_file("Anton-Regular.ttf"), int(round(px))); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    xx = x - text_width(text, "Anton", px, SPACING) / 2
    for c in text: d.text((xx, y), c, font=f, fill=255, anchor="ls"); xx += f.getlength(c) + SPACING * 0.05 * px
    m = np.asarray(im) > 40; ys = np.where(m.any(1))[0]; return np.roll(m, int(round(y - (ys[0] + ys[-1]) / 2)), axis=0)


def word_px(text, width):
    return fit_px(text, "Anton", 600, width, SPACING)


def letter_pngs():
    """Logo letters at final pixel size (+ a soft drop shadow, no outline) and the small 'SIU' for the label."""
    k = LOGO_H / LOGO["mark_h"]; out = {}
    for ch in "SIU":
        im = Image.open(A(f"logo_{ch}.png")).convert("RGBA"); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        pad = 40; c = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); a = im.getchannel("A").point(lambda v: int(v * 0.42))
        blk = Image.new("RGBA", im.size, (8, 6, 16, 255)); blk.putalpha(a); sh.alpha_composite(blk, (pad + 5, pad + 9))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(11))); c.alpha_composite(im, (pad, pad))
        path = A(f"logo_{ch}_{LOGO_H}.png"); c.save(path)
        cx = LOGO_C[0] + LOGO[ch]["dx"] * k; cy = LOGO_C[1] + LOGO[ch]["dy"] * k
        out[ch] = (path, cx + 2, cy + 2)                                  # +2: shadow pad is asymmetric (5, 9) -> centre shift
    small = Image.open(A("logo_SIU.png")).convert("RGBA"); hs = 29
    small = small.resize((round(small.width * hs / small.height), hs), Image.LANCZOS); sp = A("logo_SIU_small.png"); small.save(sp)
    out["small"] = (sp, small.width)
    return out


def place_png(p, path, start, dur, cx, cy, track, slam=None, rise=False):
    im = Image.open(path); kc = min(W / im.width, H / im.height); sc = 1.0 / kc
    s = p.video(path, start, dur, track=None, scale=sc, x=cx, y=cy)
    if slam: p.keys(s, KP.uniform_scale, [(0, slam * sc), (2 / FPS, 0.96 * sc), (4 / FPS, 1.015 * sc), (6 / FPS, sc)]); p.keys(s, KP.alpha, [(0, 0.0), (2 / FPS, 1.0)])
    if rise:
        y0 = (H / 2 - cy) / (H / 2); p.keys(s, KP.alpha, [(0, 0.0), (0.2, 1.0)]); p.keys(s, KP.position_y, [(0, y0 - 0.02), (0.25, y0)])
    p.script.add_segment(s, track); return s


def build(make_zip=False):
    p = Project(NAME)
    p.script.maintrack_adsorb = False                                       # keep the 1 s spacers where they are
    p.tracks(video=["Nền · cảnh (không chữ)", "Lớp tối dưới chữ", "Lớp tối dưới chữ 2", "Đường kẻ vàng", "Logo SIU · S", "Logo SIU · I", "Logo SIU · U"],
             text=["Chữ sau lưng 1", "Chữ sau lưng 2", "Chữ sau lưng 3"], audio=["Giọng nói"], effect=["Hiệu ứng · rung"])
    vt = cc.TrackType.video; tt = cc.TrackType.text                         # these must sit ABOVE the words (absolute index)
    p.script.add_track(vt, "Người (tách nền) · luôn trên chữ", absolute_index=16000)
    p.script.add_track(vt, "Logo SIU nhỏ (nhãn)", absolute_index=17000)
    p.script.add_track(tt, "Chữ · nhãn", absolute_index=17100); p.script.add_track(tt, "Chữ · nhãn 2", absolute_index=17101)
    p.script.add_track(tt, "Chữ · tên", absolute_index=17102)
    black = A("den.png")
    if not os.path.exists(black): Image.new("RGB", (W, H), (0, 0, 0)).save(black)
    T0, t, plan = {}, 0.0, []
    for i, (key, her, d) in enumerate(SCENES):
        T0[key] = t
        p.script.add_segment(p.video(A(f"{key}_nen.mp4"), t, d, track=None), "Nền · cảnh (không chữ)")
        p.script.add_segment(p.video(A(f"{key}_nguoi.mov"), t, d, track=None), "Người (tách nền) · luôn trên chữ")
        if key != "s1": p.audio(A(f"{key}_giong.wav"), t, min(d, p.mat(A(f"{key}_giong.wav"), audio=True).duration // 1000 / 1000), vol=1.0, track="Giọng nói")
        plan.append(f"| Cảnh {i + 1} | {t:6.2f}–{t + d:6.2f} | her {int(her // 60)}:{her % 60:05.2f}–{int((her + d) // 60)}:{(her + d) % 60:05.2f} |")
        t += d
        if i < len(SCENES) - 1:
            p.script.add_segment(p.video(black, t, GAP, track=None), "Nền · cảnh (không chữ)"); t += GAP
    TOTAL = t

    # ---- scene 1: official logo letters slam behind him on the beats (v7 timing), titles as before + "SIU ALUMNI"
    t1 = T0["s1"]; L = letter_pngs()
    for ch, hit in zip("SIU", (0.0, B1, B2)):
        path, cx, cy = L[ch]; place_png(p, path, t1 + hit, S1_END - hit, cx, cy, f"Logo SIU · {ch}", slam=1.9)
    shade = p.video(P("media", "v6", "top_shade.png"), t1, S1_END, track=None); p.keys(shade, KP.alpha, [(0, 0.0), (0.2, 1.0)])
    p.script.add_segment(shade, "Lớp tối dưới chữ")
    r = p.video(P("media", "v6", "rule_310_220.png"), t1 + B3, S1_END - B3, track=None); p.keys(r, KP.scale_x, [(0, 0.0), (0.18, 1.0)])
    p.script.add_segment(r, "Đường kẻ vàng")
    lab_a, lab_b = t1 + 1.4745, t1 + S1_END - 0.055
    seg = p.text("Chữ · nhãn", "THE CAREER PATH", lab_a, lab_b - lab_a, 540, 270, LABEL_PX, F.Montserrat, CREAM, maxw=900, spacing=LABEL_SP,
                 bold=True, outro=TO.渐隐, outro_d="0.15s")
    p.keys(seg, KP.alpha, [(0, 0.0), (0.2, 1.0)]); p.keys(seg, KP.position_y, [(0, (H / 2 - 270) / (H / 2) - 0.02), (0.25, (H / 2 - 270) / (H / 2))])
    # "SIU ALUMNI" (she added it in her edit): SIU = the logo, ALUMNI = text, same spot, same timing as she had it
    sp, sw = L["small"]; aw = text_width("ALUMNI", "Montserrat", LABEL_PX, LABEL_SP); gap = 22
    x0 = 540 - (sw + gap + aw) / 2; al_a = t1 + 1.55
    place_png(p, sp, al_a, lab_b - al_a, x0 + sw / 2, LABEL_Y, "Logo SIU nhỏ (nhãn)", rise=True)
    seg = p.text("Chữ · nhãn 2", "ALUMNI", al_a, lab_b - al_a, x0 + sw + gap + aw / 2, LABEL_Y, LABEL_PX, F.Montserrat, CREAM, maxw=900,
                 spacing=LABEL_SP, bold=True, outro=TO.渐隐, outro_d="0.15s")
    p.keys(seg, KP.alpha, [(0, 0.0), (0.2, 1.0)]); p.keys(seg, KP.position_y, [(0, (H / 2 - LABEL_Y) / (H / 2) - 0.02), (0.25, (H / 2 - LABEL_Y) / (H / 2))])
    seg = p.text("Chữ · tên", "LÊ BÁ THÀNH NAM", t1 + B3, lab_b - t1 - B3, 540, 390, 128, F.Anton, CREAM, maxw=900, outro=TO.渐隐, outro_d="0.15s")
    p.keys(seg, KP.uniform_scale, [(0, 1.45), (2 / FPS, 0.96), (4 / FPS, 1.015), (6 / FPS, 1.0)]); p.keys(seg, KP.alpha, [(0, 0.0), (1 / FPS, 1.0)])
    p.effect(FX.震动, t1, 0.2, "Hiệu ứng · rung")                          # tail of the v7 drop shake (her cut starts 0.2 s in)
    for at, n, v in [(B1 - 0.28, "impact_quick_zoom", 0.26), (B2 - 0.28, "impact_quick_zoom", 0.28), (B3, "pop_light", 0.30)]:
        p.sfx(t1 + at, SFX(n), v)
    p.tracks(audio=["SFX · drop"])                                          # the drop impact, from the frame her cut starts on
    p.script.add_segment(p.audio(SFX("impact_intro"), t1, 0.9, src=0.26, vol=0.34), "SFX · drop")

    # ---- scenes 2–4: the words, now CapCut text BEHIND the person layer (same timing / motion as v5)
    lanes = {}; boxes = []; log = []
    for key, text, a, b, x, y, w, col, fade_out in WORDS:
        st = max(a, 0.0); d = b - st; px = word_px(text, w)
        tr = next(n for n in ("Chữ sau lưng 1", "Chữ sau lưng 2", "Chữ sau lưng 3") if lanes.get(n, -1) <= T0[key] + st)
        lanes[tr] = T0[key] + b
        off = ink_offset("H" if key == "s3" else text, px)                     # s3 is one row: one baseline (cap-centred)
        seg = p.text(tr, text, T0[key] + st, d, x, y - off, px, F.Anton, col, maxw=w + 2, spacing=SPACING)
        if a >= 0:
            p.keys(seg, KP.alpha, [(0, 0.0), (0.15, 0.80), (0.3, 0.96)] + ([(d - 0.25, 0.96), (d, 0.0)] if fade_out else []))
            p.keys(seg, KP.uniform_scale, [(0, 1.12), (0.1, 1.045), (0.3, 1.0), (d, 1.025)])
        else:                                                                # QUÂN: already in when her cut starts
            p.keys(seg, KP.uniform_scale, [(0, 1.0 + 0.025 * (-a) / (b - a)), (d, 1.025)])
        if col != RED:                                                       # halo with the word's own timing
            ht = next(n for n in ("Lớp tối dưới chữ", "Lớp tối dưới chữ 2") if lanes.get(n, -1) <= T0[key] + st); lanes[ht] = T0[key] + b
            hs = p.video(halo_png(text, x, y, px), T0[key] + st, d, track=None)
            p.keys(hs, KP.alpha, ([(0, 0.0), (0.3, 1.0)] if a >= 0 else []) + ([(d - 0.25, 1.0), (d, 0.0)] if fade_out else []))
            p.script.add_segment(hs, ht)
        tw = text_width(text, "Anton", px, SPACING)
        boxes.append((T0[key] + st, T0[key] + b, glyph_mask(text, px, x, y), text))
        log.append(f"{key} {text:10s} px {px:6.1f} width {tw:5.0f} y {y} (box centre {y - off:.0f})")
    for i in range(len(boxes)):                                             # real glyph pixels, not boxes (accents interleave by design)
        for j in range(i + 1, len(boxes)):
            a_, b_ = boxes[i], boxes[j]
            if min(a_[1], b_[1]) - max(a_[0], b_[0]) > 0.05:
                n = int((a_[2] & b_[2]).sum()); assert n == 0, f"text overlap {a_[3]} / {b_[3]}: {n} px"
    print("\n".join(log))

    draft = p.save()
    os.makedirs(P("out"), exist_ok=True)
    open(P("out", f"CUT_PLAN_{NAME}.md"), "w", encoding="utf-8").write(
        f"# {NAME} ({TOTAL:.2f} s) — 4 scenes, {GAP:.0f} s black between them, voice + SFX only\n\n| | timeline | her final video |\n|---|---|---|\n"
        + "\n".join(plan) + "\n")
    print(f"draft {draft}\ntotal {TOTAL:.2f} s"); print("\n".join(plan))
    if make_zip: p.package(P("out", f"{NAME}_CapCut.zip"), guide_title="SIU Alumni – Lê Bá Thành Nam – 4 cảnh sửa chữ")
    return T0


# ---------------------------------------------------------------- QA: composite stills of the layers (what CapCut should show)
def qa():
    import subprocess, io
    sys.path.insert(0, HERE); import build3 as b3
    def frame(path, t, rgba=False):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True).stdout
        return Image.open(io.BytesIO(raw)).convert("RGBA")
    def text_layer(text, px, col, x, y, spacing=SPACING, font="Anton-Regular.ttf"):
        f = ImageFont.truetype(font_file(font), int(px)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        tw = text_width(text, "Anton" if "Anton" in font else "Montserrat", px, spacing); xx = x - tw / 2
        for c in text:
            d.text((xx, y), c, font=f, fill=tuple(int(v * 255) for v in col) + (255,), anchor="lm" if False else "ls"); xx += f.getlength(c) + spacing * 0.05 * px
        bb = lay.getbbox(); dy = y - (bb[1] + bb[3]) / 2                    # centre the ink on y (what ink_offset aims for)
        lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay2.alpha_composite(lay, (0, int(round(dy))))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = lay2.getchannel("A").point(lambda v: int(v * 0.5))
        k = Image.new("RGBA", (W, H), (0, 0, 0, 255)); k.putalpha(a); sh.alpha_composite(k, (0, 4)); sh = sh.filter(ImageFilter.GaussianBlur(7))
        sh.alpha_composite(lay2); return sh
    tiles, log = [], []
    for key, text, a, b, x, y, w, col, fo in WORDS:
        t = max(a, 0) + min(1.0, (b - max(a, 0)) * 0.6)
        bg = frame(A(f"{key}_nen.mp4"), t); per = frame(A(f"{key}_nguoi.mov"), t)
        px = word_px(text, w); lay = text_layer(text, px, col, x, y)
        raw = np.asarray(bg.convert("RGB").crop(lay.getbbox()), np.float64) / 255
        if col != RED: bg.alpha_composite(Image.open(halo_png(text, x, y, px)).convert("RGBA"))
        bb = lay.getbbox(); reg = np.asarray(bg.convert("RGB").crop(bb), np.float64) / 255
        log.append(f"{key} {text:10s} contrast without shade {b3.contrast(col, raw):.2f}")
        c = b3.contrast(col, reg); log.append(f"{key} {text:10s} contrast {c:.2f}")
        bg.alpha_composite(lay); bg.alpha_composite(per); tiles.append((f"{key} {text}", bg))
    # scene 1 at 3.0 s
    L = letter_pngs(); bg = frame(A("s1_nen.mp4"), 3.0)
    for ch in "SIU":
        path, cx, cy = L[ch]; im = Image.open(path); bg.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    bg.alpha_composite(Image.open(P("media", "v6", "top_shade.png")).convert("RGBA")); bg.alpha_composite(frame(A("s1_nguoi.mov"), 3.0))
    bg.alpha_composite(Image.open(P("media", "v6", "rule_310_220.png")).convert("RGBA"))
    sp, sw = L["small"]; aw = text_width("ALUMNI", "Montserrat", LABEL_PX, LABEL_SP); x0 = 540 - (sw + 22 + aw) / 2
    sm = Image.open(sp); bg.alpha_composite(sm, (int(x0), int(LABEL_Y - sm.height / 2)))
    for txt, px, xx, yy, fnt, sp_ in [("ALUMNI", LABEL_PX, x0 + sw + 22 + aw / 2, LABEL_Y, "Montserrat-Bold.otf", LABEL_SP),
                                      ("THE CAREER PATH", LABEL_PX, 540, 270, "Montserrat-Bold.otf", LABEL_SP),
                                      ("LÊ BÁ THÀNH NAM", fit_px("LÊ BÁ THÀNH NAM", "Anton", 128, 900), 540, 390, "Anton-Regular.ttf", 0)]:
        bg.alpha_composite(text_layer(txt, px, CREAM, xx, yy, sp_, fnt))
    tiles.insert(0, ("s1 SIU logo", bg))
    tw_, th_ = 360, 640; sheet = Image.new("RGB", (tw_ * 5, (th_ + 30) * 2), (20, 20, 20)); d = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate(tiles):
        x, y = (i % 5) * tw_, (i // 5) * (th_ + 30); sheet.paste(im.convert("RGB").resize((tw_, th_)), (x, y + 30)); d.text((x + 6, y + 8), lab, fill=(255, 230, 120))
    os.makedirs(P("qa", "4canh"), exist_ok=True); sheet.save(P("qa", "4canh", "QA_4canh.jpg"), quality=90)
    tiles[0][1].convert("RGB").save(P("qa", "4canh", "QA_canh1_full.jpg"), quality=92)
    print("\n".join(log)); print(P("qa", "4canh", "QA_4canh.jpg"))


if __name__ == "__main__":
    if "--qa" in sys.argv: qa()
    else: build("--zip" in sys.argv)
