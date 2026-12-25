# Tecnologia, dados e IA na gestão

Livro em Quarto que também é a apresentação. Ler: <https://tadeugomes.github.io/decc0294-tic-administracao/>

## Gerar

```bash
python renderizar.py          # livro e apresentação em docs/
python cenas/renderizar.py    # gera capas, ícones e vídeos que faltarem (Blender 5.2 e ffmpeg)
python cenas/renderizar.py --tudo
python ferramentas/conferir_capitulo.py <capitulo> <pasta-temporaria>   # telas, imagens e celular
```

## Onde está cada coisa

| Pasta | Conteúdo |
|---|---|
| `capitulos/` | um arquivo por capítulo, fonte do livro e da apresentação |
| `cenas/` | scripts do Blender: objetos comuns, capas e animações |
| `midia/` | capas, ícones e vídeos gerados |
| `dados/`, `desafios/` | arquivos fictícios dos casos e dos desafios |
| `tema/` | cores, tipografia e ajustes da apresentação |
| `proposta/` | proposta didática e divisão dos capítulos |
| `ferramentas/` | conferências, guia de autoria dos capítulos e guia das atividades práticas |

## Regras de escrita

- O mesmo texto é lido e projetado: cada seção `##` cabe em uma tela e se explica sozinha.
- Sem datas de aula, tempos, turma ou anotações para quem ensina.
- Nomes e versões de modelos só entram no apêndice de estado atual, com fonte e data de acesso.
- Toda definição tem fonte. Todo gráfico, tabela ou animação tem fonte.
- A cor diz quem age: azul a máquina, âmbar a pessoa, coral o risco, verde o conferido.

`ferramentas/verificar.py` confere a segunda e a terceira regras; `conferir_capitulo.py`, a primeira.
O padrão completo está em [`ferramentas/guia-de-autoria.md`](ferramentas/guia-de-autoria.md).

## Atividades práticas

O apêndice tem quinze laboratórios (`capitulos/atividade-NN.qmd`), um por capítulo e um para a oficina, com os
arquivos em `desafios/atividade-NN/`. Padrão em [`ferramentas/guia-de-atividades.md`](ferramentas/guia-de-atividades.md).

## Material anterior

O material da DECC0294 de 2026.2 (slides, roteiros, scripts e programa) está na tag
[`arquivo/decc0294-2026-2`](https://github.com/tadeugomes/decc0294-tic-administracao/tree/arquivo/decc0294-2026-2).

## Licença

[CC BY 4.0](LICENSE).
