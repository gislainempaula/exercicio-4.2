"""Cliente de teste que o autograder executa (`python cliente_teste.py`).

Sobe o servidor_mcp.py via stdio, lista as tools, chama criar_tarefa e
listar_tarefas, e imprime no stdout UM único envelope JSON (e nada mais):

    {"tools": [...], "criar_resultado": {...}, "listar_resultado": [...]}
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"

# O `autograde validar` concatena o stderr ao stdout antes de enviar a
# evidência. Os logs do server ("Processing request of type ...", "HTTP
# Request: ...") chegam ao stderr do cliente e quebrariam o JSON. Por isso o
# stderr do server é descartado; defina MCP_DEBUG=1 para vê-lo ao depurar.
DEBUG = os.environ.get("MCP_DEBUG") == "1"


def _resultado(call_result):
    """Extrai o valor devolvido pela tool, qualquer que seja a versão do SDK.

    Prefere o structuredContent (o FastMCP embrulha retornos não-dict em
    {"result": ...}); se não houver, junta os blocos de texto. Para listas,
    alguns SDKs devolvem um bloco de texto por item.
    """
    if call_result.isError:
        textos = [c.text for c in call_result.content if hasattr(c, "text")]
        raise RuntimeError("tool falhou: " + " ".join(textos))

    estruturado = getattr(call_result, "structuredContent", None)
    if estruturado is not None:
        if isinstance(estruturado, dict) and set(estruturado) == {"result"}:
            return estruturado["result"]
        return estruturado

    itens = [json.loads(c.text) for c in call_result.content if hasattr(c, "text")]
    if len(itens) == 1:
        return itens[0]
    return itens


async def main() -> dict:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    errlog = sys.stderr if DEBUG else open(os.devnull, "w", encoding="utf-8")
    async with stdio_client(params, errlog=errlog) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            nomes = [t.name for t in tools.tools]

            criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
            listar = await session.call_tool("listar_tarefas", {})

            listar_resultado = _resultado(listar)
            if isinstance(listar_resultado, dict):
                # lista de um único item serializada como um bloco só
                listar_resultado = [listar_resultado]

            return {
                "tools": nomes,
                "criar_resultado": _resultado(criar),
                "listar_resultado": listar_resultado,
            }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main()), ensure_ascii=False))
