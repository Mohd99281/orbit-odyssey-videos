# Quality standard for every Short and Reel (since Dec 17, 2026)

Run `python3 check_short.py video.mp4 sheet.jpg` on the final file. Every line must say PASS, or the reason is written in the delivery message (only a quiz countdown may hold one picture longer). Then look at sheet.jpg. Numbers alone do not make a good video.

## What the data showed (Dec 17, 2026)
- **Viewers leave when the picture stops changing.** Static Shocks (YouTube): a steep fall begins at 4.2 s, where one picture starts and stays 6.7 s; 57% of the opening audience is left at 10 s and 39% at 15 s. Dams: steep fall from 4.0 s, when the voice starts to explain ("A dam holds back a huge lake") over the same picture. No Tilt has no such cliff and keeps 101% at 10 s (replays count) and 73% at 30 s.
- **History about one person in danger holds people**, even with weak pictures: White Death averaged 10.4 s on Facebook (2,187 views) and 11.7 s on Instagram (544 views); biorobots 11.1 s on Instagram (150 views).
- **Visual quizzes hold longest on Instagram:** the country-shapes quiz averaged 18.3 s (1,568 views).
- **Icons and cartoon objects hold worst:** Outlook 3.4 s on Facebook (1,687 views), despite fast cuts. Fast cutting does not replace a person, a place or a danger.
- **Technical faults found:** the four history Shorts made in another app were 576x1024 or 720x1280, at about -30 LUFS (about 16 dB too quiet), with one drawing held 5 to 14 s at the start and one-word captions over the body of the person.

## Rules
1. **Picture:** made at 1080x1920, 30 fps, never upscaled; export H.264 at 8 to 12 Mbps.
2. **Sound:** -14 LUFS, peak under -1 dB; every word clear on a phone speaker. `--master in out` evens the loudness without touching the picture.
3. **Seconds 3 to 8 are the danger zone.** A new place, angle or event by second 2, again by second 4 and by second 7. Never the same framing longer than 3 s in the first 10 s, or 5 s later. A slow zoom on one picture is not a change. No explaining sentence before second 8: show a consequence, not a definition.
4. **Real first:** real footage or photos in at least half of the video when they exist; otherwise depth, light, weather and texture. No clip-art, flat icons, plain gradient rooms or empty lower halves: the subject fills the frame.
5. **Captions:** 2 to 5 words at a time, in one fixed place in the lower middle third, never over a face or the main action, never a whole paragraph box. Labels do not repeat the voice.
6. **One person or one huge thing, in trouble, from frame 1.**
7. **Details:** correct objects (the White Death used no telescopic sight, so never draw one), clean hands and faces, readable signs.
8. **Spelling and wording (required, Mo asked for it on Dec 17, 2026): every video and Short must be free of mistakes.**
   - Before the final render, list every word the viewer will see (captions, labels, numbers, thumbnail, title, description, hashtags, pinned comment) and every spoken line, and proofread them word by word: spelling, grammar, capital letters, punctuation, names, units, dates.
   - American English, the same everywhere (tire, not tyre; color, not colour; "space-age metal" with a hyphen).
   - Captions must match the voice. Transcribe the final file and compare it with the script line by line. Fix anything the listener could hear as another word.
   - Every number is the same in the voice, the captions, the title and the description.
   - Read the Arabic and Spanish subtitles and descriptions again as a native reader would: natural wording, not word-for-word translation.
   - Read the words again on real frames of the final video: nothing cut off, covered or misspelled. One mistake means fix and render again, never deliver.
9. **Make more of what people watch longest and like most (Mo, Dec 17, 2026, evening).** Rank the last 28 days on every platform by average watch time, share watched and likes, only for videos with 100+ views, and choose the style of the next video from the top of that list. Re-rank every day; a style stays only while its numbers hold.
   - Winners on Dec 17: **visual quizzes** (planet quiz 48 s average on YouTube; country shapes 18.4 s and 18 likes on Instagram, 12.2 s on Facebook), **what-if Earth** (No Tilt 45 s, 76% watched, 22 likes, the most on YouTube; Stopped Spinning 36 s), **same start, two choices, who wins** (money Short: 1,549 Instagram views in under 5 hours, 17.5 s of 28 s, lowest skip rate 24%), **one real person in danger** (White Death: 24 reactions, the most on Facebook, 11.1 s). Dams on Facebook: 5,864 views, 12.0 s.
   - Same style means the same kind of promise, pace and play, with a new subject, new design and a new twist. Never a copy of the old video.
10. **Like, plus Subscribe or Follow, inside every video (Mo, Dec 17, 2026).**
   - YouTube: "Hit like, and subscribe". Facebook, Instagram and TikTok: "Hit like, and follow". So make two files of every video: the YouTube file, and a follow file in which the voice, the button and the subtitles say follow. Never post a "subscribe" file on Facebook, Instagram or TikTok.
   - Place it at 60 to 80% of the video, right after a question is opened and before its answer, at most about 2.5 s, with the two buttons being pressed. **Never at the end:** on the planet quiz 51% were still watching at 85%, and the Subscribe end card cut that to 22%.
   - Serious history about real deaths: buttons only, quiet, no cheerful voice line.
   - Save the follow file in this repository as `follow/<YouTube video id or short name>-follow.mp4`, so that the Instagram and TikTok tasks use it.
