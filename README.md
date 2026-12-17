# Engagement reel: Shailu & Mahesh Babu

A 30-second vertical (9:16) engagement video for **Shailu (Pandu) & Mahesh Babu**. Engagement: Monday 21 December 2026, 10:00 AM, Nehru Nagar, Kurnool, Andhra Pradesh.

The style copies the reference video `inputs/reference/17892.mp4`:
- tilted/rotating picture entries with an exit whip-zoom and spin
- motion blur, warm bokeh and a pink flower sweeping off the bottom-left corner
- serif letters pop in one by one; script words appear with a left-to-right handwriting wipe
- white bloom transition at 11.45 s

Cuts are at 3.45, 7.45, 11.45, 17.45 and 23.45 s. Total length is 29.75 s. Audio is `ref2_audio.m4a`.

## Files

| Path | What it is |
|---|---|
| `prep.py` | Removes the baked-in text from each picture (clean plate) and saves per-letter masks to `prep.pkl` |
| `render2.py` | Renders the video from `prep.pkl` |
| `render_v1.py` | Older first version, kept for reference |
| `inputs/pictures/` | The 6 Gemini pictures used now (bride, groom, ceremony, venue, save-the-date, Ganesha) |
| `inputs/groom/` | New face-consistent groom pictures made in Gemini, plus his real photo and character sheet |
| `inputs/reference/17892.mp4` | Reference video to match |
| `output/Shailu-Mahesh-Engagement-v2-1080p.mp4` | Latest delivered video (1080×1920) |

## Run

Needs Python 3, OpenCV, NumPy, Pillow and ffmpeg.

```
python3 prep.py
RES=1080x1920 python3 render2.py output/out.mp4
```

For 4K use `RES=2160x3840`. The pictures are only about 756×1344, so they need upscaling or higher-resolution versions first.

## Still to do

- 4K version once higher-resolution pictures are available.
- Possibly use the new groom pictures in `inputs/groom/` (ring, walk-in, close-up) in the reel.
- Bride pictures with a consistent face (needs a clear photo of Shailu for a face-lock prompt).
- Possibly a Telugu version of the text.
- The text positions in `prep.py` (`LINES`) are measured on the current 6 pictures. New pictures need new positions.

## Face-lock prompt for the groom (Gemini)

Upload `inputs/groom/photo-original.jpg` (and `character-sheet.png`) with every prompt, then change only the last paragraph.

```
Reference: the attached photos are the groom, Mahesh. Keep his face 100% identical in features. Do not slim or change age.

Face details to keep exactly:
- South Indian man, around 30
- Bright, fair, glowing skin, a few shades lighter than in the reference photo, clean even complexion, soft healthy glow, no dark patches or shadows under the eyes
- Oval-to-square face, full cheeks, strong rounded jaw
- Thick black hair, short on the sides, volume on top, combed up and slightly to his left, natural hairline
- Thick straight black eyebrows, close to the eyes
- Dark brown almond eyes, slightly heavy lids, calm steady look
- Broad nose with rounded tip
- Full lips, lower lip fuller, natural colour
- Full black beard, neatly trimmed: connected moustache, thicker goatee on the chin, beard follows the jawline
- Ears slightly visible, close to the head
Bright, soft, front-facing lighting on the face, slight skin glow, high-key wedding-photo look. Keep the same eyes, nose, lips, beard and hair exactly as in the reference. Photorealistic, natural skin texture, no cartoon.

Vertical 9:16 frame. <scene: clothes, place, pose>
```
