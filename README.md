# Tecnologia, dados e IA na gestão

Livro em Quarto que também é a apresentação. Ler: <https://tadeugomes.github.io/decc0294-tic-administracao/>

## Gerar

```bash
python renderizar.py          # livro e apresentação em docs/
python cenas/renderizar.py    # refaz os vídeos (Blender 5.2 e ffmpeg)
```

## Onde está cada coisa

| Pasta | Conteúdo |
|---|---|
| `capitulos/` | um arquivo por capítulo, fonte do livro e da apresentação |
| `cenas/` | scripts Python do Blender |
| `midia/` | vídeos e imagens geradas |
| `dados/`, `desafios/` | arquivos fictícios dos casos e dos desafios |
| `tema/` | cores, tipografia e ajustes da apresentação |
| `proposta/` | proposta didática e divisão dos capítulos |

## Regras de escrita

- O mesmo texto é lido e projetado: cada seção `##` cabe em uma tela e se explica sozinha.
- Sem datas de aula, tempos, turma ou anotações para quem ensina.
- Nomes e versões de modelos não entram nos capítulos.
- Toda definição tem fonte. Todo gráfico, tabela ou animação tem fonte.
- A cor diz quem age: azul a máquina, âmbar a pessoa, coral o risco, verde o conferido.

`ferramentas/verificar.py` confere as três primeiras regras.

## Material anterior

O material da DECC0294 de 2026.2 (slides, roteiros, scripts e programa) está na tag
[`arquivo/decc0294-2026-2`](https://github.com/tadeugomes/decc0294-tic-administracao/tree/arquivo/decc0294-2026-2).

## Licença

[CC BY 4.0](LICENSE).
