---
name: in-this-town
description: Make a vertical 3D "In This Town" video (blocky toy town, voiceover, word-by-word captions, A/B ending) from one idea. Use when the user asks for an "In This Town" video or says "make a town video".
---

# In This Town video maker

The user gives one idea ("everyone has a crown except me"). You write the story, fill in `story.json`, run `make.py`, look at the result and send them the MP4. Everything is free: code draws the 3D town (Three.js), a free text-to-speech voice reads it, HyperFrames renders it.

## 1. Check the tools once
Needs Python 3.10+, Node.js 22+, FFmpeg and `pip install edge-tts`. If something is missing, say what it is and how big, and ask before installing. The first render downloads HyperFrames through npx; ask before that too. An internet connection is needed (voice, fonts, 3D library).

## 2. Write the story
- 6 or 7 short lines, about 20 seconds in total. Line 1 states the rule of the town: "In this town, everyone ...". Line 2 makes the hero the exception.
- Raise the stakes each line, then give the hero a turn, and end on a question with two choices.
- Original story only. Do not copy another creator's lines or characters. Nothing cruel about real people or looks.

## 3. Fill in story.json
Copy `story.json` from this skill folder into the user's folder and edit it:
- `town`: sign text, 1-3 words
- `accessory`: what everyone has: `crown`, `tophat`, `shades` or `balloon`
- `heroShirt`: hex colour
- `choices`: two labels of at most 8 characters for the A and B cards
- `lines`: each has `shot` and `text`. Shots: `town` (flyover with the sign), `hero` (close on the hero), `folks` (townsfolk showing off), `dog` (the dog has it too), `boss` (a giant rival), `glow` (the hero gets it, confetti), `choice` (A/B cards, use last)
- optional `voice` (any edge-tts voice) and `music` (path to a track the user has the right to use)

Something the template cannot do (a new accessory, character or shot)? Edit a copy of `template/scene.html`: add the object in code and a new branch in `renderAt`. Never use `Math.random` or timers there: every frame must depend only on the time `t`.

## 4. Render
```
python "<this skill folder>/make.py" story.json out
```
The video is `out/in_this_town.mp4` (1080x1920). It takes a few minutes.

## 5. Check before handing it over
Pull a frame from the middle of every line with FFmpeg and look: is the hero visible, are captions readable, does the sign spell correctly? Fix `story.json` and run again if not. Then give the user the file and a one-line caption ending with the A/B question. Trending sounds are added inside the posting app.
