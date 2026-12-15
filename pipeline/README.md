# Pakistan Diary video pipeline (templates from the Reko Diq report, 8 Dec 2026)

- web/overlay.html + ov.py: HTML overlays rendered to transparent PNGs with Playwright (lower thirds, stat panels, quote cards, kickers, photo cards). ui.css/ui.js: brand styles. Fonts are NOT stored here: download Jameel Noori Nastaleeq (urdufonts.net) as web/fonts/jameel.woff2 and Inter Bold as web/fonts/inter-bold.woff2.
- build.py: builds segments from clips/stills + overlays with ffmpeg (still Ken Burns: scale=w='1920*(1+0.03*t/{d})':h=-2:eval=frame,crop=1920:1080).
- final.sh: final mix, voice-over + music sidechain-ducked, SFX, logo bug.
- reels.py: 9:16 reels cut from the report (blurred background, 16:9 video at y=880, headline bars top, captions bottom, green end card; concat needs setsar=1).
- wm.png: centre watermark at 17% opacity (anti-theft). logo_bug.png: corner logo.
- Style: Urdu text in Jameel Noori Nastaleeq, Western digits (1, 2, 34), Al Jazeera-style pacing, real photos for named people (credit source, e.g. PTV), no AI images of real people, claims attributed with the other side's denial.
- Voice: ElevenLabs Saira (hA0RyxVmITMttngSpcOF), eleven_v4 with [pause]/[serious] tags. Music: eleven_music_v2_5. The workspace cannot download ElevenLabs files: the user attaches the generated mp3s.
- 3D (three.js) scenes are too slow in the cloud (~1 hour). Prefer real footage (Envato, PTV, company media) and photos.
- Full reports over 100 MB: re-encode (libx264 -preset veryfast -crf 24 -maxrate 4M) before pushing.

- 9:16 REELS (15 Dec, Hayat: reels only, 4 a day): engine.py with "vertical": true in spec.json renders 1080x1920 natively (style_v.css overrides: text block at the bottom, photo fills the frame, credit top-left, watermark at 30% height, end card made vertical automatically). Keep each reel 30-50 s, 4-6 scenes, hook in the first scene.
