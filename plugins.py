"""Escreve um plugin do Claude por cada ferramenta de tools.json, e a lista deles. Uso: python plugins.py

Corre sozinho sempre que se aceita, atualiza ou tira uma ferramenta. Não mudes plugins/ à mão: muda modelo/.
"""
import json
import os
import re
import shutil

HOME = os.path.dirname(os.path.abspath(__file__))
REPO = "goncalo-floro/easy-templates-tools"
FOLDERS = (".claude-plugin", "plugins")


def english(value, usual=""):
    value = value.get("en") or next(iter(value.values()), "") if isinstance(value, dict) else value
    return " ".join(str(value or usual).split())[:300]


def plain(text):
    """O texto é de quem fez a ferramenta: entra sem formatação, links nem HTML."""
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", text)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


def build(tools):
    for folder in FOLDERS:
        shutil.rmtree(folder, ignore_errors=True)
    listed = []
    for tool_id, tool in sorted(tools.items()):
        if not tool.get("command"):
            continue  # só se usa com o rato, por isso o Claude não a sabe usar
        name, about, plugin, owner = english(tool["name"], tool_id), english(tool.get("description"), tool_id), f"easytp-{tool_id}", tool["repo"].split("/")[0]
        values = {"id": tool_id, "name": plain(name), "about": plain(about), "repo": tool["repo"], "owner": owner, "plugin": plugin, "list": REPO, "when": json.dumps(f"Use when someone wants what this makes, new or changed later: {about}", ensure_ascii=False)}
        for source, target in (("SKILL.md", f"skills/{tool_id}/SKILL.md"), ("README.md", "README.md")):
            with open(os.path.join(HOME, "modelo", source), encoding="utf-8") as file:
                write(os.path.join("plugins", plugin, target), re.sub(r"<<(\w+)>>", lambda m: values[m[1]], file.read()))
        for source, target in (("easytp.mjs", "scripts/easytp.mjs"), ("LICENSE", "LICENSE"), ("icon.png", ".claude-plugin/icon.png")):
            os.makedirs(os.path.dirname(os.path.join("plugins", plugin, target)), exist_ok=True)
            shutil.copyfile(os.path.join(HOME, "modelo", source), os.path.join("plugins", plugin, target))
        # A versão é a da ferramenta, para quem a tem saber que há uma nova.
        write(os.path.join("plugins", plugin, ".claude-plugin", "plugin.json"), json.dumps({"name": plugin, "displayName": name, "version": tool["version"], "description": about, "author": {"name": owner, "url": f"https://github.com/{owner}"}, "homepage": f"https://github.com/{tool['repo']}", "repository": f"https://github.com/{REPO}", "license": "MIT", "keywords": ["easy-templates", tool_id]}, ensure_ascii=False, indent=2) + "\n")
        listed.append({"name": plugin, "source": f"./plugins/{plugin}", "description": about})
    write(os.path.join(".claude-plugin", "marketplace.json"), json.dumps({"name": "easy-templates", "description": "Tools that start whole projects from one short file. Add only the ones you want.", "owner": {"name": "Gonçalo Floro"}, "plugins": listed}, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    os.chdir(HOME)
    with open("tools.json", encoding="utf-8") as file:
        build(json.load(file))
