# Backlot pixel-patch tools

Used to rewrite text inside screenshots (and, next, videos) without re-recording.
Run from a copy of this folder next to a clone of the main branch (SRC in run_all.py).

- run_all.py: per-file config (column pushes, chips, selector), regenerates PNGs into out/
- post.py: warning tint and date recolour for urgent rows (run once per regenerated PNG)
- build_all.sh: regenerate all 20 images, then post.py
- scan.py / vscan.py: OCR leftover scan. inv.py: counts distinct frames per video
- video-ocr-inventory.txt: tokens still to change in sampled video frames (every ~1.4 s)

Needs: tesseract, Manrope in ~/.fonts, Chrome + Playwright for page checks.
Rules: ES/FR/DE/UK/EN codes become country or language names, "(Nd)" becomes "(Nd left)", rows within 7 days take the Warning tint.
