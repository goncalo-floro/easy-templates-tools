import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lista  # noqa: E402
from easy_templates import tools  # noqa: E402

OLD, NEW = "a" * 40, "b" * 40
BODY = "### Repositório\n\nhttps://github.com/ana/easytp-rpg\n\n### O que faz\n\nJogos."


def package(change=None, **files):
    with tempfile.TemporaryDirectory() as temp:
        folder = tools.starter(temp, "RPG")["path"]
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as archive:
            for path, source in tools._walk(folder):
                with open(source, "rb") as file:
                    data = file.read()
                if path == "tool.json" and change:
                    data = json.dumps({**json.loads(data), **change})
                archive.writestr("x/" + path, data)
            for path, data in files.items():
                archive.writestr("x/" + path, data)
    return out.getvalue()


class ListTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        self.write({})
        self.comments, self.closed, self.ref, self.zip = [], False, OLD, package()
        self.tag = None

    def write(self, data):
        with open("tools.json", "w", encoding="utf-8") as file:
            json.dump(data, file)

    def approved(self):
        with open("tools.json", encoding="utf-8") as file:
            return json.load(file)

    def gh(self, *args, text=None):
        if "releases/latest" in args[1]:
            if not self.tag:
                raise subprocess.CalledProcessError(1, "gh")
            return self.tag + "\n"
        if "/commits/" in args[1]:
            self.assertTrue(args[1].endswith("/commits/" + (f"refs/tags/{self.tag}" if self.tag else "HEAD")))
            return self.ref + "\n"
        if "PATCH" in args:
            self.closed = True
        elif text:
            self.comments.append({"user": {"login": lista.BOT}, "body": json.loads(text)["body"]})
        else:
            return json.dumps([self.comments])

    def run_event(self, order=None, who="OWNER", body=BODY, where="g/l"):
        event = {"repository": {"full_name": where}, "issue": {"number": 1, "body": body}}
        if order:
            event["comment"] = {"body": order, "author_association": who}
            self.comments.append({"user": {"login": "x"}, "body": order})
        before = len(self.comments)
        with mock.patch.object(lista, "gh", self.gh), mock.patch.object(tools, "download", side_effect=self.download), \
                mock.patch.object(subprocess, "run") as run:
            lista.main(event)
        self.commits = [c.args[0] for c in run.call_args_list if "commit" in c.args[0]]
        return self.comments[-1]["body"] if len(self.comments) > before else None

    def download(self, url, limit=0):
        self.assertTrue(url.startswith("https://codeload.github.com/ana/easytp-rpg/zip/"), url)
        self.asked = url.rsplit("/", 1)[1]
        return self.zip

    def test_request_then_approval(self):
        self.assertIn("está pronta", self.run_event())
        self.assertEqual((self.approved(), self.closed), ({}, False))
        self.ref = NEW  # o autor mudou o repositório depois da verificação
        self.assertIn("easytp install rpg", self.run_event("/aprovar"))
        self.assertEqual((self.asked, self.closed, len(self.commits)), (OLD, True, 1))
        entry = self.approved()["rpg"]
        self.assertEqual((entry["repo"], entry["ref"], entry["name"]), ("ana/easytp-rpg", OLD, "RPG"))
        # O Easy Templates tem de saber ler o que aqui se escreve
        with mock.patch.object(tools, "download", return_value=json.dumps(self.approved()).encode()):
            self.assertEqual([(t["id"], t["ref"]) for t in tools.available()], [("rpg", OLD)])
        self.assertIn(f"compare/{OLD}...{NEW}", self.run_event())
        self.run_event("/aprovar")
        self.assertEqual(self.approved()["rpg"]["ref"], NEW)
        self.assertIn("saiu da lista", self.run_event("/remover rpg"))
        self.assertEqual(self.approved(), {})

    def test_the_address_can_come_in_the_order(self):
        for body in ("", None):  # o formulário chegou vazio
            self.assertIn("Não percebi qual é o repositório", self.run_event("/verificar", body=body))
        self.assertIn("é de outra pessoa", self.run_event("/aprovar ana/easytp-rpg", body=""))
        self.assertEqual((self.approved(), self.closed), ({}, False))
        self.assertIn("está pronta", self.run_event("/verificar https://github.com/ana/easytp-rpg", body=""))
        self.assertIn("easytp install rpg", self.run_event("/aprovar", body=""))
        self.write({})
        self.closed = False
        self.assertIsNone(self.run_event("/aprovar ana/easytp-rpg", "NONE", "", "ana/lista"))
        self.assertIn("easytp install rpg", self.run_event("/aprovar ana/easytp-rpg", body="", where="ana/lista"))  # a sua, de uma vez
        self.assertEqual((self.approved()["rpg"]["ref"], self.closed), (OLD, True))
        for wrong in ("ana", "a b", "../x"):
            self.assertIn("Não deu", self.run_event(f"/aprovar {wrong}", body="", where="ana/lista"))

    def test_each_tool_with_a_command_gets_a_plugin(self):
        self.run_event()
        self.run_event("/aprovar")
        listed = lambda: json.load(open(".claude-plugin/marketplace.json", encoding="utf-8"))["plugins"]  # noqa: E731
        self.assertEqual((listed(), self.approved()["rpg"]["command"], os.path.exists("plugins")), ([], False, False))  # só com o rato
        bad = 'Um "RPG": <b>x</b>\n---\nname: outro'
        self.zip = package({"description": bad}, **{"package.json": '{"bin": {"rpg": "rpg.mjs"}}', "rpg.mjs": "//", "tests/x.py": "", "big.txt": "x" * 300000})
        self.assertIn("sim, com essa descrição", self.run_event("/verificar"))
        self.run_event("/aprovar")
        self.assertEqual([p["name"] for p in listed()], ["easytp-rpg"])
        with open("plugins/easytp-rpg/skills/rpg/SKILL.md", encoding="utf-8") as file:
            head = file.read().split("\n---\n")[0].splitlines()
        self.assertEqual((len(head), head[1]), (3, "name: rpg"))  # a descrição não consegue juntar linhas ao princípio
        self.assertTrue(json.loads(head[2].split(": ", 1)[1]).endswith('Um "RPG": <b>x</b> --- name: outro'))
        self.assertTrue(os.path.isfile("plugins/easytp-rpg/tool/rpg.mjs"))
        self.assertFalse(os.path.exists("plugins/easytp-rpg/tool/tests") or os.path.exists("plugins/easytp-rpg/tool/big.txt"))
        self.assertFalse(os.path.exists("directory"))  # sem FORMAT.md não há versão só de texto
        self.zip = package(**{"package.json": '{"homepage": "https://ana.github.io/rpg/", "bin": {"rpg": "rpg.mjs"}}', "rpg.mjs": "//", "FORMAT.md": "# O ficheiro\n\nTexto.\n\n## Imagens\n\nEscreve `x.png`.\n"})
        self.run_event("/verificar")
        self.run_event("/aprovar")
        files = sorted(os.path.relpath(os.path.join(root, name), "directory/easytp-rpg").replace(os.sep, "/") for root, _, names in os.walk("directory") for name in names)
        self.assertEqual(files, [".claude-plugin/icon.png", ".claude-plugin/plugin.json", "LICENSE", "README.md", "skills/rpg/FORMAT.md", "skills/rpg/SKILL.md"])  # o diretório do Claude não aceita código
        versions = [json.load(open(f"{folder}/easytp-rpg/.claude-plugin/plugin.json", encoding="utf-8"))["version"] for folder in ("plugins", "directory")]
        self.assertEqual(versions, [self.approved()["rpg"]["version"], lista.plugins.numbered(self.approved()["rpg"]["version"])])
        with open("directory/easytp-rpg/skills/rpg/FORMAT.md", encoding="utf-8") as file:
            self.assertEqual(file.read(), "# O ficheiro\n\nTexto.\n")  # um nome de imagem faz o diretório recusar o ícone
        with open("directory/easytp-rpg/skills/rpg/SKILL.md", encoding="utf-8") as file:
            text = file.read()
        self.assertTrue("https://ana.github.io/rpg/" in text and "<<" not in text and "$" not in text)
        self.run_event("/remover rpg")
        self.assertEqual((listed(), os.path.exists("plugins")), ([], False))

    def test_the_entrance_has_only_the_owner_s_tools(self):
        build = lista.plugins.build
        self.zip = package(**{"package.json": '{"homepage": "https://ana.github.io/rpg/", "bin": {"rpg": "rpg.mjs"}}', "rpg.mjs": "//", "FORMAT.md": "# O ficheiro\n\nTexto.\n"})
        tool = lambda version, about: {"repo": "ana/easytp-rpg", "ref": OLD, "version": version, "name": "RPG", "description": about, "command": "rpg.mjs"}  # noqa: E731
        plugin = lambda folder: json.load(open(f"{folder}/easytp/.claude-plugin/plugin.json", encoding="utf-8"))  # noqa: E731
        with mock.patch.object(tools, "download", side_effect=self.download):
            build({"rpg": tool("0.9.9", "Jogos")})
            self.assertFalse(os.path.exists("plugins/easytp") or os.path.exists("directory/easytp"))  # é de outra pessoa
            with mock.patch.object(lista.plugins, "REPO", "ana/lista"), mock.patch.object(lista.plugins, "FROZEN", "nada"):
                build({"rpg": tool("0.9.9", "Jogos | <b>x</b>")})
                before = plugin("directory")["version"]
                build({"rpg": tool("1.0.0", "Jogos | <b>x</b>")})
        self.assertGreater([int(n) for n in plugin("directory")["version"].split(".")], [int(n) for n in before.split(".")])
        self.assertEqual([p["name"] for p in json.load(open(".claude-plugin/marketplace.json", encoding="utf-8"))["plugins"]], ["easytp", "easytp-rpg"])
        for folder in ("plugins", "directory"):
            home = f"{folder}/easytp/skills/easy-templates"
            self.assertEqual(sorted(os.listdir(f"{home}/rpg")), ["FORMAT.md", "STEPS.md"])
            with open(f"{home}/SKILL.md", encoding="utf-8") as file:
                text = file.read()
            self.assertTrue("<<" not in text and "Jogos \\| " in text and "<b>" not in text.replace("\\<b", ""))
            self.assertEqual("easytp-rpg" in text, folder == "plugins")
        with open("directory/easytp/skills/easy-templates/rpg/STEPS.md", encoding="utf-8") as file:
            self.assertTrue(file.read().startswith("# RPG\n"))

    def test_only_the_owner_gives_orders(self):
        self.run_event()
        for who in ("NONE", "CONTRIBUTOR", "COLLABORATOR"):
            self.assertIsNone(self.run_event("/aprovar", who))
        # Um comentário a fingir que é a verificação não conta
        self.comments = [{"user": {"login": "mau"}, "body": f"<!-- verificada mau/x {NEW} -->"}]
        self.assertIn("ainda não passou", self.run_event("/aprovar"))
        self.assertEqual(self.approved(), {})

    def test_own_tools_follow_their_releases(self):
        def run(owner="Ana"):
            with mock.patch.object(lista, "gh", self.gh), mock.patch.object(tools, "download", side_effect=self.download), mock.patch.object(subprocess, "run") as done:
                failed = lista.own(owner)
            return failed, self.approved()["rpg"]["ref"], done.called
        self.write({"rpg": {"repo": "ana/easytp-rpg", "ref": OLD, "version": "0.1.0", "name": "RPG"}})
        self.ref, self.zip = NEW, package({"version": "0.10.0"})
        self.assertEqual(run(), (False, OLD, False))  # sem release, os commits não contam
        self.tag = "v0.10.0"
        self.assertEqual(run("rui"), (False, OLD, False))  # de outra pessoa: precisa de /aprovar
        for bad in (package({"version": "0.10.0", "id": "outra"}), package({"version": "0.10.0"}, **{"x.exe": "x"}), b"x"):
            self.zip = bad
            self.assertEqual(run(), (True, OLD, False))
        self.zip = package({"version": "0.0.9"})
        self.assertEqual(run(), (False, OLD, False))  # nunca anda para trás
        self.zip = package({"version": "0.10.0"})
        self.assertEqual(run(), (False, NEW, True))
        self.assertEqual(run(), (False, NEW, False))

    def test_problems_are_explained(self):
        cases = [(package({"id": "list"}), "já é um comando"), (package({"id": "my-tool"}), "id` do modelo"), (package(**{"assets/x.exe": "x"}), "não é aceite"),
                 (package({"bases": {}}), "bases"), (b"x", "estragado")]
        for data, expected in cases:
            self.zip = data
            self.assertIn(expected, self.run_event())
        self.assertIn("Não percebi", self.run_event(body="### Repositório\n\n$(rm -rf) \n"))
        self.zip = package()
        self.write({"rpg": {"repo": "rui/rpg", "ref": OLD}})
        self.assertIn("Já há uma ferramenta", self.run_event())
        self.assertIn("Tem de estar na lista", self.run_event("/remover nada"))

    def test_names_cannot_format_the_comment(self):
        self.zip = package({"name": "@todos [x](http://y) <!-- "})
        answer = self.run_event()
        self.assertNotIn("@todos", answer)
        self.assertNotIn("[x](", answer)
        self.assertEqual(len(lista.MARK.findall(answer)), 1)


class FileTest(unittest.TestCase):
    def test_the_real_list_is_readable(self):
        with open(os.path.join(os.path.dirname(lista.__file__), "tools.json"), "rb") as file:
            data = file.read()
        with mock.patch.object(tools, "download", return_value=data):
            self.assertEqual({t["id"] for t in tools.available()}, set(json.loads(data)))


if __name__ == "__main__":
    unittest.main()
