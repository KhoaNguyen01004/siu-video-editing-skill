# EXAMPLE (SIU Alumni Nam reel, 4-scene text fix 2026-12-02): imports project modules (smooth, v3_assets, intro_v7,
# build3) from that project. Copy the method, not the paths. See references/layered-behind-text.md.
# assets_4canh.py — layers for the 4-scene text fix (client feedback 2026-12-02, feedbackVideoNam.docx).
# The words in these scenes were BAKED into the picture (v5 seg10/11/15 "words behind him", v7 S1 giant SIU), so they could
# not be edited. Here every scene becomes 3 layers for CapCut:  word-free picture (H.264)  <  CapCut text / SIU logo  <
# person cut-out (ProRes 4444 alpha, same pixels as the picture so the edge is invisible).
#   python tools/assets_4canh.py [s1 s2 s3 s4 logo]
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import smooth, v3_assets  # noqa: E402

ROOT = os.path.dirname(HERE); P = lambda *a: os.path.join(ROOT, *a)
W, H, FPS = 1080, 1920, 30
OUT = P("media", "4canh"); os.makedirs(OUT, exist_ok=True)
CUTS = v3_assets.CUTS
# scene -> (seg, first seg-local frame, end seg-local frame (excl.)); from frame-matching the client's final video:
#   sc2 her 68.80 (her jump cut) = src 137.667 .. src 141.80;  sc3 her 125.00 = src 105.167 .. seg end;
#   sc4 her 157.77 = seg15 start .. her 166.70 = src 182.167 (before "Từ người được trao cơ hội", not part of the brief)
SEGSC = {"s2": (11, 4130 - CUTS[11], 4254 - CUTS[11]), "s3": (10, 3155 - CUTS[10], CUTS[11] - CUTS[10]),
         "s4": (15, 0, 5465 - CUTS[15])}


def enc_alpha(out):
    """RGBA rawvideo -> ProRes 4444 with alpha (CapCut 9.8 reads it)."""
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "8", "-qscale:v", "8",   # 53.7 dB vs default, 1/3 size
                             "-vendor", "apl0", out], stdin=subprocess.PIPE)


def person_rgba(fr, mask):
    """Frame pixels where the person is, transparent (and black) elsewhere — black keeps the ProRes small."""
    a = np.asarray(fr.convert("RGB"), np.uint8); m = np.asarray(mask, np.uint8)
    out = np.zeros((H, W, 4), np.uint8); keep = m > 0
    out[keep, :3] = a[keep]; out[..., 3] = m
    return out


def seg_scene(name):
    import rembg
    seg, k0, k1 = SEGSC[name]; sess = None
    s0, s1, xs = v3_assets.FRAMING[seg]; n = CUTS[seg + 1] - CUTS[seg]; sw, sh = 1440, 2560
    bg_out, pe_out = os.path.join(OUT, f"{name}_nen.mp4"), os.path.join(OUT, f"{name}_nguoi.mov")
    a0 = (CUTS[seg] + k0) / FPS; a1 = (CUTS[seg] + k1) / FPS
    wav = os.path.join(OUT, f"{name}_giong.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", P("graded_v3", f"seg{seg:02d}.mp4"), "-ss", f"{k0 / FPS:.4f}", "-to", f"{k1 / FPS:.4f}",
                    "-vn", "-c:a", "pcm_s16le", "-ar", "48000", wav], check=True)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P("graded_v3", f"seg{seg:02d}.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc, encp = smooth._enc(bg_out), enc_alpha(pe_out); prev = None
    for k in range(k1):
        buf = dec.stdout.read(sw * sh * 3)
        if k < k0: continue
        s = s0 + (s1 - s0) * smooth.ease(k / max(n - 1, 1))          # the v5 push-in, unchanged
        fr = smooth._affine(Image.frombytes("RGB", (sw, sh), buf).convert("RGBA"), W, H, s, xs, 0)
        mp = P("graded_v3", "masks", f"seg{seg:02d}", f"{k:05d}.png")
        if os.path.exists(mp): m = np.asarray(Image.open(mp), np.float32) / 255
        else:
            sess = sess or rembg.new_session("u2net_human_seg")
            mm = rembg.remove(fr.convert("RGB").resize((540, 960), Image.BILINEAR), session=sess, only_mask=True); mm.save(mp)
            m = np.asarray(mm, np.float32) / 255
        m = m if prev is None else 0.65 * m + 0.35 * prev; prev = m
        mask = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
        enc.stdin.write(fr.convert("RGB").tobytes()); encp.stdin.write(person_rgba(fr, mask).tobytes())
    dec.stdout.close(); dec.wait()
    for e in (enc, encp): e.stdin.close(); e.wait()
    print(name, f"src {a0:.3f}-{a1:.3f} ({(k1 - k0) / FPS:.3f} s)", bg_out, pe_out, flush=True)


def clean_matte():
    """v7's rembg matte of IMG_7899 also grabbed the POSTER graduate's cap + face around Nam's head, which hid the 'I' of the
    logo (user, 2026-12-02). Above his collar keep only his traced head + hair; drop stray blobs (keeps his raised hand)."""
    from PIL import ImageDraw
    from scipy import ndimage
    out = os.path.join(OUT, "matte_7899_nam.png")
    head = [(506, 992), (494, 962), (483, 928), (477, 898), (478, 872), (487, 850), (506, 833), (536, 821), (570, 822), (597, 832),
            (615, 849), (625, 872), (629, 900), (627, 932), (619, 962), (607, 992)]      # 1080x1920 px, traced on the photo
    m = np.asarray(Image.open(P("media", "v7", "matte_7899.png")).convert("L"))
    keep = Image.new("L", (W, H), 0); d = ImageDraw.Draw(keep); d.polygon(head, fill=255); d.rectangle([0, 992, W, H], fill=255)
    new = (m * np.asarray(keep.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255).astype(np.uint8)
    lab, n = ndimage.label(new > 128); sz = ndimage.sum(new > 128, lab, range(1, n + 1))
    ok = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 3000])
    Image.fromarray(np.where(ndimage.binary_dilation(ok, iterations=6), new, 0).astype(np.uint8)).save(out)
    return out


def s1():
    """v7 S1 plate WITHOUT the Anton S-I-U letters: same push, spotlight, vignette, grain; + his cut-out with that push."""
    import intro_v7 as iv
    dur = 4.5; n = int(round(dur * FPS))                                   # her cut: plate 0 .. 4.50 s
    base = Image.open(P("media", "v6", "full_IMG_7899.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
    m = Image.open(clean_matte()).convert("L").filter(ImageFilter.GaussianBlur(1.2))
    bg_full = base.convert("RGBA")
    y, x = np.mgrid[0:H, 0:W]; pool = np.exp(-(((x - 560) / 520) ** 2 + ((y - 1250) / 760) ** 2))
    bg_dim = Image.fromarray(np.clip(np.asarray(base, np.float32) * (0.42 + 0.3 * pool)[..., None], 0, 255).astype(np.uint8)).convert("RGBA")
    mrgba = Image.merge("RGBA", (m, m, m, m))
    dur7 = iv.B(8) - iv.B(0)

    def z(t): return 1.0 + 0.12 * (1 - iv.eo(t / 0.25)) + 0.05 * (t / dur7)

    def frame(t):
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        iv.put(fr, Image.blend(bg_full, bg_dim, iv.eo(t / 0.35)), W / 2, H / 2, z(t)); return fr

    def matte(t):
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); iv.put(c, mrgba, W / 2, H / 2, z(t)); return c.getchannel("A")

    enc, encp = smooth._enc(os.path.join(OUT, "s1_nen.mp4")), enc_alpha(os.path.join(OUT, "s1_nguoi.mov"))
    for i in range(n):
        t = i / FPS
        if t < 0.2:                                                          # same 3-subframe blur as the plate's drop snap
            sub = (-1 / (3 * FPS), 0, 1 / (3 * FPS))
            fr = Image.fromarray((sum(np.asarray(frame(t + d).convert("RGB"), np.float32) for d in sub) / 3).astype(np.uint8))
            ma = Image.fromarray((sum(np.asarray(matte(t + d), np.float32) for d in sub) / 3).astype(np.uint8))
        else: fr, ma = frame(t), matte(t)
        fin = iv.finish(fr, i)
        enc.stdin.write(fin.tobytes()); encp.stdin.write(person_rgba(fin, ma).tobytes())
    for e in (enc, encp): e.stdin.close(); e.wait()
    print("s1", n, "frames", flush=True)


def logo():
    """Official SIU mark (client's SIU.png) split into S / I / U at its alpha gaps, each cropped tight (+ pad), plus the
    whole mark cropped. Offsets of each letter centre from the mark centre are saved for exact re-assembly."""
    import json
    im = Image.open(os.path.expanduser("~/Downloads/SIU.png")).convert("RGBA")
    a = np.asarray(im)[..., 3]; cols = np.where(a.max(0) > 8)[0]; rows = np.where(a.max(1) > 8)[0]
    y0, y1 = rows[0], rows[-1] + 1; mark = im.crop((cols[0], y0, cols[-1] + 1, y1)); mark.save(os.path.join(OUT, "logo_SIU.png"))
    gaps = np.where(a[:, cols[0]:cols[-1] + 1].max(0) <= 8)[0] + cols[0]
    runs, start = [], cols[0]
    for g in list(gaps) + [cols[-1] + 2]:
        if g > start: runs.append((start, g))
        start = g + 1
    runs = [r for r in runs if r[1] - r[0] > 20]
    assert len(runs) == 3, runs
    cx_mark, cy_mark = (cols[0] + cols[-1] + 1) / 2, (y0 + y1) / 2; meta = {"mark_w": int(cols[-1] + 1 - cols[0]), "mark_h": int(y1 - y0)}
    for ch, (c0, c1) in zip("SIU", runs):
        ra = np.where(a[:, c0:c1].max(1) > 8)[0]
        im.crop((c0, ra[0], c1, ra[-1] + 1)).save(os.path.join(OUT, f"logo_{ch}.png"))
        meta[ch] = dict(dx=(c0 + c1) / 2 - cx_mark, dy=(ra[0] + ra[-1] + 1) / 2 - cy_mark, w=int(c1 - c0), h=int(ra[-1] + 1 - ra[0]))
    json.dump(meta, open(os.path.join(OUT, "logo_meta.json"), "w"), indent=1); print(meta)


if __name__ == "__main__":
    todo = sys.argv[1:] or ["logo", "s1", "s2", "s3", "s4"]
    for t in todo:
        if t == "logo": logo()
        elif t == "s1": s1()
        else: seg_scene(t)
