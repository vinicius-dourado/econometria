# Laboratório de econometria

Repositório para replicar artigos científicos e exercícios do livro de Wooldridge, em Python.

## Organização

- `artigos/<autores-ano-tema>/`: uma pasta por artigo replicado.
- `wooldridge/<capitulo-exercicio>/`: uma pasta por exercício do livro.

O laboratório é feito para quem está aprendendo econometria. Cada pasta tem:

- `README.md`: referência, origem dos dados, especificações e status da replicação;
- `GUIA.md`: guia didático que usa o exemplo replicado para ensinar os métodos, com exercícios;
- `codigo/`: scripts da replicação e das lições do guia;
- `resultados/`: tabelas e figuras geradas. Os dados brutos ficam em `dados/` e não vão para o Git quando a licença não permite redistribuição.

## Ambiente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Replicações

| Pasta | Referência | Métodos ensinados | Status |
|---|---|---|---|
| [artigos/botelho-madeira-rangel-2015-discriminacao-notas](artigos/botelho-madeira-rangel-2015-discriminacao-notas) | Botelho, Madeira e Rangel (2015), *Racial Discrimination in Grading: Evidence from Brazil*, AEJ: Applied | Viés de variável omitida, efeitos fixos, cluster, erro de medida, IV/GMM, probabilidade linear, interações e placebos ([guia](artigos/botelho-madeira-rangel-2015-discriminacao-notas/GUIA.md)) | Replicado |
