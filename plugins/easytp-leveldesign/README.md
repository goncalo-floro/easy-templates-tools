# Level Design for Claude

Looks at a drawing, separates each thing and uses handwritten text as names. Out come a short list and a map.

Ask Claude for it in your own words. Claude writes one short file, the tool makes the whole project, and a test confirms that it works. It is faster than writing everything from scratch, and it uses far less of your usage.

## Install

- **In the Claude app:** open **Plugins**, choose **Add > Add marketplace**, write `goncalo-floro/easy-templates-tools`, and add **Level Design**. The other tools are there too: add only the ones you want.
- **In Claude Code:**

  ```
  /plugin install easytp-leveldesign --marketplace goncalo-floro/easy-templates-tools
  ```

## What it runs

The plugin has one skill, and the whole [tool](https://github.com/goncalo-floro/easytp-leveldesign) in `tool/`, version 0.1.2. Claude runs `tool/leveldesign.mjs` with [Node.js](https://nodejs.org) 20 or newer, on your computer or in Claude's workspace. It reads the file that Claude wrote and your own images and sounds, and writes a new project folder.

It downloads nothing and sends nothing: no usage data, no files and no names. The project it makes is yours. Its own README says what that project needs, such as installing Godot or running `npm install`.

## Problems

Tell us in the [issues](https://github.com/goncalo-floro/easytp-leveldesign/issues).

## License

MIT. Made by [goncalo-floro](https://github.com/goncalo-floro).
