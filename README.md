# Ferramentas do Easy Templates

As ferramentas aceites para o [Easy Templates](https://github.com/goncalo-floro/easy_templates). Aparecem na app, em **Ferramentas**, e no terminal:

```bash
easytp tools                # mostra as que há
easytp install platformer   # instala uma
```

## Pôr aqui a tua

1. **Faz a ferramenta.** Começa pelo [modelo](https://github.com/goncalo-floro/easytp-tool-template), ou por `easytp new-tool "Nome"`.
2. **Põe-na num repositório público** do GitHub.
3. **[Faz o pedido](https://github.com/goncalo-floro/easy-templates-tools/issues/new?template=ferramenta.yml).** É verificada sozinha em um ou dois minutos, e depois alguém a vê e aceita.

**Fizeste uma versão nova?** Publica uma release e faz outro pedido igual. Conta sempre a última release, ou o ramo principal se não houver nenhuma. Até ser aceite, as pessoas continuam a instalar a anterior.

## O que é preciso para ser aceite

- Criar um projeto que abre e funciona.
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

Só o dono deste repositório pode dar estas ordens. **Vê o código antes de aprovar:** a verificação confirma que a ferramenta funciona, não que é de confiança.

O `tools.json` guarda o commit exato de cada ferramenta. Se o autor mudar o repositório depois, ninguém recebe a mudança sem uma aprovação nova, a não ser que o autor seja o dono da lista.

Testes: `python -m unittest discover testes`, com o Easy Templates instalado.

</details>
