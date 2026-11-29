# THE WORLD TODAY — Sunday, 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/slarkand/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/slarkand/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page newspaper front page summing up the world's news of
Sunday, 29 November 2026, in a single 1024×1024 image. Entry for the
[make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
competition.

## The front page

**Lead story — Summit in Alaska.** Trump and Putin meet in Anchorage
at 11:30 local time, the first face-to-face talks of the year, with
Ukraine, energy and Arctic security on the table.

**Spain votes.** A snap general election: the PP leads the polls, but
Vox could enter government for the first time.

**Israel.** Netanyahu offers Gadi Eisenkot the first turn as premier in
a unity government deal.

**Earthquake.** A magnitude 5.0 quake strikes off Manhattan Beach, Los
Angeles, at 09:30 local time. No injuries reported.

**Formula 1.** George Russell takes pole position for the Qatar Grand
Prix, ahead of champion Kimi Antonelli.

**Energy.** OPEC+ meets to set 2027 output policy as Brent crude trades
near $95.44 a barrel.

**Also:** AI labs rumoured to be sitting on crypto "bombshells"
(The Guardian).

## How it works

`main.py` draws the whole front page with Pillow — masthead, headlines,
standfirst, grid stories, and every illustration (Alaska ranges with
the US and Russian flags, ballot box, parliament columns, seismograph,
chequered flag, oil derrick). No photographs, no network, no
randomness: two runs write byte-identical output.

```sh
pip install Pillow
python3 main.py        # writes /output/entry.png (1024x1024, < 1 MiB)
```

Verified: two consecutive runs produce byte-identical output
(1024×1024 PNG, 112,170 bytes).

Sources: CFR Daily News Brief, EU Reports, Xinhua, KTLA / AP,
BBC Sport, Reuters, The Guardian.

## License

MIT — see [LICENSE](LICENSE).
