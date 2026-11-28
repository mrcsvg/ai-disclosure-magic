"""Sinalização de uso de IA em notebooks Jupyter.

- `%%ai_generated`: magic de célula que sinaliza código gerado por IA.
- `%ai_disclosure_summary`: magic de linha que lê as marcações do notebook
  (tags das células de texto e células `%%ai_generated`) e exibe um resumo.

Carregue no notebook com `%load_ext ai_disclosure_magic`.
"""

import json
import os
import re

from IPython import get_ipython
from IPython.core.error import UsageError
from IPython.display import Markdown, display

__version__ = "0.4.0"
__all__ = [
    "ai_disclosure_summary",
    "ai_generated",
    "load_ipython_extension",
    "summary",
]

PROMPT_PREFIX = "# prompt:"
# Aceita variações como `#prompt:` e `# Prompt :`.
_PROMPT_RE = re.compile(r"^#\s*prompt\s*:", re.IGNORECASE)
CELL_MAGIC = "%%ai_generated"
# Casa `%%ai_generated` isolado ou seguido de espaço, mas não `%%ai_generated_x`.
_CELL_MAGIC_RE = re.compile(r"^%%ai_generated(?=\s|$)")

# Tags aceitas nas células de texto e o rótulo exibido para cada uma.
TAGS = {
    "ai-generated": "Gerado por IA",
    "ai-assisted": "Assistido por IA",
}
# Tag opcional que registra a ferramenta, por exemplo `ai-tool:Claude Opus 5.5`.
TOOL_TAG_PREFIX = "ai-tool:"
# Tag opcional que descreve em que a IA foi usada, por exemplo `ai-use:tradução`.
# Pode ser repetida: uma tag por atividade (tags não aceitam vírgula).
USE_TAG_PREFIX = "ai-use:"

LEGEND = (
    "*Gerado por IA (`ai-generated`): redigido pela IA e revisado pelo autor. "
    "Assistido por IA (`ai-assisted`): redigido pelo autor e revisado com "
    "auxílio de IA.*"
)


def _split_prompt_block(cell):
    """Separa um bloco inicial `# prompt: ...` (com linhas `#` de continuação) do código."""
    lines = cell.splitlines()
    match = _PROMPT_RE.match(lines[0]) if lines else None
    if not match:
        return "", cell
    prompt = [lines[0][match.end() :].strip()]
    i = 1
    while i < len(lines) and lines[i].startswith("#"):
        prompt.append(lines[i][1:].strip())
        i += 1
    return "\n".join(prompt).strip(), "\n".join(lines[i:])


def ai_generated(line, cell):
    """Uso:
        %%ai_generated [ferramenta/observação] | prompt usado

    Para prompts longos, use um bloco de comentários no início da célula:
        %%ai_generated Claude Code
        # prompt: primeira linha do prompt
        # continuação do prompt
        <código>
    """
    tool, _, line_prompt = line.partition("|")
    block_prompt, code = _split_prompt_block(cell)
    prompt = "\n".join(p for p in (line_prompt.strip(), block_prompt) if p)

    md = f"🤖 **Gerado por IA** {tool.strip()}".strip()
    if prompt:
        quoted = "\n".join(f"> {ln}" for ln in prompt.splitlines())
        md += f"\n\n**Prompt:**\n\n{quoted}"
    else:
        md += "\n\n⚠️ *Prompt não informado.*"
    display(Markdown(md))
    result = get_ipython().run_cell(code)
    if not result.success:
        # O `run_cell` aninhado já exibiu o traceback. Sem esta exceção, a
        # célula externa termina "com sucesso" e o "Run All" segue adiante.
        raise UsageError("A célula %%ai_generated terminou com erro (veja acima).")


def _load_notebook(path=None):
    """Devolve o notebook como dicionário.

    Sem `path`, tenta descobrir o notebook em execução: VS Code, Jupyter
    (ipykernel recente) e, por fim, Colab.
    """
    if path:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            return json.load(f)

    ip = get_ipython()
    candidates = [
        ip.user_ns.get("__vsc_ipynb_file__") if ip else None,  # VS Code
        os.environ.get("JPY_SESSION_NAME"),  # Jupyter
    ]
    for candidate in candidates:
        if candidate and candidate.endswith(".ipynb") and os.path.isfile(candidate):
            with open(candidate, encoding="utf-8") as f:
                return json.load(f)

    try:  # Colab: o notebook não está em disco, vem do front-end.
        from google.colab import _message

        return _message.blocking_request("get_ipynb", timeout_sec=30)["ipynb"]
    except Exception:
        pass

    raise FileNotFoundError(
        "Não foi possível localizar o notebook em execução. "
        "Informe o caminho: %ai_disclosure_summary caminho/do/notebook.ipynb"
    )


def _source(cell):
    src = cell.get("source", "")
    return src if isinstance(src, str) else "".join(src)


def _excerpt(src, limit=70):
    """Primeira linha com conteúdo da célula, sem marcação Markdown."""
    for line in src.splitlines():
        line = line.strip()
        if not line or line.startswith("<!--"):
            continue
        text = re.sub(r"^#+\s*", "", line)
        text = re.sub(r"[*`]", "", text).replace("|", "\\|")
        return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"
    return ""


def summary(path=None):
    """Monta, em Markdown, o resumo do uso de IA declarado no notebook.

    Lê as tags `ai-generated` / `ai-assisted` (e as tags opcionais
    `ai-tool:<ferramenta>` e `ai-use:<atividade>`) das células de texto e
    conta as células de código iniciadas por `%%ai_generated`. O notebook é
    lido do disco: salve-o antes para que as tags recentes entrem no resumo.
    """
    nb = _load_notebook(path)

    rows, unknown = [], set()
    code_total, code_tools = 0, []
    for cell in nb.get("cells", []):
        src = _source(cell)
        if cell.get("cell_type") == "code":
            first = src.lstrip().split("\n", 1)[0]
            match = _CELL_MAGIC_RE.match(first)
            if match:
                code_total += 1
                tool = first[match.end() :].partition("|")[0].strip()
                if tool and tool not in code_tools:
                    code_tools.append(tool)
            continue
        if cell.get("cell_type") != "markdown":
            continue

        tags = cell.get("metadata", {}).get("tags", [])
        label = next((TAGS[t] for t in TAGS if t in tags), None)
        tool = next(
            (t[len(TOOL_TAG_PREFIX) :].strip() for t in tags if t.startswith(TOOL_TAG_PREFIX)),
            "",
        )
        uses = [
            t[len(USE_TAG_PREFIX) :].strip().replace("|", "\\|")
            for t in tags
            if t.startswith(USE_TAG_PREFIX)
        ]
        unknown.update(
            t
            for t in tags
            if t.startswith("ai-")
            and t not in TAGS
            and not t.startswith((TOOL_TAG_PREFIX, USE_TAG_PREFIX))
        )
        if label:
            rows.append(
                (label, tool or "não informada", "; ".join(u for u in uses if u), _excerpt(src))
            )

    md = ["### Uso de IA neste notebook", ""]
    if rows:
        md += [
            f"**Texto:** {len(rows)} célula(s) marcada(s).",
            "",
        ]
        # A coluna "Uso" só aparece se alguma célula tiver a tag `ai-use:`.
        if any(use for _, _, use, _ in rows):
            md += ["| Marcação | Ferramenta | Uso | Trecho |", "|---|---|---|---|"]
            md += [
                f"| {label} | {tool} | {use or '—'} | {excerpt} |"
                for label, tool, use, excerpt in rows
            ]
        else:
            md += ["| Marcação | Ferramenta | Trecho |", "|---|---|---|"]
            md += [f"| {label} | {tool} | {excerpt} |" for label, tool, _, excerpt in rows]
    else:
        md.append("**Texto:** nenhuma célula marcada individualmente.")
    md.append("")

    if code_total:
        tools = f" ({', '.join(code_tools)})" if code_tools else ""
        md.append(
            f"**Código:** {code_total} célula(s) gerada(s) com IA{tools}. "
            "Cada uma exibe o aviso e o prompt na própria saída."
        )
    else:
        md.append("**Código:** nenhuma célula marcada com `%%ai_generated`.")

    if rows:
        md += ["", LEGEND]
    if unknown:
        valid = " ou ".join(f"`{t}`" for t in TAGS)
        found = ", ".join(f"`{t}`" for t in sorted(unknown))
        md += [
            "",
            f"⚠️ Tags não reconhecidas: {found}. Use {valid} e, opcionalmente, "
            f"`{TOOL_TAG_PREFIX}<ferramenta>` e `{USE_TAG_PREFIX}<atividade>`.",
        ]
    return "\n".join(md)


def ai_disclosure_summary(line=""):
    """Uso:
        %ai_disclosure_summary [caminho/do/notebook.ipynb]

    Sem argumento, usa o notebook em execução.
    """
    path = line.strip().strip("\"'") or None
    try:
        display(Markdown(summary(path)))
    except (OSError, ValueError) as exc:
        raise UsageError(str(exc)) from exc


def load_ipython_extension(ipython):
    ipython.register_magic_function(ai_generated, magic_kind="cell")
    ipython.register_magic_function(ai_disclosure_summary, magic_kind="line")
