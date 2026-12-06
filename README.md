# Exercício 4.2 — MCP server local que consome a API (4.1)

**Aluna:** Gislaine Martins de Paula
**Disciplina:** IDP-TD 2026

---

## O que este projeto faz

Um **MCP server local** que expõe tools para um agente de IA criar e listar tarefas. As tools são implementadas chamando a **API REST do Exercício 4.1** ([gislainempaula/exercicio-4.1](https://github.com/gislainempaula/exercicio-4.1)), em `http://localhost:8000`. O contrato está no [tutorial_4.2.md](https://github.com/alexlopespereira/idp_governodigital/blob/main/exercicios/tutorial_4.2.md#3-o-que-construir).

```
Agente / LLM ──MCP──▶ servidor_mcp.py ──HTTP──▶ API 4.1
```

## Estrutura

- [servidor_mcp.py](servidor_mcp.py) — MCP server com as tools `criar_tarefa` e `listar_tarefas`
- [cliente_teste.py](cliente_teste.py) — sobe o server via stdio, exercita as tools e imprime o envelope JSON
- [requirements.txt](requirements.txt) — `mcp` (série 1.x) e `httpx`
- [`.autograde-exercise`](.autograde-exercise) — marcador do autograder (conteúdo: `4.2`)

## Tools expostas

| Tool | Assinatura | O que faz |
|---|---|---|
| `criar_tarefa` | `criar_tarefa(titulo: str) -> dict` | `POST /tarefas` na API e devolve a tarefa criada |
| `listar_tarefas` | `listar_tarefas() -> list` | `GET /tarefas` na API e devolve a lista |

## Como rodar

```bash
# Terminal A — API do 4.1 (reinicie p/ store limpo)
uvicorn app.main:app --port 8000

# Terminal B — neste repo
pip install -r requirements.txt
python cliente_teste.py
```

## Como validar

Com a API do 4.1 no ar:

```bash
autograde validar 4.2
```

## Decisões de implementação

- **`mcp` fixado na série 1.x** (`mcp>=1.9,<2`): o tutorial usa `mcp.server.fastmcp.FastMCP` e o cliente stdio da série 1.x; a série 2.x reorganizou o pacote.
- **Mesmo interpretador:** o `cliente_teste.py` sobe o server com `sys.executable`, e não com `"python"` fixo, para garantir que o server rode no mesmo Python que tem o `mcp` instalado.
- **Parsing robusto:** o cliente lê primeiro o `structuredContent` do resultado da tool e, se não houver, junta os blocos de texto. Assim `listar_resultado` sai sempre como lista, independentemente de como a versão do SDK serializa a resposta.
- **Stdout limpo:** o cliente imprime só o envelope JSON. Como o `autograde validar` junta o stderr ao stdout antes de enviar a evidência, o cliente também descarta o stderr do server (onde o FastMCP escreve os logs). Para ver esses logs ao depurar, rode com `MCP_DEBUG=1`.

## Reflexão — o que o MCP abstraiu

O MCP escondeu tudo o que é HTTP: o agente não precisa saber a URL (`localhost:8000`), o verbo (`POST`), a rota (`/tarefas`) nem o formato do corpo JSON; basta saber que existe a tool `criar_tarefa(titulo)`.
