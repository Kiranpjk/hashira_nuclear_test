# Engagement invite website: Shailu & Mahesh Babu

Engagement invitation website for **Shailu (Pandu)** and **Mahesh Babu (Mahesh)**.

- Monday 21 December 2026, 10:00 AM onwards
- Nehru Nagar, Kurnool, Andhra Pradesh. Map: https://www.google.com/maps/search/?api=1&query=15.7890412,78.067872
- Bride: D/o Sri Chakali Krishnudu & Smt. Chakali Krishnaveni, Mandala Gotram
- Groom: S/o Sri Paibogula Maddilety & Smt. Paibogula Madhavi, Tellakula Gotram
- Blessing: Sri Maddileti Lakshmi Narasimha Swamy

Live (served from the `gh-pages` branch):
- v1: https://kiranpjk.github.io/hashira_nuclear_test/v1.html
- v2: https://kiranpjk.github.io/hashira_nuclear_test/v2.html

**Branches:** `website` is the source, `gh-pages` is what is live, and `video` is the separate engagement reel.

## Versions

- **v1:** the original look, with tap to move on.
- **v2:** a hands-free tour that scrolls by itself. The screen stays awake, and the ⏸/▶ button pauses like a video. Taps don't stop it. Swipes pause it for 1.5 s and then it carries on. Every tap on the bless button adds more petals.
- Both pages switch between English and Telugu on the same page (`?lang=en` / `?lang=te`).

## Edit and build

All text, names, dates and the map link are in `build/build.py` (`CONFIG`, `TEXT`, `MAPS`). The page layout is in `build/template.html`.

```
python3 build/build.py        # writes index.html, v1.html, v2.html next to build/
python3 -m http.server 8765   # preview at http://localhost:8765/v2.html
```

To deploy, copy everything except `photos/` onto the `gh-pages` branch and push.

## Kids section

- Left: baby Shailu, `img/kid-right.webp` (from `photos/kids/shailu-baby-sitting.png`).
- Right: little Mahesh, `img/kid-groom.webp`. It is his real face from `photos/kids/mahesh-family-photo.jpg`, placed on the Gemini sitting body.
- Position and size are set in `build/template.html` on the `<img class="kidimg">` tags (`--x --y --w --h`, 480-unit stage).

## Still to do

- Replace little Mahesh with a Gemini version that blends his real face naturally. Upload `photos/kids/mahesh-real-face-sitting.png` and the family photo to Gemini and ask it to blend the face, keep it identical, and use his own short hair.
- A native speaker should check the Telugu text.
- Optional: rename the repo to `engagement-invitation`. The links change after a rename.
- `photos/` holds the source photos for the kids' pictures. It is not needed on the live site.
