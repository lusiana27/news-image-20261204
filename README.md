# The World in One Page — 4 December 2026

[![Make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/lusiana27/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/lusiana27/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One image summing up Friday 4 December 2026's world news — entry for
[news-image-20261204](https://make.fun/bounty/news-image-20261204) ($100, top 50).

## The image

`main.py` (Python 3, **stdlib only** — no PIL, no numpy, no external fonts,
no network) draws a single 1024×1024 poster and writes it to
`/output/entry.png`:

- **Masthead** — "THE WORLD IN ONE PAGE", Friday 4 December 2026, plus a
  per-region story count bar (Europe 16, Middle East 4, Americas 8, Asia 7,
  Africa 3, Oceania 1, Space 2, Global 9 — 50 total).
- **UTC timeline** — 00:30 Sarov fire, 06:29 Gonzalez lands, 09:30 RBI hike /
  EU asylum cut, 12:00 Huang hearing, 15:30 US jobs wait / Kospi −5%,
  19:00 Gaza force announcement.
- **4 hero cards** — Houthi strike kills Syria navy chief; Kremlin reads out
  a fake Macron call; Gonzalez returns to Venezuela; Huang grilled in Senate.
- **12 small cards** — stories 2, 3, 4, 7, 8, 9, 14, 15, 22, 30, 31, 33.
- **Numbered world map** — 25 stories pinned, with a graticule and an orbit
  note for the two Gaia space stories (#47, #48).
- **The rest of the day** — the remaining 34 stories as numbered one-line
  briefs, each with its source.
- **Date check footer** — four items deliberately left out because they are
  NOT 4 December news (US jobs report due 5 Dec; Serbia election 27 Dec;
  Syed Mushtaq Ali final 6 Dec; Gaza deployment within 60 days).

## Run

```sh
python3 -S main.py        # writes /output/entry.png (1024x1024, ~43 KB)
```

Deterministic: two runs produce byte-identical PNGs (same SHA-256).
The program draws its own 5×7 bitmap font, so it needs no font files and
no network at runtime.

## The 50 stories (all 4 December 2026, each with its source)

| # | Story | Source |
|---|-------|--------|
| 1 | Houthi strike kills Syria navy chief | AP |
| 2 | Bessent hails Iran sanctions drive | Just Security |
| 3 | Iran hosts Eurasian summit | Just Security |
| 4 | 500 troops for Gaza in 60 days | Al Jazeera |
| 5 | Iran hackers stole US inmate data | Reuters |
| 6 | Kremlin reads out fake Macron call | AP |
| 7 | Lavrov: Macron call tape is real | Reuters |
| 8 | 8 killed in Russian strikes on Kyiv | Paris Times |
| 9 | Drone hits German embassy in Kyiv | Euronews |
| 10 | France and UK push on shadow fleet | Paris Times |
| 11 | 3 Britons charged over arms plant plot | Just Security |
| 12 | 5 dead in fire at Sarov nuclear centre | BBC |
| 13 | Paris seeks freedom for 16,000 civilians | Paris Times |
| 14 | EU cuts asylum pledges to 30,000 | Euronews |
| 15 | Vucic party boycotts Serbia vote | Euronews |
| 16 | Rubio: Russia 'not serious' on peace | WSJ |
| 17 | Manchester arena evacuated in CS scare | BBC |
| 18 | US 'concerned' over BBC fee plan | BBC |
| 19 | Estonia to bar Russian property buyers | Iqmia |
| 20 | Kyiv opera bassist killed in strike | All Voices |
| 21 | Gonzalez returns to Venezuela | BBC |
| 22 | Trump signs permitting overhaul | All Voices |
| 23 | Trump denies plan to replace Hegseth | Iqmia |
| 24 | NYC to ban fast e-bikes | BBC |
| 25 | Carney drops 2030 climate target | BBC |
| 26 | Huang grilled over chip smuggling | BBC |
| 27 | Tech giants warn AI threatens codes | Stockbiz |
| 28 | OpenAI misses Q4 revenue targets | WSJ |
| 29 | Anthropic joins Nasdaq-100 | Morningstar |
| 30 | Bitcoin sinks to 2-year low | Reuters |
| 31 | Asian stocks whipsaw: Kospi −5% | Reuters |
| 32 | Oil falls: Brent $92, WTI $83.50 | Reuters |
| 33 | India's RBI hikes 50 bps to 6% | CoinEdition |
| 34 | Gold down to $3,647; silver −5.4% | NordFX |
| 35 | Fed hike of 25 bps fully priced | NordFX |
| 36 | Joshua Wong appeals 10-year term | Paris Times |
| 37 | Myanmar strike kills 23 at wedding | Paris Times |
| 38 | Abby Choi killer convicted | BBC |
| 39 | India A Women thrash England A | Daily Dose |
| 40 | Scorchers win WBBL in Super Over | Daily Dose |
| 41 | Andhra reach maiden SMAT final | Cricbuzz |
| 42 | Tiger Woods returns at Hero | Iqmia |
| 43 | Thailand beat Maldives by 6 wickets | Sports Now |
| 44 | 200+ migrants missing off Senegal | Paris Times |
| 45 | TikTok pulls migration content | Reuters |
| 46 | Young Africans staying home | Iqmia |
| 47 | Gaia maps the Milky Way in detail | BBC |
| 48 | Gaia finds 23 dormant black holes | Iqmia |
| 49 | EU heat cost $112bn, double last year | Iqmia |
| 50 | Billionaires hit record high | BBC |

## How it was built

Written from scratch in one recorded session: the PNG engine (bitmap font,
CRC-32, zlib) first, then the 50-story dataset gathered from live web
research on 4 December 2026, then the layout (masthead, timeline, heroes,
cards, map, briefs, date check). Two visual review passes fixed a stamp
drawn at absolute coordinates, a timeline label overlapping the first slot,
and an unreadable pin cluster on the map. Final render verified locally:
1024×1024, 43,098 bytes, byte-identical across runs.
