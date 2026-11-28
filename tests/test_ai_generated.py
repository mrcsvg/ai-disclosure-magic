import pytest
from IPython.core.error import UsageError

import ai_disclosure_magic as adm


def run(ip, source):
    return ip.run_cell(source)


def test_extension_registers_magics(ip):
    assert "ai_generated" in ip.magics_manager.magics["cell"]
    assert "ai_disclosure_summary" in ip.magics_manager.magics["line"]


def test_inline_prompt_is_shown_and_code_runs(ip, shown):
    result = run(ip, "%%ai_generated Claude Code | some dois números\nx_inline = 1 + 1")
    assert result.success
    assert ip.user_ns["x_inline"] == 2
    assert shown == ["🤖 **Gerado por IA** Claude Code\n\n**Prompt:**\n\n> some dois números"]


def test_block_prompt_is_removed_from_code(ip, shown):
    source = (
        "%%ai_generated Claude Code\n# prompt: gere um histograma\n# com 20 bins\ny_block = 'ok'"
    )
    assert run(ip, source).success
    assert ip.user_ns["y_block"] == "ok"
    assert "> gere um histograma\n> com 20 bins" in shown[0]


def test_inline_and_block_prompts_are_combined(ip, shown):
    run(ip, "%%ai_generated GPT | linha\n# prompt: bloco\npass")
    assert shown[0].endswith("> linha\n> bloco")


@pytest.mark.parametrize("header", ["# prompt:", "#prompt:", "# Prompt :", "# PROMPT:"])
def test_prompt_header_variants(header):
    prompt, code = adm._split_prompt_block(f"{header} faça X\n# e Y\nprint(1)")
    assert prompt == "faça X\ne Y"
    assert code == "print(1)"


def test_block_ends_at_first_non_comment_line():
    prompt, code = adm._split_prompt_block("# prompt: p\n\n# comentário comum\nz = 1")
    assert prompt == "p"
    assert code == "\n# comentário comum\nz = 1"


def test_cell_without_prompt_block_is_untouched():
    cell = "# só um comentário\nprint(1)"
    assert adm._split_prompt_block(cell) == ("", cell)
    assert adm._split_prompt_block("") == ("", "")


def test_missing_prompt_shows_warning(ip, shown):
    run(ip, "%%ai_generated Copilot\npass")
    assert shown == ["🤖 **Gerado por IA** Copilot\n\n⚠️ *Prompt não informado.*"]


def test_missing_tool(ip, shown):
    run(ip, "%%ai_generated\npass")
    assert shown[0].startswith("🤖 **Gerado por IA**\n\n")


def test_error_in_code_fails_the_cell(ip, shown):
    # Regressão: antes da 0.4.0 o erro não chegava à célula externa, e o
    # "Run All" seguia para as próximas células.
    result = run(ip, "%%ai_generated Claude | x\nraise ValueError('boom')")
    assert not result.success
    assert isinstance(result.error_in_exec, UsageError)


def test_syntax_error_in_code_fails_the_cell(ip, shown):
    assert not run(ip, "%%ai_generated Claude | x\ndef (:").success


def test_code_can_use_other_magics(ip, shown):
    assert run(ip, "%%ai_generated Claude | x\n%time w_magic = 3").success
    assert ip.user_ns["w_magic"] == 3
