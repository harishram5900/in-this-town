# In This Town

A Claude Code skill that makes vertical 3D **"In This Town"** videos from one idea: a blocky toy town, a voiceover, word-by-word captions and an A or B ending.

![Frames from a video made with this skill](preview.jpg)

Watch the example: [demo.mp4](demo.mp4)

## Install

Open Claude Code (the Code tab in the Claude desktop app) and say:

```
Install this skill for me: github.com/harishram5900/in-this-town. Check what it needs and ask before installing anything.
```

Then start a new session so the skill loads.

Or by hand:

```bash
git clone https://github.com/harishram5900/in-this-town.git ~/.claude/skills/in-this-town
pip install edge-tts
```

## Use

In an empty folder, say:

```
Use the in-this-town skill. Make a video where everyone in town has a crown except me.
```

Claude writes the story, fills in `story.json`, renders `out/in_this_town.mp4` and checks the frames.

## What you need

| Tool | Why |
|---|---|
| Claude Code (needs a Claude plan that includes it) | writes the story and runs the skill |
| Python 3.10+ and `edge-tts` | the voiceover (free online voice service) |
| Node.js 22+ | renders the video (HyperFrames, fetched by `npx` on first use) |
| FFmpeg | joins the voice and the picture |

An internet connection is needed while rendering (voice, fonts and the 3D library).

## What you can change

- Town name, hero shirt colour, the two choices and every line, in `story.json`
- The thing everyone has: `crown`, `tophat`, `shades` or `balloon`
- Seven shots: `town`, `hero`, `folks`, `dog`, `boss`, `glow`, `choice`
- Anything else (new items, characters, shots): ask Claude to edit a copy of `template/scene.html`

Made by [@founderharish](https://www.instagram.com/founderharish/).
