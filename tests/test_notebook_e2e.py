"""Executa notebooks em um kernel Jupyter real (como o "Run All")."""

import json
import sys

import pytest

nbformat = pytest.importorskip("nbformat")
nbclient = pytest.importorskip("nbclient")
pytest.importorskip("ipykernel")

KERNEL = "ai-disclosure-magic-test"


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Kernel apontando para o Python deste ambiente, isolado dos kernels do usuário."""
    spec = tmp_path / "jupyter" / "kernels" / KERNEL
    spec.mkdir(parents=True)
    argv = [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"]
    (spec / "kernel.json").write_text(json.dumps({"argv": argv, "language": "python"}))
    monkeypatch.setenv("JUPYTER_PATH", str(tmp_path / "jupyter"))

    def _run(*sources):
        nb = nbformat.v4.new_notebook()
        nb.cells = [nbformat.v4.new_code_cell(s) for s in sources]
        nbclient.NotebookClient(nb, kernel_name=KERNEL, timeout=60).execute()
        return nb

    return _run


def test_run_all_shows_disclosure_and_runs_code(client):
    nb = client(
        "%load_ext ai_disclosure_magic",
        "%%ai_generated Claude | some\nprint(40 + 2)",
    )
    outputs = nb.cells[1].outputs
    assert "🤖 **Gerado por IA** Claude" in outputs[0]["data"]["text/markdown"]
    assert outputs[-1]["text"] == "42\n"


def test_run_all_stops_on_error(client):
    with pytest.raises(nbclient.exceptions.CellExecutionError):
        client(
            "%load_ext ai_disclosure_magic",
            "%%ai_generated Claude | x\nraise ValueError('boom')",
            "print('não deveria rodar')",
        )
