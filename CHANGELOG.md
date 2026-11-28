# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/);
o projeto segue [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.4.0] - não publicada

### Corrigido

- Um erro no código de uma célula `%%ai_generated` agora faz a célula falhar.
  Antes, o traceback aparecia mas a célula terminava "com sucesso", e o
  "Run All" (ou `nbconvert --execute`) seguia para as células seguintes.
- O resumo não conta mais células iniciadas por magics com prefixo parecido,
  como `%%ai_generated_outra`.

### Adicionado

- O bloco de prompt aceita variações do cabeçalho: `#prompt:`, `# Prompt :`.
- Suíte de testes (unitários e de ponta a ponta em um kernel Jupyter real).
- CI no GitHub Actions e publicação no PyPI via Trusted Publishing.
- Metadados do projeto (URLs, classifiers) e versão definida em um só lugar.
- Documentação ampliada: como adicionar tags em cada editor, exemplo do
  resumo, uso de `summary()` como função, limitações e guia em inglês.

## [0.3.0]

### Adicionado

- Tag opcional `ai-use:<atividade>`, repetível. O resumo ganha a coluna "Uso"
  quando alguma célula a utiliza.

## [0.2.0]

### Adicionado

- Magic de linha `%ai_disclosure_summary` e função `summary()`: resumo do uso
  de IA lido do notebook (VS Code, Jupyter e Colab).
- Tags de célula de texto `ai-generated` e `ai-assisted`, e a tag opcional
  `ai-tool:<ferramenta>`.
- Aviso para tags `ai-*` não reconhecidas.

## [0.1.0]

- Primeira versão: magic de célula `%%ai_generated`, com prompt na linha da
  magic ou em bloco `# prompt:`.

[0.4.0]: https://github.com/mrcsvg/ai-disclosure-magic/releases/tag/v0.4.0
