# GTA 6 Shorts pipeline

1. Research a topic that went viral in the last ~3 days (news sites, X trending, viralgta6.com). Verify facts in 2+ sources.
2. Script ~30-40 s, English, hook in first sentence, US audience. Save as vo.txt.
3. ElevenLabs TTS with timestamps: voice Brian `nPczCjzI2devNBz1zQrb`, model `eleven_multilingual_v2`,
   settings stability 0.4 / similarity 0.8 / style 0.35, endpoint `/v1/text-to-speech/{voice}/with-timestamps`.
   Convert char alignment to word list JSON [{w,s,e}].
4. Footage: OpenClip `search_footage_library` (prefer without_facecam), `download_footage_moment`, `get_footage_download`.
   Make contact sheets; crop out facecams, other creators' text, profane subtitles (use cx / hf / yoff / fit in compose3.py).
5. Overlay: copy `template/` to a project dir, write spec json (see example_spec.json), `python3 gen2.py spec.json proj/index.html`,
   render `npx --yes hyperframes@0.9.72 render proj -o ov_<key>.mov --format mov -w 2`.
6. `python3 music.py dark|eerie <sec> music.wav`; `python3 sfx.py <sec> sfx.wav --whoosh t,.. --boom t,..`.
7. Add the shot list to compose3.py SHOTS/DUR/VO/MUSIC/SFX (paths), run `python3 compose3.py <key>`; check frames.
8. Commit to videos/YYYY-MM-DD-slug.mp4, push, use raw.githubusercontent URL in Metricool createScheduledPost
   (blogId 8303484, youtube short, public, GAMING, madeForKids false, Europe/Istanbul).
