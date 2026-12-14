# Loaf Achieved!

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/wantakimax6/loaf-achieved-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/wantakimax6/loaf-achieved-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![repo](https://img.shields.io/badge/repo-wantakimax6%2Floaf--achieved--robot-blue)](https://github.com/wantakimax6/loaf-achieved-robot)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Loaf Achieved!** is an entry for the
[make.fun bounty **Loaf Achieved: A Flour-Dusted Robot's First Sourdough**](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
— one picture of a tiny, earnest kitchen robot that has clearly lost a fight
with a bag of flour, proudly hoisting a hilariously lopsided sourdough loaf,
judged pairwise on character charm first, comedic timing second, and visual
clarity always.

![Loaf Achieved!](loaf.png)

The joke reads at a glance: apron and face dusted white, a flour handprint on
the pocket, one big glowing amber eye squinting with pride and rolled up
toward the prize, both arms hoisting a wooden board whose sourdough sags and
drips off the low side like it might slide away. Around it, the evidence and
the warmth: a tipped-over FLOUR bag spilling across the floor, flour
footprints trailing to the robot, a chalkboard announcing **FIRST LOAF! —
day 1 ✓**, morning window, string lights, jam jars, a glowing oven, eggs,
milk, butter, and a rolling pin abandoned in the flour. Steam rises from the
crust as little hearts.

## How it works

- `scene.py` renders the picture deterministically (PIL, 3x supersampling,
  fixed seed) to `loaf.png`, 1024x1024. Re-running it produces a
  byte-identical file.
- `main.py` (Python standard library only) validates `loaf.png` against the
  bounty gate — whole PNG, 1024x1024, under 1 MiB — and writes it atomically
  to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`), then
  re-reads it to prove the bytes on disk match.

Run it locally with:

```sh
python3 scene.py                 # re-render loaf.png (optional)
MAKEFUN_OUTPUT_DIR=out python3 main.py
ls -l out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
