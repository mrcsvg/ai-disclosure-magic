# Como publicar uma versão

A publicação no PyPI é feita pelo GitHub Actions
(`.github/workflows/publish.yml`) quando uma release é publicada no GitHub. O
workflow usa [Trusted Publishing](https://docs.pypi.org/trusted-publishers/),
então nenhum token do PyPI fica guardado no repositório.

## Configuração única (já feita? pule)

1. No PyPI, abra o projeto **ai-disclosure-magic** → *Manage* → *Publishing*.
2. Em *Add a new publisher* → *GitHub*, preencha:
   - Owner: `mrcsvg`
   - Repository name: `ai-disclosure-magic`
   - Workflow name: `publish.yml`
   - Environment name: `pypi`
3. No GitHub, em *Settings* → *Environments*, crie o environment `pypi`
   (opcional: exija aprovação manual em *Required reviewers*).

## A cada versão

1. Atualize `__version__` em `src/ai_disclosure_magic/__init__.py` (é a única
   fonte da versão; o `pyproject.toml` lê dali).
2. Mova as entradas de "não publicada" no `CHANGELOG.md` para a nova versão,
   com a data.
3. Confira localmente:
   ```bash
   pytest && ruff check . && ruff format --check .
   rm -rf dist && python -m build && twine check --strict dist/*
   ```
4. Faça commit, push e confirme que o CI passou.
5. Crie a release com a tag `v<versão>` (o workflow recusa tag diferente da
   versão do pacote):
   ```bash
   gh release create v0.4.0 --title v0.4.0 --notes-file <(sed -n '/## \[0.4.0\]/,/## \[0.3.0\]/p' CHANGELOG.md | sed '$d')
   ```
6. Acompanhe em *Actions* → *Publish to PyPI*.

## Alternativa manual

Sem o workflow, com um token de API do PyPI:

```bash
rm -rf dist && python -m build && twine check --strict dist/*
twine upload dist/*
```
