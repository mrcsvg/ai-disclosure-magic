import json

import pytest
from IPython.core.interactiveshell import InteractiveShell

import ai_disclosure_magic as adm


@pytest.fixture(scope="session")
def ip():
    """Shell IPython real com a extensão carregada."""
    shell = InteractiveShell.instance()
    shell.run_line_magic("load_ext", "ai_disclosure_magic")
    return shell


@pytest.fixture
def shown(monkeypatch):
    """Captura o texto Markdown passado para `display`."""
    captured = []
    monkeypatch.setattr(adm, "display", lambda obj: captured.append(obj.data))
    return captured


@pytest.fixture
def write_nb(tmp_path):
    """Grava um notebook mínimo (nbformat 4) a partir de uma lista de células."""

    def _write(cells, name="nb.ipynb"):
        path = tmp_path / name
        nb = {"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5}
        path.write_text(json.dumps(nb), encoding="utf-8")
        return path

    return _write


def md(source, tags=()):
    return {"cell_type": "markdown", "metadata": {"tags": list(tags)}, "source": source}


def code(source):
    return {
        "cell_type": "code",
        "metadata": {},
        "source": source,
        "outputs": [],
        "execution_count": None,
    }
