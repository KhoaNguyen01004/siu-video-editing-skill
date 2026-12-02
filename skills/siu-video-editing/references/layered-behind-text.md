# Words behind the speaker, as layers the client can edit

This is the method from the Nam reel 4-scene fix (2026-12-02). The school sent a text-only fix list for 4 scenes of a cut
the client had edited herself. Words that were baked into the picture can only be fixed by us, and every fix means a
re-render, so ship them as layers.
Templates: `templates/behind_layers_assets_example.py` and `templates/behind_layers_build_example.py` (project files
`tools/assets_4canh.py` and `tools/build_4canh.py` in PhongVanNamOCB).

## When the client asks to fix "only these scenes"
1. **Get her final cut** (the Drive link) and work on HER timeline, not on our last version. She re-orders and trims
   things, and she can pull pieces from different versions: scene 1 came from opening v7, not from v5.
2. **Map her timestamps to our source by frame-matching.** For each of her frames, compare 108×192 grey frames against
   our baked segments, masking out the text zone. The offset is constant inside a shot and jumps at her hidden jump cuts:
   NGHỀ CHỌN started after an invisible cut at her 68.80 s. Audio cross-correlation alone was 0.7 confident there.
3. **Find the shot cuts** with frame differencing (mean |Δ| > 40 on 108×192 grey). Each delivered scene runs from her cut
   (or jump cut) to about 1 s after the last word, and stops before any text the brief did not mention.
4. Put the scenes in her order with **1 s of black between them**, as a black PNG on the main track. Set
   `maintrack_adsorb=False` so CapCut does not close the gaps.
5. **No music** when she drops the scenes into her own edit. Voice goes on its own track (a WAV cut from the graded
   segment); keep the SFX that were already there.

## Layer stack (bottom → top)
| Track | Content | render_index |
|---|---|---|
| Nền · cảnh (không chữ) | the picture with its push-in, re-rendered WITHOUT words (H.264 CRF 15) | 0 |
| Lớp tối dưới chữ (1, 2) | soft dark halo PNG behind each light word, timed with that word | 1–2 |
| Logo SIU · S / I / U | logo letter PNGs with slam keyframes | 4–6 |
| Chữ sau lưng 1–3 | CapCut text (Anton), v5 timing: alpha 0→0.96 in 0.3 s, scale 1.12→1.0, +2.5 % drift, 0.25 s fade-out | 15000+ |
| Người (tách nền) · luôn trên chữ | person cut-out, **ProRes 4444 alpha**, made from the SAME frame as the picture | `absolute_index=16000` |
| Titles that must stay on top | labels, name | 17000+ |

- The person layer's RGB is the picture's own frame, with the alpha taken from the mask. Pixels outside the person are
  black, which keeps the ProRes small. Encode it with `prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8
  -qscale:v 8`: 53.7 dB against the default settings at about a third of the size (~9.5 MB/s at 1080×1920).
- Masks: rembg `u2net_human_seg` at 540×960, cached per frame (`graded_v3/masks/segNN/kkkkk.png`), EMA 0.65/0.35,
  1.2 px blur. Only fill in the frames that are missing.
- Install check: in `draft_content.json` the tracks are sorted by render_index; the person track must sit above the
  text tracks.
- Not yet verified in CapCut 9.8 (2026-12-02): that text really draws under a video track with a higher render_index.
  Open the draft once and look before you rely on it.

## Mask QA (mandatory)
**View every mask as a red overlay on the photo before using it.** The v7 matte of IMG_7899 included the POSTER
graduate's cap and face behind Nam's head, and that cut off the "I" of the logo. The user spotted it. On photos with
people in the background (posters, crowds), keep the mask above the collar only inside a traced head-and-hair polygon.
Then drop the small blobs but keep the hands: Nam's raised hand is a separate component of about 5,000 px, so filter on
> 3,000 px, not on "largest only". See `clean_matte()`.

## Colour and readability (school rule)
- No white, no outline. Beige #EBD9BB, gold-beige #E6C690, logo red #BA2029, CapCut soft shadow (alpha 0.5, diffuse 14).
- Measure with `contrast()` (75th-percentile luminance behind the ink). On the gold-lit OCB set, beige measured
  1.05–1.8. A **per-word halo** (rounded box, blur 55, alpha 150/255) under that word only brought it to 2.1–3.7.
  A global top gradient also lifted beige, but it dropped red to 1.0, because red is dark. Never darken behind red words.
- The halo sits UNDER the person layer, so the speaker is never darkened.

## Typography checks
- Overlap check on **real glyph masks** (`glyph_mask()`), not on boxes. Vietnamese accents (Ề, Ọ, Ờ) reach far
  beyond the cap height. NGƯỜI's Ờ ran 3,093 px into CHỌN; the white outline used to hide it. Nudge rows apart until
  the gap is ≥ 14 px (here ±32 px).
- CapCut centres a text's line box (ascent + descent). To centre the ink like the baked words did, shift by
  `ink_offset()`. Words that share a row (QUÂN · SƯ · PHỤ) are centred on the cap height so they share one baseline.
- Width: `fit_px(text, "Anton", 600, target_width, spacing)`. The v3 words used +0.03 em per gap, which is CapCut
  letter_spacing 0.6. "A bit smaller" = 85 %.

## Logo letters
- Split `SIU.png` at the alpha column gaps into S / I / U and save each letter's centre offset from the mark's centre
  (`logo_meta.json`). Size the mark by height (~340 px for the giant one). The mark is 2.26:1, wider than Anton.
- Each letter goes on its own video track: true pixel size via `scale = 1/min(W/w, H/h)`, slam keyframes
  1.9 → 0.96 → 1.015 → 1 over 6 frames, alpha in over 2 frames, on the original beats.
- Inside a title line ("SIU ALUMNI"): the logo PNG at cap height (29 px for Montserrat Bold 40) + "ALUMNI" as text,
  centred as a pair.

## Fonts
CapCut's effect cache can be wiped, and Anton with it. `capcut_kit.font_file()` falls back to `scripts/fonts/`
(Anton and Montserrat Bold, both SIL OFL 1.1).
