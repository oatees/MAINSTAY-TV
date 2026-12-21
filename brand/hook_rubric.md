# Hook rubric — MainStay TV

Date: 2026-12-20 · Status: **Partial v1** — no API key (`tools/.env` missing) and
source videos have captions disabled, so this was built from local research:
`research/*/notes.md`, `research/ideas_table.md`, `research/lessons_proposed.md`,
existing shorts in `scripts/`. Refresh with
`python tools/yt.py channel <channel> --days 180 --json` once a key exists.

Sources: Jollof (2.3x outlier, tBSL3i7DSmI) · Ex Ya Moeketsi (64K, I8GjC-phc5U) ·
2017 (38K, TYzS7dYQzxo) · PVT (30K, t3r9UH5wy5o) · 4Sho (kOcDw_soA4w) ·
GIMBA (Lmv6iRh-LUc) · ARA AFRICA batch (7H8D69ur6zg, 8PCruxdKVbw, MpjVgZt7EvU,
hAtj86ln-YY) · W51 Top-3 batch (bSFHXYu2Rnk, 31NhhaS12DU, cxVWKLM7QjA).

## The rules

1. **First line names a tension the viewer already feels** — no greeting, no
   "in this video". Example: "Five hundred and sixty-three subscribers. A drone.
   A fisheye." — `scripts/gimba_short.md` (GIMBA, Lmv6iRh-LUc).
2. **Don't give away the answer in the hook.** Example: Crash Out Like Ye opens
   on a dark corridor and a red title — "who is coming through the hallway?" —
   before the bright street reveal (bSFHXYu2Rnk notes).
3. **Say it the way the creator talks**: plain words, no hype, no AI tells.
   Example: "Go watch GIMBA. Then go find one more like it." —
   `scripts/gimba_short.md`; voice per `brand/about_me/voice.md`.
4. **Title, thumbnail and hook each add something; never repeat each other word
   for word.** Example: title "2017" vs first line "This not 217" — the denial
   adds a second beat instead of repeating the title (TYzS7dYQzxo).
5. **A visual change within the first 2 s; the hook is readable as on-screen
   text.** Example: GIMBA drone to fisheye face at 0:02, artist names on screen
   by 0:06 (Lmv6iRh-LUc).
6. **Under ~15 s / ~40 words to the open question.** Example: PVT — "Oh, my bad"
   at 2.6 s, "PVT" title slam at 0:09 (t3r9UH5wy5o).
7. **Then-vs-now in the first ~12 s**: paint how it was, then the turn — without
   spoiling the answer. Example: Crash Out Like Ye: dark corridor, then bright
   street performance (bSFHXYu2Rnk).
8. **Open question early, paid off late.** Example: same video — hallway question
   at 0:00, answered by the rooftop/artist reveal at 0:04–0:24 (bSFHXYu2Rnk).
9. **Place is the hook**: no title card needed when the location says "this is
   real". Example: Ex Ya Moeketsi opens on a dusk township street, red cup,
   LACOSTE chain — "the location is the hook" (I8GjC-phc5U notes).
10. **Title-as-gossip / title-as-denial**: the packaging asks a question the video
    never says out loud. Example: "Ex Ya Moeketsi" -> "who is Moeketsi's ex?"
    (I8GjC-phc5U); "2017" -> "This not 217" (TYzS7dYQzxo).
11. **Number-first when the number is the story.** Example: "Five hundred and
    sixty-three subscribers..." with the proof held on screen —
    `scripts/gimba_short.md`.
12. **One mystery device makes the viewer ask what's hidden.** Example: PVT's
    white redaction bar — a privacy read before the title lands (t3r9UH5wy5o).
13. **Faces buy attention before the title; name the song inside 4 s.** Example:
    4Sho — kitchen frame, extreme close-up laughing at 0:02, title card at 0:04
    (kOcDw_soA4w).
14. **One frame promises the cast**: every artist name on screen in the first
    five seconds. Example: Jollof title card — four artists, one frame, before any
    performance (tBSL3i7DSmI).
15. **One nameable prop can carry the whole hook.** Example: Kalahari Freestyle's
    CRT TV standing in the field (hAtj86ln-YY; lessons 2026-12-13).
16. **Hide the performance to make a lyric video feel like a short film.**
    Example: Not Real — no face for the first twenty seconds (7H8D69ur6zg;
    ARA-SPOTLIGHT-001 breakdown).
17. **Scale contrast reads instantly at thumbnail size**: small figure, huge
    backdrop. Example: Deep In My Heart — lone performer against a large urban
    building (cxVWKLM7QjA).
18. **Light/grade change = mood change viewers can see without sound.** Example:
    Mosetsana — golden-hour title, then the grade drops to blue (MpjVgZt7EvU).
19. **A repeated spoken anchor beats lyric density in short-form.** Example: PVT
    — "Oh, my bad" at 2.6 s, repeated through the clip (t3r9UH5wy5o; lessons
    2026-12-01).
20. **Match cut rate and hook pace to the track's energy**: moody ~2.5 cuts/10s,
    social-paced ~5, street/energetic ~8. Example: Ex Ya Moeketsi at ~8.3
    cuts/10s vs 2017 at ~2.5 (lessons 2026-12-01).

## How to use

- New topic: write 8-10 hooks across different patterns, grade each 1-10
  against these rules, recommend the top 2.
- Check every hook against the title and thumbnail planned for that video
  before it goes into a script.
- Grade the creator's hook: score, plain-words misses, 3 better versions that
  keep their own words as the baseline.
