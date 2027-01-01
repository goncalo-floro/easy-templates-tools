"""Escreve um plugin do Claude por cada ferramenta de tools.json, com ela lá dentro, e a lista deles. Uso: python plugins.py

Em directory/ fica uma versão só de texto, para o diretório público do Claude, que não aceita código: o Claude escreve o ficheiro e a pessoa abre-o
no site da ferramenta. Uma ferramenta que se usa de outra maneira tem os seus textos em modelo/texto/<id>/. Das outras, só a têm as ferramentas com um FORMAT.md, que explica o ficheiro, e com o endereço do site em "homepage" no package.json.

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
FROZEN = os.path.join(HOME, "modelo", "publicado")
FOLDERS = (".claude-plugin", "plugins", "directory")
# O que o comando não usa, e os limites do diretório de plugins do Claude: ficheiros até 256 KiB, e 512 ao todo.
OUTSIDE, BIGGEST, MOST = {".git", ".github", ".gitattributes", "demo", "docs", "making", "site", "testes", "tests"}, 256 * 1024, 500


def english(value, usual=""):
    value = value.get("en") or next(iter(value.values()), "") if isinstance(value, dict) else value
    return " ".join(str(value or usual).split())[:300]


def plain(text):
    """O texto é de quem fez a ferramenta: entra sem formatação, links nem HTML."""
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", text)


# Sobe um de cada vez que mudas modelo/texto ou o que aqui se faz ao guia. Nunca desce: o diretório pede um número maior sempre que o conteúdo muda.
TEXT = 5
TEXTS = {"platformer": 5, "sites": 5, "tests": 5}  # as que já mudaram mais vezes do que as outras


def numbered(version, tool_id=""):
    """A versão no diretório: a da ferramenta, com TEXT no fim. 0.9.0 dá 0.9.1, e 0.9.1 dá 0.9.101, por isso sobe sempre com qualquer das duas."""
    first, second, third = (re.findall(r"\d+", version) + ["0", "0", "0"])[:3]
    return f"{first}.{second}.{int(third) * 100 + TEXTS.get(tool_id, TEXT)}"


def imageless(text):
    """Tira do guia os parágrafos que dão o nome de um ficheiro de imagem: com eles, o diretório do Claude recusa o ícone. No site, a pessoa junta as imagens na mesma."""
    image = re.compile(r"\.(png|jpe?g|webp|gif|svg|ico|avif|bmp)\b", re.I)
    parts = ["\n".join(line for line in part.split("\n") if not image.search(line)) if part.startswith("|") else part for part in text.strip().split("\n\n")]  # de uma tabela sai só a linha
    parts = [part for part in parts if not image.search(part)]
    return "\n\n".join(part for i, part in enumerate(parts) if not (part.startswith("## ") and "\n" not in part and (i + 1 == len(parts) or parts[i + 1].startswith("## ")))) + "\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


def bundle(tool, folder):
    """Copia a versão aceite da ferramenta para dentro do plugin. Devolve o ficheiro do comando, o endereço do site e o guia do ficheiro, se os houver."""
    with tempfile.TemporaryDirectory() as temp:
        source = os.path.join(temp, "tool")
        easytp.unpack(easytp.download(f"https://codeload.github.com/{tool['repo']}/zip/{tool['ref']}"), source)
        with open(os.path.join(source, "package.json"), encoding="utf-8-sig") as file:
            package = json.load(file)
        command, site, guide = os.path.normpath(next(iter(package["bin"].values()))), str(package.get("homepage") or ""), ""
        if re.fullmatch(r"https://[\w./-]+", site) and os.path.isfile(os.path.join(source, "FORMAT.md")):
            with open(os.path.join(source, "FORMAT.md"), encoding="utf-8-sig") as file:
                guide = file.read()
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
    return command.replace(os.sep, "/"), site if re.fullmatch(r"https://[\w./-]+", site) else "", guide


def build(tools):
    for folder in FOLDERS:
        shutil.rmtree(folder, ignore_errors=True)
    listed = []
    # A descrição no diretório, com as palavras que as pessoas procuram. O nome não se muda: o diretório recusa um nome ou autor diferente do que já está no ar.
    with open(os.path.join(HOME, "modelo", "texto", "descricoes.json"), encoding="utf-8") as file:
        shown = json.load(file)
    # O nome no diretório, quando não é o da ferramenta. Escolhe-se antes do primeiro envio.
    with open(os.path.join(HOME, "modelo", "texto", "nomes.json"), encoding="utf-8") as file:
        named = json.load(file)
    for tool_id, tool in sorted(tools.items()):
        if not tool.get("command"):
            continue  # só se usa com o rato, por isso o Claude não a sabe usar
        name, about, plugin, owner = english(tool["name"], tool_id), english(tool.get("description"), tool_id), f"easytp-{tool_id}", tool["repo"].split("/")[0]
        command, site, guide = bundle(tool, os.path.join("plugins", plugin, "tool"))
        mine = os.path.join(HOME, "modelo", "texto", tool_id)
        if site and os.path.isfile(os.path.join(mine, "FORMAT.md")):
            with open(os.path.join(mine, "FORMAT.md"), encoding="utf-8") as file:
                guide = file.read()
        values = {"id": tool_id, "name": plain(name), "about": plain(about), "repo": tool["repo"], "owner": owner, "plugin": plugin, "list": REPO, "command": command, "site": site, "version": tool["version"], "when": json.dumps(f"Use when someone wants what this makes, new or changed later: {about}", ensure_ascii=False)}
        for folder, models in (("plugins", "modelo"), ("directory", os.path.join("modelo", "texto"))):
            if folder == "directory" and not guide:
                continue
            target = os.path.join(folder, plugin)
            says = about
            if folder == "directory":
                says, name = shown.get(tool_id, about), named.get(tool_id, name)
                values = {**values, "name": plain(name), "about": plain(says), "when": json.dumps(f"Use when someone wants what this makes, new or changed later: {says}", ensure_ascii=False)}
            for source, path in (("SKILL.md", f"skills/{tool_id}/SKILL.md"), ("README.md", "README.md")):
                special = os.path.join(mine, source)
                with open(special if folder == "directory" and os.path.isfile(special) else os.path.join(HOME, models, source), encoding="utf-8") as file:
                    text = file.read()
                # Uma ferramenta que não funciona com uma descrição em JSON traz os seus próprios passos.
                own = os.path.join("plugins", plugin, "tool", "PLUGIN.md")
                if folder == "plugins" and source == "SKILL.md" and os.path.isfile(own):
                    with open(own, encoding="utf-8-sig") as file:
                        text = text[:text.index("<<about>>")] + "<<about>>\n\n`TOOL` below stands for `node \"${CLAUDE_PLUGIN_ROOT}/tool/<<command>>\"`. It needs Node.js 20 or newer.\n\n" + file.read().replace("<<", "< <")
                write(os.path.join(target, path), re.sub(r"<<(\w+)>>", lambda m: values[m[1]], text))
            for source, path in (("LICENSE", "LICENSE"), ("icon.png", ".claude-plugin/icon.png")):
                os.makedirs(os.path.dirname(os.path.join(target, path)), exist_ok=True)
                shutil.copyfile(os.path.join(HOME, "modelo", source), os.path.join(target, path))
            # A versão é a da ferramenta, para quem a tem saber que há uma nova.
            write(os.path.join(target, ".claude-plugin", "plugin.json"), json.dumps({"name": plugin, "displayName": name, "version": numbered(tool["version"], tool_id) if folder == "directory" else tool["version"], "description": says, "author": {"name": owner, "url": f"https://github.com/{owner}"}, "homepage": f"https://github.com/{tool['repo']}", "repository": f"https://github.com/{REPO}", "license": "MIT", "keywords": ["easy-templates", tool_id]}, ensure_ascii=False, indent=2) + "\n")
        if guide:
            write(os.path.join("directory", plugin, "skills", tool_id, "FORMAT.md"), imageless(guide))
            # O que já está publicado fica com os textos iguais: o diretório recusa sozinho uma versão que os mude, porque têm endereços.
            frozen = os.path.join(FROZEN, tool_id)
            if os.path.isdir(frozen):
                shutil.copytree(frozen, os.path.join("directory", plugin), dirs_exist_ok=True)
        listed.append({"name": plugin, "source": f"./plugins/{plugin}", "description": about})
    first = entrance(tools, shown, named)
    listed = [first, *listed] if first else listed  # a entrada vem primeiro
    write(os.path.join(".claude-plugin", "marketplace.json"), json.dumps({"name": "easy-templates", "description": "Tools that start whole projects from one short file. Add only the ones you want.", "owner": {"name": "Gonçalo Floro"}, "plugins": listed}, ensure_ascii=False, indent=2) + "\n")


# Sobe um de cada vez que mudas modelo/entrada.
ENTRY = 1


def entrance(tools, shown, named):
    """O plugin de entrada: percebe o que a pessoa quer, e traz os guias de todas as ferramentas do dono da lista. Os de outras pessoas ficam de fora, porque os guias são instruções dadas em nome dele."""
    owner, home = REPO.split("/")[0], os.path.join(HOME, "modelo", "entrada")
    mine = [tool_id for tool_id, tool in sorted(tools.items()) if tool["repo"].split("/")[0].lower() == owner.lower() and os.path.isdir(os.path.join("directory", f"easytp-{tool_id}"))]
    if not mine:
        return None

    def read(name):
        with open(os.path.join(home, name), encoding="utf-8") as file:
            return file.read()

    links, cell = json.loads(read("instalar.json")), lambda text: plain(text).replace("|", "\\|")
    name = {t: cell(named.get(t) or english(tools[t]["name"], t)) for t in mine}
    about = {t: cell(shown.get(t) or english(tools[t].get("description"), t)) for t in mine}
    site = {}
    for t in mine:
        with open(os.path.join("directory", f"easytp-{t}", "README.md"), encoding="utf-8") as file:
            site[t] = re.search(r"\[editor\]\((https://[\w./-]+)\)", file.read())
    says = "Say what you want to make: a game, a visual novel, a website, covers or tests. Claude picks the right free tool and writes its file, and you export the whole project."
    # Cada versão de uma ferramenta só sobe, por isso a soma também
    number = sum(int(a) * 10000 + int(b) * 100 + int(c) for a, b, c in ((re.findall(r"\d+", tools[t]["version"]) + ["0"] * 3)[:3] for t in mine))
    for folder in ("plugins", "directory"):
        target = os.path.join(folder, "easytp")
        rows = [(name[t], f"`easytp-{t}`" if folder == "plugins" else f"[{name[t]}]({links[t]})") for t in mine if folder == "plugins" or t in links]
        install = read(f"{folder}.md").replace("<<links>>", "\n".join(f"| {a} | {b} |" for a, b in rows)).strip()
        write(os.path.join(target, "skills", "easy-templates", "SKILL.md"), read("SKILL.md").replace("<<tools>>", "\n".join(f"| `{t}/` | **{name[t]}.** {about[t]} |" for t in mine)).replace("<<install>>", install).strip() + "\n")
        write(os.path.join(target, "README.md"), read("README.md").replace("<<editors>>", "\n".join(f"| {f'[{name[t]}]({site[t][1]})' if site[t] else name[t]} | {about[t]} |" for t in mine)))
        for t in mine:
            source = os.path.join("directory", f"easytp-{t}", "skills", t)
            for file_name in sorted(os.listdir(source)):
                with open(os.path.join(source, file_name), encoding="utf-8") as file:
                    text = file.read()
                if file_name == "SKILL.md":  # sem o cabeçalho, que é o de uma skill à parte
                    file_name, text = "STEPS.md", text.split("\n---\n", 1)[1].lstrip()
                write(os.path.join(target, "skills", "easy-templates", t, file_name), text)
        for source, path in (("LICENSE", "LICENSE"), ("icon.png", ".claude-plugin/icon.png")):
            os.makedirs(os.path.dirname(os.path.join(target, path)), exist_ok=True)
            shutil.copyfile(os.path.join(HOME, "modelo", source), os.path.join(target, path))
        write(os.path.join(target, ".claude-plugin", "plugin.json"), json.dumps({"name": "easytp", "displayName": "Easy Templates", "version": f"1.{len(mine)}.{number + ENTRY}", "description": says, "author": {"name": owner, "url": f"https://github.com/{owner}"}, "homepage": f"https://github.com/{owner}/easy_templates", "repository": f"https://github.com/{REPO}", "license": "MIT", "keywords": ["easy-templates", "game", "website", "visual-novel"]}, ensure_ascii=False, indent=2) + "\n")
    frozen = os.path.join(FROZEN, "easytp")
    if os.path.isdir(frozen):
        shutil.rmtree(os.path.join("directory", "easytp", "skills"))  # uma ferramenta nova só lá entra com um pedido novo
        shutil.copytree(frozen, os.path.join("directory", "easytp"), dirs_exist_ok=True)
    return {"name": "easytp", "source": "./plugins/easytp", "description": says}


if __name__ == "__main__":
    os.chdir(HOME)
    with open("tools.json", encoding="utf-8") as file:
        build(json.load(file))
