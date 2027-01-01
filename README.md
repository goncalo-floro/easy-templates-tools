# Ferramentas do Easy Templates

As ferramentas aceites para o [Easy Templates](https://github.com/goncalo-floro/easy_templates). Aparecem na app, em **Ferramentas**, e no terminal:

```bash
easytp tools                # mostra as que há, o que fazem e em que estado estão
easytp help topdown         # tudo sobre uma
easytp install platformer   # instala uma
```

## No Claude

Cada ferramenta que se possa usar por comandos é também um plugin do Claude. Vês a descrição de cada uma e juntas só as que quiseres:

- **Na app do Claude:** em **Plugins**, escolhe **Add > Add marketplace**, escreve `goncalo-floro/easy-templates-tools`, e junta as que te servirem.
- **No Claude Code:** `/plugin marketplace add goncalo-floro/easy-templates-tools`, e depois `/plugin`. Só a entrada, de uma vez: `/plugin install easytp --marketplace goncalo-floro/easy-templates-tools`.

Não sabes qual? [Instala só o **Easy Templates**](https://claude.ai/customize/plugins/id/3f172d71-ce53-4c08-87a3-f5f084d9b496%40anthropic-plugin-directory?via=directory): percebe o que queres fazer, traz os guias de todas e sugere as outras quando fazem falta.

A seguir pede o que queres por palavras tuas. O Claude só descarrega uma ferramenta quando precisa dela.

## Pôr aqui a tua

1. **Faz a ferramenta.** Começa pelo [modelo](https://github.com/goncalo-floro/easytp-tool-template), ou por `easytp new-tool "Nome"`.
2. **Põe-na num repositório público** do GitHub.
3. **[Faz o pedido](https://github.com/goncalo-floro/easy-templates-tools/issues/new?template=ferramenta.yml).** É verificada sozinha em um ou dois minutos, e depois alguém a vê e aceita.

**Fizeste uma versão nova?** Publica uma release e faz outro pedido igual. Conta sempre a última release, ou o ramo principal se não houver nenhuma. Até ser aceite, as pessoas continuam a instalar a anterior.

## O que é preciso para ser aceite

- Criar um projeto que abre e funciona.
- Para ser também um plugin do Claude, ter um comando em Node, no `bin` do `package.json`, com `help`, `check` e `new`. É opcional. Se também os descreveres em `commands`, no `tool.json`, as pessoas usam-nos com `easytp nome check`: por isso o código tem de se poder ler.
- Imagens, sons e letras que possas partilhar.
- Não ter programas já compilados, como `.exe` ou `.dll`.

<details>
<summary><b>Para quem gere a lista</b></summary>

Responde ao pedido com:

| Escreves | O que acontece |
|---|---|
| `/aprovar` | Aceita a versão que foi verificada |
| `/verificar` | Verifica outra vez, se a pessoa mudou alguma coisa |
| `/aprovar utilizador/repositorio` | Verifica e aceita de uma vez. Só para as tuas ferramentas |
| `/remover nome` | Tira uma ferramenta da lista |

As ferramentas do dono desta lista só precisam de `/aprovar` da primeira vez. Depois, cada release nova entra sozinha, em menos de uma hora, ou logo se carregares em **Run workflow** em [Próprias](https://github.com/goncalo-floro/easy-templates-tools/actions/workflows/proprias.yml).

Os plugins do Claude escrevem-se sozinhos a partir da lista (`plugins.py` e `modelo/`). Não mudes `plugins/` nem `directory/` à mão. Em `directory/` está a versão só de texto, para o diretório público do Claude, que não aceita código: faz-se quando a ferramenta tem um `FORMAT.md`, com o formato do ficheiro, e o endereço do seu site em `homepage`, no `package.json`. Se mudares `modelo/texto/`, sobe o `TEXT` em `plugins.py`: é o que dá um número de versão novo no diretório. Uma ferramenta que não se usa com o ficheiro do costume tem os seus próprios textos em `modelo/texto/<nome>/`. A descrição que lá aparece está em `modelo/texto/descricoes.json`, e nos plugins já publicados fica igual à que está no ar. O nome não se pode mudar depois de publicado. Os textos de um plugin já publicado estão em `modelo/publicado/`, e ficam iguais aos que estão no ar: o diretório recusa sozinho uma versão que os mude. Para os mudar, é preciso apagar essa pasta e pedir um **Appeal**.

O plugin de entrada, `easytp`, também se escreve sozinho, a partir de `modelo/entrada/`, e só leva as ferramentas do dono da lista. Se mudares essa pasta, sobe o `ENTRY` em `plugins.py`. Quando uma ferramenta for publicada no diretório, junta o endereço dela a `modelo/entrada/instalar.json`.

Só o dono deste repositório pode dar estas ordens. **Vê o código antes de aprovar:** a verificação confirma que a ferramenta funciona, não que é de confiança.

O `tools.json` guarda o commit exato de cada ferramenta. Se o autor mudar o repositório depois, ninguém recebe a mudança sem uma aprovação nova, a não ser que o autor seja o dono da lista.

Testes: `python -m unittest discover testes`, com o Easy Templates instalado.

</details>
