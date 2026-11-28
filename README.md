# ai-disclosure-magic

[![PyPI](https://img.shields.io/pypi/v/ai-disclosure-magic.svg)](https://pypi.org/project/ai-disclosure-magic/)
[![Python](https://img.shields.io/pypi/pyversions/ai-disclosure-magic.svg)](https://pypi.org/project/ai-disclosure-magic/)
[![CI](https://github.com/mrcsvg/ai-disclosure-magic/actions/workflows/ci.yml/badge.svg)](https://github.com/mrcsvg/ai-disclosure-magic/actions/workflows/ci.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)

Declare o uso de IA no seu notebook Jupyter sem atrito.

Hoje é cada vez mais comum (e, em muitos cursos, periódicos e empresas,
obrigatório) declarar como a IA foi usada em um trabalho. Este pacote não
fiscaliza nem detecta nada. Ele existe para **facilitar a vida de quem quer ser
transparente**: marcar uma célula leva segundos, e o notebook passa a mostrar,
de forma padronizada, onde e como a IA entrou.

- `%%ai_generated`: sinaliza, na saída da célula, que o código foi gerado com
  auxílio de IA e registra o prompt usado. O código é executado normalmente
  em seguida.
- **Tags de célula** (`ai-generated`, `ai-assisted`, ...): marcam células de
  texto (Markdown) redigidas ou revisadas com IA.
- `%ai_disclosure_summary`: lê as marcações do notebook e exibe um resumo do
  uso de IA em texto e código.

*[English quick start below.](#english-quick-start)*

## Instalação

```bash
pip install ai-disclosure-magic
```

No Google Colab, rode `!pip install ai-disclosure-magic` na primeira célula.

Requer Python 3.8+ e IPython 7+. Funciona no Jupyter Notebook, JupyterLab,
VS Code e Google Colab.

## Início rápido

```python
%load_ext ai_disclosure_magic
```

```python
%%ai_generated Claude Code | gere um histograma da coluna idade
df["idade"].hist()
```

Marque as células de texto com a tag `ai-generated` ou `ai-assisted` e, no fim
do notebook:

```python
%ai_disclosure_summary
```

## Código: `%%ai_generated`

A primeira linha da magic segue o formato `ferramenta | prompt`. As duas partes
são opcionais.

**Prompt curto**, na própria linha da magic:

```python
%%ai_generated Claude Code | gere um histograma da coluna idade
df["idade"].hist()
```

**Prompt longo**, em um bloco de comentários no início da célula:

```python
%%ai_generated Claude Code
# prompt: gere um histograma da coluna idade
# com 20 bins e título em português
df["idade"].hist(bins=20)
```

O bloco começa em uma linha `# prompt:` (também aceita `#prompt:` e
`# Prompt:`) e continua enquanto as linhas seguintes começarem com `#`. Uma
linha em branco ou de código encerra o bloco. Se houver prompt na linha da
magic e no bloco, os dois aparecem juntos, nessa ordem.

A saída da célula passa a exibir:

> 🤖 **Gerado por IA** Claude Code
>
> **Prompt:**
>
> > gere um histograma da coluna idade
> > com 20 bins e título em português

Se nenhum prompt for informado, a célula exibe o aviso
"⚠️ *Prompt não informado.*".

### Comportamento da execução

- O código roda no namespace do notebook, como uma célula comum: variáveis,
  imports e outras magics (`%time`, `!pip`, ...) funcionam normalmente.
- Se o código levantar um erro, o traceback aparece e a célula **falha**: o
  "Run All" para ali, como em qualquer outra célula (desde a versão 0.4.0).

## Texto: tags de célula

Células Markdown não passam pelo kernel, então são marcadas com **tags de
célula**:

| Tag | Significado |
|---|---|
| `ai-generated` | redigido pela IA e revisado pelo autor |
| `ai-assisted` | redigido pelo autor e revisado com auxílio de IA |
| `ai-tool:<ferramenta>` | opcional, registra a ferramenta (ex.: `ai-tool:Claude Opus 5.5`) |
| `ai-use:<atividade>` | opcional, descreve em que a IA foi usada (ex.: `ai-use:tradução`) |

A tag `ai-use:` pode ser repetida, uma por atividade, já que tags de célula
não aceitam vírgula. No resumo, as atividades aparecem juntas na coluna "Uso".

### Como adicionar tags

- **JupyterLab / Notebook 7**: selecione a célula, abra o painel à direita
  (ícone de engrenagem, "Property Inspector") e adicione em "Cell Tags".
- **VS Code**: clique em `...` na barra da célula e escolha "Add Cell Tag"
  (requer a extensão Jupyter Cell Tags, instalada junto com a extensão
  Jupyter em versões recentes).
- **Google Colab**: o Colab não tem editor de tags. Edite o `.ipynb` em outro
  editor ou use só `%%ai_generated` nas células de código.

## Resumo: `%ai_disclosure_summary`

Tags não aparecem no notebook renderizado. Para torná-las visíveis, **salve o
notebook** e execute em uma célula de código:

```python
%ai_disclosure_summary
```

Exemplo de saída:

> ### Uso de IA neste notebook
>
> **Texto:** 2 célula(s) marcada(s).
>
> | Marcação | Ferramenta | Uso | Trecho |
> |---|---|---|---|
> | Gerado por IA | Claude Opus 5.5 | — | Introdução |
> | Assistido por IA | não informada | tradução; revisão | Conclusão |
>
> **Código:** 3 célula(s) gerada(s) com IA (Claude Code). Cada uma exibe o
> aviso e o prompt na própria saída.

A coluna "Uso" só aparece se alguma célula tiver a tag `ai-use:`. Tags que
começam com `ai-` mas não são reconhecidas (por exemplo, `ai-gen`) geram um
aviso, para pegar erros de digitação.

O notebook em execução é localizado automaticamente no VS Code e no Jupyter.
No Colab, o pacote tenta obter o notebook direto do front-end. Em outros
ambientes, ou se a detecção falhar, informe o caminho:

```python
%ai_disclosure_summary caminho/do/notebook.ipynb
```

O resumo também está disponível como função, retornando o Markdown como
string (útil em scripts ou para gerar um anexo):

```python
from ai_disclosure_magic import summary

print(summary("caminho/do/notebook.ipynb"))
```

## Limitações

- **O resumo é lido do arquivo salvo.** Tags adicionadas depois do último
  salvamento não entram.
- **É uma declaração, não uma verificação.** O pacote registra o que o autor
  declara; ele não detecta texto ou código gerado por IA.
- **Uma ferramenta por célula de texto.** Se houver várias tags `ai-tool:`, só
  a primeira é usada.
- **Mensagens em português.** As saídas ainda não são traduzidas.

## Desenvolvimento

```bash
git clone https://github.com/mrcsvg/ai-disclosure-magic.git
cd ai-disclosure-magic
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest              # testes (inclui execução real em um kernel Jupyter)
ruff check .        # lint
ruff format .       # formatação
```

Contribuições são bem-vindas: abra uma issue para discutir mudanças maiores.
Para publicar uma versão, veja [RELEASING.md](RELEASING.md).

## Declaração de uso de IA

No espírito do próprio pacote: a suíte de testes, a configuração de CI e
publicação e parte desta documentação foram redigidas com auxílio do
Claude Code (Claude Opus 5.5) e revisadas pelo autor.

## English quick start

`ai-disclosure-magic` provides IPython magics to declare AI use in Jupyter
notebooks. Output messages are currently in Portuguese.

```python
%load_ext ai_disclosure_magic
```

```python
%%ai_generated Claude Code | plot a histogram of the age column
df["age"].hist()
```

The cell output shows a "🤖 Gerado por IA" (AI-generated) banner with the tool
and prompt, then runs the code normally. Long prompts can go in a leading
`# prompt:` comment block.

For Markdown cells, add the cell tags `ai-generated` (written by AI, reviewed
by the author) or `ai-assisted` (written by the author, revised with AI),
plus optional `ai-tool:<tool>` and `ai-use:<activity>`. Then save the
notebook and run `%ai_disclosure_summary` to render a table of every
declared AI use.

## Licença

[MIT](LICENSE)
