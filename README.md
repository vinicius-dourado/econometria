# Laboratório de econometria

Repositório para replicar artigos científicos e exercícios do livro de Wooldridge, em Python.

## Organização

- `artigos/<autores-ano-tema>/`: uma pasta por artigo replicado.
- `wooldridge/<capitulo-exercicio>/`: uma pasta por exercício do livro.

Cada pasta tem seu próprio `README.md` (referência, origem dos dados, especificações e status da replicação), uma pasta `codigo/` e uma pasta `resultados/`. Os dados brutos ficam em `dados/` e não vão para o Git quando a licença não permite redistribuição.

## Ambiente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Replicações

| Pasta | Referência | Status |
|---|---|---|
| [artigos/botelho-madeira-rangel-2015-discriminacao-notas](artigos/botelho-madeira-rangel-2015-discriminacao-notas) | Botelho, Madeira e Rangel (2015), *Racial Discrimination in Grading: Evidence from Brazil*, AEJ: Applied | Aguardando dados |
