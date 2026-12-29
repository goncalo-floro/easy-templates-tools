# Platformer for Claude

Make your own platform game in 2D or 3D, even from a photo of a drawing, and export it to Godot or Pygame, or ready to play in browsers and on phones.

Ask Claude for it in your own words. Claude writes one short file, the tool makes the whole project, and a test confirms that it works. It is faster than writing everything from scratch, and it uses far less of your usage.

## Install

- **In the Claude app:** open **Plugins**, choose **Add > Add marketplace**, write `goncalo-floro/easy-templates-tools`, and add **Platformer**. The other tools are there too: add only the ones you want.
- **In Claude Code:**

  ```
  /plugin install easytp-platformer --marketplace goncalo-floro/easy-templates-tools
  ```

## What it runs

The plugin has one skill, and the whole [tool](https://github.com/goncalo-floro/easytp-platformer) in `tool/`, version 0.15.0. Claude runs `tool/game.mjs` with [Node.js](https://nodejs.org) 20 or newer, on your computer or in Claude's workspace. It reads the file that Claude wrote and your own images and sounds, and writes a new project folder.

It downloads nothing and sends nothing: no usage data, no files and no names. The project it makes is yours. Its own README says what that project needs, such as installing Godot or running `npm install`.

## Problems

Tell us in the [issues](https://github.com/goncalo-floro/easytp-platformer/issues).

## License

MIT. Made by [goncalo-floro](https://github.com/goncalo-floro).
