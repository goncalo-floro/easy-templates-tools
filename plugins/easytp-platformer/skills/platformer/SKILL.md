---
name: platformer
description: "Use when someone wants what this makes, new or changed later: Make your own platform game and export it to Godot or Pygame, or ready to play in browsers and on phones."
---

# Platformer

Make your own platform game and export it to Godot or Pygame, or ready to play in browsers and on phones.

This tool turns one short JSON file into a complete, tested project. Write only that file, not the project: everything else comes ready.

`TOOL` below stands for `node "${CLAUDE_PLUGIN_ROOT}/scripts/easytp.mjs" platformer`. It needs Node.js 20 or newer, and git.

## Steps

1. `TOOL help` prints the format of the file. Read it once, instead of reading the tool's code.
2. Write the file with only what differs from the example. Use what the person told you. Never invent testimonials, clients, prices or numbers: leave that part out, or ask.
3. `TOOL check <file>` lists every mistake with where it is, and gives warnings. Fix the mistakes, and look at the warnings, because they usually point to a real problem.
4. `TOOL new <file> [folder] --base <base>` makes the project. The help lists the bases. If the person didn't choose one, pick the simplest that does the job and say which.
5. In the new project, read `AGENTS.md`. It says where each thing is and how to test. Run that test.
6. Tell the person how to open it, in one or two sentences.

## Changing it later

Change the JSON file that is inside the project, not the files made from it, and follow `AGENTS.md`. Write code only for what the file can't describe.

## If something fails

- **Can't reach GitHub:** the tool is downloaded from there the first time. Say so.
- **People who prefer the mouse:** the README at https://github.com/goncalo-floro/easytp-platformer links to a visual editor, when the tool has one.
