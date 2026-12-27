# Platformer for Claude

Make your own platform game and export it to Godot or Pygame, or ready to play in browsers and on phones.

Ask Claude for it in your own words. Claude writes one short file, the tool makes the whole project, and a test confirms that it works. It is faster than writing everything from scratch, and it uses far less of your usage.

## Install

- **In the Claude app:** open **Plugins**, choose **Add > Add marketplace**, write `goncalo-floro/easy-templates-tools`, and add **Platformer**. The other tools are there too: add only the ones you want.
- **In Claude Code:**

  ```
  /plugin install easytp-platformer --marketplace goncalo-floro/easy-templates-tools
  ```

## What it runs

The plugin has one skill and one script, `scripts/easytp.mjs`. When Claude uses it, the script:

1. downloads the [public list of tools](https://github.com/goncalo-floro/easy-templates-tools) from GitHub with git;
2. downloads [the tool](https://github.com/goncalo-floro/easytp-platformer), at the exact commit that was reviewed for the list, and keeps it in `~/.cache/easytp`;
3. runs it on your computer, or in Claude's workspace, to make your project.

New versions of the tool arrive by themselves. It sends nothing: no usage data, no files and no names. It needs [Node.js](https://nodejs.org) 20 or newer and git.

## License

The plugin has the MIT license. The tool is made by [goncalo-floro](https://github.com/goncalo-floro) and has its own.
