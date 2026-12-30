"""Trata os pedidos: verifica uma ferramenta nova e, quando o dono manda, põe-na em tools.json.

Nunca corre código da ferramenta. Só lê os ficheiros, com as mesmas regras do Easy Templates.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import plugins
from easy_templates import tools
from easy_templates.cli import COMMANDS
from easy_templates.tree import TemplateError

LIST = "tools.json"
COMPILED = (".exe", ".dll", ".so", ".dylib", ".msi", ".scr", ".bat", ".cmd", ".ps1", ".vbs", ".jar", ".apk")
BOT = "github-actions[bot]"
MARK = re.compile(r"<!-- verificada ([\w.-]+/[\w.-]+) ([0-9a-f]{40}) -->")


def gh(*args, text=None):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, input=text, encoding="utf-8").stdout


def repo_in(body):
    """O repositório escrito no formulário."""
    found = re.search(r"### Repositório\s+(?:https?://(?:www\.)?github\.com/)?([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+?)(?:\.git)?/?\s*(?:\n|$)", body or "")
    if not found:
        raise TemplateError("Não percebi qual é o repositório. Escreve o endereço, por exemplo `https://github.com/ana/easytp-rpg`, e faz um pedido novo. Quem gere a lista também o pode escrever aqui: `/verificar ana/easytp-rpg`.")
    return found[1]


def last_release(repo):
    try:
        return gh("api", f"repos/{repo}/releases/latest", "--jq", ".tag_name").strip()
    except subprocess.CalledProcessError:
        return ""


def last_commit(repo):
    """O commit da última release. Sem releases, o do ramo principal."""
    tag = last_release(repo)
    if tag and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]*", tag):
        raise TemplateError("O nome da última release não serve. Usa só o número, por exemplo `v1.2.0`.")
    try:
        ref = gh("api", f"repos/{repo}/commits/{'refs/tags/' + tag if tag else 'HEAD'}", "--jq", ".sha").strip()
    except subprocess.CalledProcessError:
        raise TemplateError(f"Não encontrei `{repo}`. O repositório existe, é público e já tem ficheiros?") from None
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise TemplateError(f"Não consegui ler `{repo}`.")
    return ref


def has_command(folder):
    """Se se pode usar sem o rato: um programa em Node, no "bin" do package.json. Só essas dão um plugin do Claude."""
    try:
        with open(os.path.join(folder, "package.json"), encoding="utf-8-sig") as file:
            return bool(next(iter(json.load(file)["bin"].values())))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration):
        return False


def check(repo, ref, approved):
    """Confirma que se instala e que cria um projeto com cada base."""
    with tempfile.TemporaryDirectory() as temp:
        folder = os.path.join(temp, "tool")
        tools.unpack(tools.download(f"https://codeload.github.com/{repo}/zip/{ref}"), folder)
        tool = tools.read(folder)
        old = approved.get(tool["id"])
        if tool["id"] in COMMANDS:
            raise TemplateError(f"Uma ferramenta não se pode chamar `{tool['id']}`: já é um comando do Easy Templates.")
        if old and old["repo"].lower() != repo.lower():
            raise TemplateError(f"Já há uma ferramenta `{tool['id']}`, de `{old['repo']}`. Muda o `id` no tool.json.")
        if tool["id"] == "my-tool":
            raise TemplateError("Ainda tem o `id` do modelo. Muda o `id` e o `name` no tool.json.")
        for path, _ in tools._walk(folder):
            if path.lower().endswith(COMPILED):
                raise TemplateError(f"Tem um programa ou script que não é aceite: `{path}`.")
        every = {o["id"]: True for o in tool["options"] if o["type"] == "bool"}
        projects = {}
        for base in tool["bases"]:
            tools.plan(folder, tool, "Teste", base=base)
            projects[base] = tools.plan(folder, tool, "Teste", base=base, options=every)
        with open(os.path.join(folder, "tool.json"), encoding="utf-8-sig") as file:
            raw = json.load(file)
        raw["command"] = has_command(folder)
    return tool, raw, projects


def safe(text):
    """Texto de outra pessoa num comentário: sem menções, links nem formatação."""
    return re.sub(r"([\\`*_{}\[\]<>|#@!~])", r"\\\1", " ".join(str(text).split())).replace("\\@", "@\u200b")


def verify(body, approved):
    repo = repo_in(body)
    ref = last_commit(repo)
    tool, raw, projects = check(repo, ref, approved)
    old = approved.get(tool["id"])
    changes = f"https://github.com/{repo}/compare/{old['ref']}...{ref}" if old else f"https://github.com/{repo}/tree/{ref}"
    bases = ", ".join(f"{safe(name)} ({len(projects[key])} ficheiros)" for key, name in tool["bases"].items())
    return (f"**{safe(tool['name'])}** {safe(tool['version'])} está pronta para ser vista.\n\n"
            f"- O que diz que faz: {safe(plugins.english(raw.get('description')))}\n- Plugin do Claude: {'sim, com essa descrição' if raw['command'] else 'não, só se usa com o rato'}\n"
            f"- Comando: `easytp {tool['id']}`\n- Bases: {bases}\n- Interface própria: {'sim' if tool['ui'] else 'não, usa o formulário da app'}\n"
            f"- {'O que mudou' if old else 'Código'}: [{ref[:7]}]({changes})\n\n"
            f"Quem gere a lista vê o código e responde `/aprovar`. Se mudares alguma coisa entretanto, avisa aqui.\n\n<!-- verificada {repo} {ref} -->")


def entry(repo, ref, tool, raw):
    return {"repo": repo, "ref": ref, "version": tool["version"], "name": raw["name"], "description": raw.get("description", ""), "command": raw["command"],
            "can": raw.get("can", []), "commands": {k: c["about"] for k, c in raw.get("commands", {}).items()}}


def approve_own(repo, owner, approved):
    """Uma ferramenta do próprio dono da lista verifica-se e aceita-se de uma vez."""
    if repo.split("/")[0].lower() != owner.lower():
        raise TemplateError(f"`{repo}` é de outra pessoa. Escreve primeiro `/verificar {repo}`, vê o código, e depois `/aprovar`.")
    ref = last_commit(repo)
    tool, raw, _ = check(repo, ref, approved)
    approved[tool["id"]] = entry(repo, ref, tool, raw)
    return tool["id"], accepted(tool["id"])


def accepted(tool_id):
    return f"Aceite. Já aparece na app e em `easytp tools`, e instala-se com:\n\n```bash\neasytp install {tool_id}\n```"


def approve(comments, approved):
    """Aceita exatamente a versão que foi verificada, e não a que lá estiver agora."""
    marks = [m for c in comments if c["user"]["login"] == BOT for m in MARK.findall(c["body"])]
    if not marks:
        raise TemplateError("Este pedido ainda não passou na verificação. Escreve `/verificar`.")
    repo, ref = marks[-1]
    tool, raw, _ = check(repo, ref, approved)
    approved[tool["id"]] = entry(repo, ref, tool, raw)
    return tool["id"], accepted(tool["id"])


def save(approved, message):
    with open(LIST, "w", encoding="utf-8", newline="\n") as file:
        json.dump(dict(sorted(approved.items())), file, ensure_ascii=False, indent=2)
        file.write("\n")
    plugins.build(approved)
    subprocess.run(["git", "config", "user.name", BOT], check=True)
    subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], check=True)
    there = [f for f in plugins.FOLDERS if os.path.exists(f) or subprocess.run(["git", "ls-files", "--", f], capture_output=True, check=True).stdout]
    subprocess.run(["git", "add", "-A", "-f", "--", LIST, *there], check=True)
    subprocess.run(["git", "commit", "-qm", message], check=True)
    subprocess.run(["git", "pull", "-q", "--rebase"], check=True)  # pode ter havido outra aprovação ao mesmo tempo
    subprocess.run(["git", "push", "-q"], check=True)


def own(owner):
    """As ferramentas do dono da lista, que já lá estão, avançam sozinhas para a última release. As das outras pessoas nunca."""
    with open(LIST, encoding="utf-8") as file:
        approved = json.load(file)
    changed, failed = [], False
    for tool_id, old in list(approved.items()):
        repo = old["repo"]
        if repo.split("/")[0].lower() != owner.lower() or not last_release(repo):
            continue
        try:
            ref = last_commit(repo)
            if ref == old["ref"]:
                continue
            tool, raw, _ = check(repo, ref, approved)
            if tool["id"] != tool_id:
                raise TemplateError(f"O `id` mudou para `{tool['id']}`.")
            if tools.newer(tool["version"], old["version"]):
                approved[tool_id] = entry(repo, ref, tool, raw)
                changed.append(f"{tool_id} {tool['version']}")
        except TemplateError as error:  # uma estragada não impede as outras, e fica a versão que estava
            print(f"{tool_id}: {error}")
            failed = True
    if changed:
        save(approved, "Atualiza " + ", ".join(changed))
    print("\n".join(changed) or "Nada de novo.")
    return failed


def main(event):
    where, number = event["repository"]["full_name"], str(event["issue"]["number"])
    with open(LIST, encoding="utf-8") as file:
        approved = json.load(file)
    comment = event.get("comment")
    order = ["/verificar"]
    if comment:
        if comment["author_association"] != "OWNER":
            return
        order = comment["body"].split()
    close = None
    try:
        if order[0] == "/verificar":
            answer = verify(f"### Repositório\n\n{" ".join(order[1:])}\n" if len(order) > 1 else event["issue"]["body"], approved)
        elif order[0] == "/aprovar" and len(order) > 1:
            tool_id, answer = approve_own(repo_in(f"### Repositório\n\n{" ".join(order[1:])}\n"), where.split("/")[0], approved)
            save(approved, f"Aceita {tool_id}")
            close = "completed"
        elif order[0] == "/aprovar":
            comments = json.loads(gh("api", f"repos/{where}/issues/{number}/comments?per_page=100", "--paginate", "--slurp"))
            tool_id, answer = approve([c for page in comments for c in page], approved)
            save(approved, f"Aceita {tool_id}")
            close = "completed"
        elif order[0] == "/remover":
            if len(order) != 2 or order[1] not in approved:
                raise TemplateError("Diz qual é, por exemplo `/remover platformer`. Tem de estar na lista.")
            del approved[order[1]]
            save(approved, f"Remove {order[1]}")
            answer = f"`{order[1]}` saiu da lista. Quem já a tem continua com ela."
        else:
            return
    except TemplateError as error:
        answer = f"Não deu: {error}" + ("" if comment else "\n\nQuando estiver corrigido, avisa aqui para se verificar outra vez.")
    gh("api", f"repos/{where}/issues/{number}/comments", "--input", "-", text=json.dumps({"body": answer}))
    if close:
        gh("api", "-X", "PATCH", f"repos/{where}/issues/{number}", "-f", "state=closed", "-f", f"state_reason={close}")


if __name__ == "__main__":
    if sys.argv[1:] == ["proprias"]:
        sys.exit(own(os.environ["GITHUB_REPOSITORY_OWNER"]))
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as event_file:
        main(json.load(event_file))
