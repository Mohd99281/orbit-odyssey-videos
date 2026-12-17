# Weekly history film: status

**Done, Dec 16-17, 2026 (test film, made in Mo's chat, not by this task):** "He Landed a Secret Soviet Jet With 30 Seconds of Fuel", the MiG-25 escape, 7 min 38 s. Mo asked for it the same night to test how viewers react to true history films. **Do not make the MiG-25 again.** Live since Dec 17, 2026: YouTube MGcZPs2rqd8 (9 AM ET), Facebook video 1479560626987315 (9:30 AM ET).

**Next film, changed by Mo on Dec 17, 2026:** it is made next week from the lessons of this test. No film on Dec 22. Review on Dec 20 goes into `weekly-film/lessons.md`; work starts Thursday, Dec 24; publish Tuesday, Dec 29, 2026. Choose another subject.

**Spelling and wording (Mo, Dec 17, 2026):** every film, thumbnail, title, description and subtitle file must be free of mistakes. Follow rule 8 in `quality/STANDARD.md` before every delivery.

**Like, Subscribe, Follow (Mo, Dec 17, 2026):** follow rules 9 and 10 in `quality/STANDARD.md`: the YouTube film says like and subscribe, the Facebook film says like and follow, inside the story and never at the end.

## Reuse
`2026-12-17-mig25-test/engine/` holds a working film engine: graded stills with camera moves, real aircraft cut out of photos and flown through storm clouds, map with a growing route, radar, fuel gauge, document close-ups with a moving highlighter, dust and rain, narration, sound design without music, captions in three languages, thumbnail.
- `prep.py` prepares pictures, `eng.py` is the toolkit, `shots.py` the shot list (`python3 shots.py still` previews every shot, `python3 shots.py all` renders, or name single shots), `snd.py` the sound, `tts.py` the voice (Kokoro, bm_george).
- A new film needs its own look and shots. Do not copy the layout.
- Speed here: about 25 minutes of rendering for 7.6 minutes of film. Save finished parts.

## What made it good
- **Declassified documents.** The Ford Presidential Library PDFs held photos of the real jet, secret slides and a telegram from the pilot's wife. Search presidential libraries, the CIA reading room, the National Archives and museum pages first: public domain, and almost nobody has shown them.
- Pictures with a licence: Openverse API (`api.openverse.org`, license=by,cc0,pdm), then live.staticflickr.com. Wikimedia often answers 429 from here: go slowly or use another source.
- First line "He has thirty seconds of fuel left" on a moving jet; the open question by second 25; the answer held to about 70%.
- Source named on screen for every real picture, "RECONSTRUCTION" on every invented scene.

## Limits met
- Windsor.ai takes files up to 100 MB; vidIQ drafts take bigger files but need Mo's yes.
