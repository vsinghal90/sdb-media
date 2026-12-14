# "India had no mirchi" history reel, v1 (15 Dec 2026), for Tue 15 Dec 19:00 IST
Thread "Build India had no mirchi reel". Same format as "India had no potatoes" (best reach 2,357).
34.0 s, 15 shots. Ancient + voyage beats in old-film sepia (ffmpeg grain); colour at "Today?". All text centred, top 300 px. No logo, no end card, no order line, no SDB dish.
Facts (2+ sources each):
- Chilli is native to the Americas (Mexico / South America); Portuguese brought it to Goa in the 16th century (deccanherald grand-old-red-hot-chilli; onmanorama indian-chillies; thisday.app arrival-of-chilies).
- Before chilli, heat came from black pepper (maricha) and long pepper (pippali) (onmanorama; milaap how-indian-is-curry).
- Hindi "mirch" descends from Sanskrit marica, black pepper (Wiktionary via search; Collectanea Philologica 2025 on Greek maris).
- Black pepper grows mainly in the Western Ghats; chilli grows almost anywhere, spread across India (Marathas north) (deccanherald; dawn bhut jolokia).
- India is the world's largest chilli producer, ~40-43% (ICAR Indian Horticulture; ANGRAU outlook 2022).
Not claimed: an exact year of arrival.
Voice: Gnani Shivani (Curvet, free) via cut/take.py; tighten.py (atempo 1.1); ASR (Gemini) clean on every chosen take.
Music: A P16 sarod-flute raga (picked), B P13, C P15, D P17 (Pixabay licence, no Content ID).
Shots: AI Horde Z-Image-Turbo (free) stills src/horde/*.png (prompts.tsv); tadka clip = clip library C007 (Google Flow, sparkle removed with delogo). AI label ON.
Build: python3 cut/tighten.py; OD=build/seg python3 cut/prep_clips.py 720; python3 mix.py; VER=v1 python3 build.py <out.html>; OD=b1080 python3 cut/prep_clips.py 1080; node render_overlay.js <html> ov; python3 final_mirchi.py ov (then re-encode crf 20 maxrate 9M).
Review: critic_v1_151226.md.
