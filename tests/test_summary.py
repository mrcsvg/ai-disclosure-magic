import pytest
from conftest import code, md
from IPython.core.error import UsageError

import ai_disclosure_magic as adm


def test_text_cells_with_tool_and_use(write_nb):
    path = write_nb(
        [
            md("# Introdução\nTexto", ["ai-generated", "ai-tool:Claude Opus 5.5"]),
            md("Conclusão", ["ai-assisted", "ai-use:tradução", "ai-use:revisão"]),
            md("Sem marcação"),
        ]
    )
    out = adm.summary(str(path))
    assert "**Texto:** 2 célula(s) marcada(s)." in out
    assert "| Marcação | Ferramenta | Uso | Trecho |" in out
    assert "| Gerado por IA | Claude Opus 5.5 | — | Introdução |" in out
    assert "| Assistido por IA | não informada | tradução; revisão | Conclusão |" in out
    assert adm.LEGEND in out
    assert "Sem marcação" not in out


def test_use_column_hidden_when_no_use_tag(write_nb):
    out = adm.summary(str(write_nb([md("Texto", ["ai-assisted"])])))
    assert "| Marcação | Ferramenta | Trecho |" in out
    assert "| Uso |" not in out


def test_code_cells_are_counted_with_unique_tools(write_nb):
    path = write_nb(
        [
            code("%%ai_generated Claude Code | a\nx = 1"),
            code(["%%ai_generated Claude Code\n", "y = 2"]),  # source em lista
            code("%%ai_generated GPT-5 | b\nz = 3"),
            code("%%ai_generated\nw = 4"),
            code("%%ai_generated_outra\nnão conta"),
            code("print('comum')"),
        ]
    )
    out = adm.summary(str(path))
    assert "**Código:** 4 célula(s) gerada(s) com IA (Claude Code, GPT-5)." in out


def test_empty_notebook(write_nb):
    out = adm.summary(str(write_nb([])))
    assert "**Texto:** nenhuma célula marcada individualmente." in out
    assert "**Código:** nenhuma célula marcada com `%%ai_generated`." in out
    assert adm.LEGEND not in out


def test_unknown_ai_tags_are_reported(write_nb):
    path = write_nb([md("x", ["ai-gen", "ai-tool:Claude", "outra-tag"]), md("y", ["ai-made"])])
    out = adm.summary(str(path))
    assert "⚠️ Tags não reconhecidas: `ai-gen`, `ai-made`." in out
    assert "outra-tag" not in out


def test_pipe_in_tags_and_text_is_escaped(write_nb):
    out = adm.summary(str(write_nb([md("a | b", ["ai-assisted", "ai-use:x|y"])])))
    assert "| x\\|y | a \\| b |" in out


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("## **Título** com `código`", "Título com código"),
        ("<!-- comentário -->\n\n  Primeira linha  ", "Primeira linha"),
        ("", ""),
        ("a" * 100, "a" * 69 + "…"),
    ],
)
def test_excerpt(src, expected):
    assert adm._excerpt(src) == expected


def test_finds_notebook_from_vscode(ip, write_nb, monkeypatch):
    path = write_nb([md("x", ["ai-assisted"])])
    monkeypatch.setitem(ip.user_ns, "__vsc_ipynb_file__", str(path))
    assert "1 célula(s)" in adm.summary()


def test_finds_notebook_from_jupyter_env(ip, write_nb, monkeypatch):
    path = write_nb([md("x", ["ai-generated"])])
    monkeypatch.delitem(ip.user_ns, "__vsc_ipynb_file__", raising=False)
    monkeypatch.setenv("JPY_SESSION_NAME", str(path))
    assert "1 célula(s)" in adm.summary()


def test_not_found_raises(ip, monkeypatch):
    monkeypatch.delitem(ip.user_ns, "__vsc_ipynb_file__", raising=False)
    monkeypatch.delenv("JPY_SESSION_NAME", raising=False)
    with pytest.raises(FileNotFoundError, match="Informe o caminho"):
        adm.summary()


def test_magic_accepts_quoted_path(write_nb, shown):
    path = write_nb([md("x", ["ai-assisted"])], name="com espaço.ipynb")
    adm.ai_disclosure_summary(f'"{path}"')
    assert "1 célula(s)" in shown[0]


def test_magic_turns_errors_into_usage_error(tmp_path, shown):
    with pytest.raises(UsageError):
        adm.ai_disclosure_summary(str(tmp_path / "inexistente.ipynb"))
    bad = tmp_path / "ruim.ipynb"
    bad.write_text("não é json", encoding="utf-8")
    with pytest.raises(UsageError):
        adm.ai_disclosure_summary(str(bad))
