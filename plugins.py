"""Escreve um plugin do Claude por cada ferramenta de tools.json, com ela lá dentro, e a lista deles. Uso: python plugins.py

Corre sozinho sempre que se aceita, atualiza ou tira uma ferramenta. Não mudes plugins/ à mão: muda modelo/.
"""
import json
import os
import re
import shutil
import tempfile

from easy_templates import tools as easytp

HOME = os.path.dirname(os.path.abspath(__file__))
REPO = "goncalo-floro/easy-templates-tools"
FOLDERS = (".claude-plugin", "plugins")
# O que o comando não usa, e os limites do diretório de plugins do Claude: ficheiros até 256 KiB, e 512 ao todo.
OUTSIDE, BIGGEST, MOST = {".git", ".github", ".gitattributes", "demo", "docs", "making", "site", "testes", "tests"}, 256 * 1024, 500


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


def bundle(tool, folder):
    """Copia a versão aceite da ferramenta para dentro do plugin. Devolve o ficheiro do comando."""
    with tempfile.TemporaryDirectory() as temp:
        source = os.path.join(temp, "tool")
        easytp.unpack(easytp.download(f"https://codeload.github.com/{tool['repo']}/zip/{tool['ref']}"), source)
        with open(os.path.join(source, "package.json"), encoding="utf-8-sig") as file:
            command = os.path.normpath(next(iter(json.load(file)["bin"].values())))
        count = 0
        for root, folders, names in os.walk(source):
            if root == source:
                folders[:] = [f for f in folders if f not in OUTSIDE]
            for name in names:
                path = os.path.join(root, name)
                inside = os.path.relpath(path, source)
                if inside in OUTSIDE or name in (".DS_Store", ".gitattributes") or os.path.islink(path) or os.path.getsize(path) > BIGGEST:
                    continue
                with open(path, "rb") as file:
                    data = file.read()
                # Os guias dizem como correr a ferramenta de fora: fica preso a esta versão.
                data = data.replace(f"npx -y github:{tool['repo']}".encode(), f"npx -y github:{tool['repo']}#{tool['ref']}".encode())
                target = os.path.join(folder, inside)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "wb") as file:
                    file.write(data)
                count += 1
        if not os.path.isfile(os.path.join(folder, command)) or count > MOST:
            raise easytp.TemplateError(f"Não dá para fazer o plugin do Claude: {'o comando do package.json não existe' if count <= MOST else f'são {count} ficheiros, e o máximo é {MOST}'}.")
    return command.replace(os.sep, "/")


def build(tools):
    for folder in FOLDERS:
        shutil.rmtree(folder, ignore_errors=True)
    listed = []
    for tool_id, tool in sorted(tools.items()):
        if not tool.get("command"):
            continue  # só se usa com o rato, por isso o Claude não a sabe usar
        name, about, plugin, owner = english(tool["name"], tool_id), english(tool.get("description"), tool_id), f"easytp-{tool_id}", tool["repo"].split("/")[0]
        values = {"id": tool_id, "name": plain(name), "about": plain(about), "repo": tool["repo"], "owner": owner, "plugin": plugin, "list": REPO, "command": bundle(tool, os.path.join("plugins", plugin, "tool")), "version": tool["version"], "when": json.dumps(f"Use when someone wants what this makes, new or changed later: {about}", ensure_ascii=False)}
        for source, target in (("SKILL.md", f"skills/{tool_id}/SKILL.md"), ("README.md", "README.md")):
            with open(os.path.join(HOME, "modelo", source), encoding="utf-8") as file:
                write(os.path.join("plugins", plugin, target), re.sub(r"<<(\w+)>>", lambda m: values[m[1]], file.read()))
        for source, target in (("LICENSE", "LICENSE"), ("icon.png", ".claude-plugin/icon.png")):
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
