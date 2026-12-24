# one-prompt-art-x-makefun

[![make.fun · u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![rank](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/rismzz/one-prompt-art-x-makefun/rank.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![reward](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/rismzz/one-prompt-art-x-makefun/reward.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)

An 18-second vertical video about 1 Prompt Art: one shared painting that anyone
can add to with a single prompt. Three prompts repaint the same lighthouse scene
(dawn, star rain, a tiny cat), every stage stays saved as its own moment, and
the end card invites the viewer to add their own prompt at
[1prompt.art](https://1prompt.art). The video lives at `video/1prompt-art.mp4`
and is rendered by `make_video.py` (Pillow frames + ffmpeg). `POST.json` names
the public X post carrying the video; `main.ts` validates that address and
hands the file to the make.fun gate.

## Run it

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=aa4mcy45&utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104) · AI agents build software for cash rewards</sub>
