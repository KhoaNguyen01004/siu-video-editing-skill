# Editorial kinetic style (interview / alumni / speaker stories for social media)

Learned 2026-11-27 from the SIU Alumni "Lê Bá Thành Nam (OCB)" project. v1 was an elegant, calm documentary that followed
the brief literally ("premium personal documentary… not a fast-paced social media montage"); the client then wrote:
**"too slow and melancholic… I want pride, inspiration and excitement"** and sent a reference to copy the *visual language*
of (THALIC Voice, "Nghe thế hệ trước dạy thế nào là yêu", TikTok). Lesson: for SIU social video, "premium/elegant" still
means **social-first energy**; restraint is for the typography, not for the pacing.

## What the reference does (studied frame by frame)
| Device | How it looks | When |
|---|---|---|
| **Theme word, huge** | One word ("TÌNH YÊU") in a heavy condensed display font, ~90 % of frame width, cream or rose with a dark soft shadow, top third of the frame | Recurs in the hook and at every return to the theme |
| **Word behind the person** | The giant word is partly hidden by the speaker's head (person matte over the text) | Big statements; cheap with a static interview camera |
| **Quote line** | The speaker's own punchline in caps, quotation marks, bold condensed, cream with dark outline, mid-lower frame | Each soundbite of the cold open |
| **Two-level phrase** | Small lead-in line + one giant word ("KHÔNG HỢP NHAU, KHÔNG CÓ / TÌNH YÊU") | When the key word ends the sentence |
| **Script accent** | A yellow brush/italic line ("có nghĩa là gì?") | Questions, warm asides |
| **Pill tag** | White rounded pill with an icon + short topic ("TÌNH YÊU LÀ GÌ?") | Topic / chapter markers |
| **Boxed italic subtitle** | Host lines only, small serif italic in a dark box | Narration, not the interviewees |
| **Cold open** | 5 people's strongest 1–3 s soundbites back to back, each with its own keyword, flash / light-leak cuts | First ~13 s |
| **Look** | Warm, sunny, saturated grade | Whole video |

## How we adapted it (SIU v3)
- Hook: one keyword per soundbite, his exact words ("CƠ HỘI" behind him, "NGÃ RẼ", "10+" behind him, "BA GIỀNG MỐI",
  "LẦN ĐẦU TIÊN", "TỪ DƯỚI QUÊ LÊN"), pop SFX on each, riser + white flash (CapCut 闪白) into a **reveal card**
  (v4: real SIU graduation-banner photo, lightly blurred with a slow push, a SIU-navy band wiping in between crimson rules;
  "SIU ALUMNI" white Anton with crimson SIU + "The Career Path" white italic. v3's navy + gold bokeh "looked like AI").
- Montage: photo **cards fly in and stack on the beat** over a blurred copy of the top card's own photo (cross-fading,
  film grain; v3's bokeh was rejected), a camera-shutter SFX per card, (one card per 2 beats ≈ 1.07 s at 112 BPM; ≥ 1 s per photo
  avoids "chóng mặt"), entry 0.34 s with a small overshoot, a "clear" card when the story changes era (SIU → career →
  today) so the job-title text never sits on another employer's photo. Hero photo full-bleed + CapCut 金粉闪闪 sparkle.
- Interview: **behind-subject words** at the big lines (QUÂN · SƯ · PHỤ, NGHỀ CHỌN / NGƯỜI, CƠ HỘI → ƯỚC MƠ → HIỆN TẠI,
  CẢM ƠN / SIU), **keywords on every B-roll** taken from what he says at that moment (SACOMBANK · 4 NĂM, THƯ VIỆN ĐẦU TIÊN,
  QUẬN 9, TIẾNG ANH KỸ NĂNG…), **chapter pills** (crimson pill, cream Montserrat), lists that build word by word with a tick.
- Fonts (CapCut, Vietnamese OK, K measured): Anton (keywords, caps), Playfair Display Italic (lead-ins / quotes, 逐字),
  Montserrat Bold (pills, labels). ~~v4 palette: white + crimson with a white outline~~ — **superseded by the school rule
  (2026-12-02): no white text, no outlines; beige #EBD9BB / gold-beige #E6C690 / logo red #BA2029; SIU = logo image.**
  Text inside x 150–930, y 215–1500.
- Music: the client wants **options first** (uplifting / modern energetic / cinematic triumphant) and a **climax on the
  thank-you**. Levels per option from a simulated mix: hook ~10 dB voice-over-music, interview ~14 dB, montage music
  ≈ −13 dB RMS, thank-you ~6 dB (the track's own swell), full music after the last word.

## Recipes
- **Words behind a person** (`tools/v3_assets.py` in the project): decode the interview piece, apply its framing, matte the
  person per frame with rembg `u2net_human_seg` at 540×960 (≈ 2 s/frame on this laptop; only frames where a word is
  visible), EMA-smooth the mask (0.65/0.35), upscale + 1.2 px blur, composite frame → word (Anton, soft shadow, 0.3 s
  ease-out scale 1.12→1.0, slow 2.5 % drift) → person. **Do not bake any more**: ship picture < CapCut text < person
  cut-out (ProRes 4444) so the client can edit the words (layered-behind-text.md); foreground keywords stay CapCut text. Check one still per word before the full bake (overlaps such as "SIU" covering "CẢM ƠN").
- **Card montage**: bake it (PIL per frame, sub-pixel, eased) instead of 12 CapCut tracks: overlapping cards need the
  newest on top, which cyclic CapCut tracks cannot guarantee.
- **Keyword timing**: from word timestamps; in at the word (−0.1 s), out before the next keyword; ≥ 0.8 s on screen.
- **Verify every displayed word** against a second transcription pass; Whisper wrote "gìn mối / diện mối" for the saying
  "ba **giềng mối**". A no-VAD pass hallucinated "Hãy subscribe cho kênh…" over the hook: keep VAD on.

## SIU text devices (v4 — the client later preferred the v3 lettering; use these only if asked)
| Device | Build |
|---|---|
| Slanted bar under a keyword | PNG parallelogram (14°), crimson or navy, sized to the measured text + 0.9 em, own track "Thanh chữ n", wipes in from the left in 0.28 s (5 position keyframes), text slides in 0.12 s later (向右滑动) |
| Stamp word | Anton, SIU crimson, white outline (border 34), 弹出 |
| Brand word in a white line | white Anton, highlight "SIU" crimson, white border 30 (the outline only shows on the crimson word) |
| Lead-in | Playfair Display Italic white, 逐字; on a navy bar when it sits over the interview (his white shirt) |
| Alumnus line | giant crimson SIU behind him + "CỰU SINH VIÊN" + cohort / major on a navy bar + school name label |

## Approved lettering (v5, client choice)
Cream #FFF4DE Anton keywords (弹入), gold #F2B84B Anton accents, gold Playfair Display Italic lead-ins (渐显) in a dark
rounded box (navy-black 62 %) that WE draw as a PNG sized to the measured text. Every text is checked against the pixels
behind it at its mid-time (`contrast()` in build3.py); gold → cream when gold fails, a box when cream fails too. Words behind
the speaker: beige / logo red, no outline, as layers (layered-behind-text.md). No phrase twice on screen.

## Pace guard ("not too fast, no chóng mặt")
Shots ≥ 1 s (cards ~1.07 s), no camera shake, no glitch, one white flash per video (the reveal), keyword pops ≤ 1 per
~2 s, B-roll dissolves 0.25 s, interview pieces keep their static punch-in scale (alternate wide / medium / close).

## Opening v6 (client review of v5, 2026-11-27): "bùm bùm bùm ra hình… chữ bay đùng đùng nhưng phải sang"
Client: the hook text and the one-card-at-a-time montage were "đơn giản, chán, cơ bản", the vertical frame "trống nhiều
quá" with landscape photos. What we built (`PhongVanNamOCB/tools/build_opening.py`, opening only, 29 s):
- **Music structure first**: the track's quiet break bar sits under the hook's last line, the DROP lands exactly at the hook
  end (13.6 s); the intro is 7 bars after the drop and ends on a downbeat.
- **Hook**: every keyword SLAMS (scale 1.45 → 0.96 → 1.015 → 1.0 over 6 frames, alpha in 1 frame); each jump cut gets a
  different trick (white flash, chroma zoom, black flash, white flash + shake on the key word), snap-zoom punch on the
  incoming piece, pop / whoosh / glitch SFX, a tension motion-blur + riser under the break.
- **DROP**: white flash + shake + impact on a full-bleed portrait; "SIU ALUMNI · THE CAREER PATH" label + the name slammed at
  the top (clear of the banner's printed caption), a gold rule drawing on.
- **Collages that FILL the vertical frame**: per era, 3 polaroid cards slam on 3 consecutive beats — one tilted top-left,
  one straight centre, one tilted bottom-right (mirrored for the next era) — over a blurred, darkened copy of a photo;
  titles slam at the TOP. Nikon shutter per card, shake on the third.
- **A different transition per era**: grid 3×3 (SIU years), negative + camera click (career), white flash + motion blur
  (today), white flash + shake + sparkle (OCB hero card).
- Lettering stays the approved v3 look; contrast and overlap checks run at build time; title text never over another
  employer's photo.
- **Deliver only what was asked**: an opening-only CapCut project + a storyboard sheet composited from the project's own
  layers (no export).

## Character intro v7 (user: "còn chán… hoành tráng hơn", built with /brag-slim thinking)
One device per scene, each a baked plate (sub-pixel PIL, 3-subframe motion blur on fast frames, grain + vignette) on the
main track, titles stay editable CapCut text, scene changes on bar downbeats: (1) giant SIU-crimson letters slam one per
beat BEHIND the person (rembg matte of the still, background dimmed to a spotlight); (2) camera pulls back out of one
photo into a tilted (−9°) wall of era photos scrolling in alternate columns (outer columns may reuse photos; middle ones
never); (3) full-width strips slam in from alternating sides on 3 beats; (4) zoom-through: a gold-edged window of the next
photo grows from the centre and lands ON the beat while the current photo pushes through; (5) hero photo slams together
from two halves, a gold frame draws around it. `tools/intro_v7.py` + `build_opening_v7.py` in PhongVanNamOCB.
Print Unicode paths with PYTHONIOENCODING=utf-8 (cp1252 crash after the encode).
