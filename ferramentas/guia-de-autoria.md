# Guia de autoria dos capítulos

Modelo a seguir: `capitulos/do-chat-ao-agente.qmd` (leia inteiro, com `_simulador.qmd`).
O mesmo arquivo `.qmd` vira capítulo do livro e apresentação (reveal.js, 1280x720).

## Público e texto

- Estudantes de Administração sem programação; o material deve servir a outras disciplinas. Exemplos de gestão
  (compras, RH, vendas, estoque, atendimento, finanças), sempre com dados fictícios e números reais da conta.
- Português do Brasil, frases curtas, sem adjetivo promocional. O leitor é o estudante: o que o professor
  consulta é o que ele apresenta. Sem nota ao professor, sem marcação de tempo ou de turma ("encontro",
  "minutos", "semestre", "turma", "nesta aula"), sem nome ou versão de modelo (só no apêndice `estado-atual`).
- Ferramentas usadas na prática: opencode (aplicativo de desktop) e GitHub Desktop.

## Anatomia do capítulo (14 a 20 telas; cada `##` é uma tela)

1. Abertura: front matter com `title`, `subtitle`, `title-slide-attributes` (capa) e o bloco só do livro
   (imagem da capa + botão "Apresentar este capítulo"), como no modelo.
2. O caso: situação concreta, com números, e uma pergunta.
3. A aposta (`.pergunta`): o leitor prevê antes de ver; resposta em `<details>`.
4. A cena (`.palco`): animação ou experimento interativo.
5. Conceitos: definição formal com fonte → exemplo em administração → número concreto → decisão de gestão.
6. Pelo menos uma tela "Atenção" com o erro concreto e o mecanismo do erro.
7. Desafio com critério verificável (arquivos em `desafios/<slug>/`, se possível com `conferir.py`).
8. "Palavras deste capítulo" (glossário curto) e "Referências" (ABNT, `::: {.referencias}`).

Fio condutor do livro: Delegação, Descrição, Discernimento e Diligência (estrutura 4D de Dakan e Feller).
Só o capítulo `delegar` a apresenta como conceito (conferindo a fonte); os outros podem citá-la de passagem.

## Visual (exigência principal: estimulante)

- Nada de duas telas seguidas só com parágrafos. Prefira cartões com ícone, sequência, dois lados e números
  grandes. Tabela só para comparar três ou mais atributos.
- Cores com sentido fixo: azul = a máquina; âmbar = a pessoa decide; coral = risco; verde = conferido.
  Sempre acompanhadas de texto.
- Blocos prontos (veja `tema/comum.scss`): `.cartoes` (variações `.c-pessoa .c-risco .c-ok .c-violeta`),
  `.fluxo`, `.versus` (`.lado-pessoa .lado-risco .lado-ok .lado-violeta`), `.numeros` com `[123]{.numerao}`,
  `.lado` (texto e ícone), `.destaque` (`.decisao .atencao .conferido`), `.frase`, `.maquina .pessoa .risco .ok`.
- Telas escuras: `## Título {.palco background-color="#101a33"}` e `{.pergunta background-color="#101a33"}`.
- Ícones 3D prontos em `midia/icones/` (nomes em `cenas/objetos.py`, dicionário ICONES):
  `![](../midia/icones/lupa.png){alt=""}`.
- Fonte sob toda imagem, gráfico, tabela e cena (`::: {.fonte}`; "Elaboração própria." quando for o caso).
- Gráficos de dados são 2D (SVG escrito à mão ou gerado por JavaScript), nunca 3D.
- Não use células de código executável nem Mermaid.

## Experimentos interativos

HTML e JavaScript puros, sem bibliotecas externas, num arquivo `capitulos/_<slug>-nome.qmd` com bloco
```` ```{=html} ````, incluído por `{{< include _<slug>-nome.qmd >}}` (modelo: `_simulador.qmd`).
Ids prefixados pelo capítulo, código dentro de `(function () { ... })();`, classe `.sim` no contêiner,
`data-prevent-swipe` no contêiner quando houver arraste, funcionar com mouse, toque e teclado, caber na tela
(altura total da tela abaixo de 690 px) e em 390 px de largura no livro. Diga na fonte que é simulação.

## Capa (obrigatória) e animação (quando a relação espacial for o conteúdo)

- Capa: `cenas/capa_<slug_com_underscore>.py`, copiando a estrutura de `cenas/capa_do_chat_ao_agente.py`.
  Use `cenario_capa(parte)`; componha com os objetos de `cenas/objetos.py` (e outros que você criar no próprio
  script), mantendo tudo à direita (o terço esquerdo é do título). Cada capa deve ser reconhecível pelo tema.
  Gere com `python cenas/renderizar.py capa_<nome>` e ABRA a imagem `midia/capas/<slug>.jpg`; ajuste até ficar
  boa: nada cortado, nada sobreposto sem intenção, um elemento principal claro.
- Animação: `cenas/<nome>.py` (modelo: `conversa_e_agente.py`), `nova_cena(10 a 12)`, legendas com `texto()`,
  objetos grandes. Teste só alguns quadros, nunca o vídeo inteiro (demora muito):
  `SAIDA=<pasta-temporaria> "$LOCALAPPDATA/Programs/Blender/blender-5.2.6-windows-x64/blender.exe" -b --factory-startup --python-exit-code 1 -P cenas/<nome>.py -- --quadros 24,120,230`
  e abra os PNG. O vídeo completo será renderizado depois; no `.qmd` use o mesmo padrão `<video class="cena">`
  do modelo, apontando para `../midia/<nome-com-hifens>.mp4` e `.jpg`.

## Fontes

Cite somente o que você conferiu: referências que já estavam no material antigo (conferindo o que for citado
literalmente) ou páginas que você abriu. Nunca invente autor, ano, número, lei ou citação. Sem fonte
verificada, escreva a afirmação como elaboração própria ou retire-a. Norma e lei: artigo e texto oficial.

## Conferência

`python ferramentas/conferir_capitulo.py <slug> <pasta-temporaria>` gera o capítulo isolado e mostra as telas
que estouram (ESTOURA), imagens quebradas, erros de script, largura no celular e o resultado de `verificar.py`.
Abra as folhas de contato e o print do livro e corrija o que estiver feio, apertado ou vazio. A animação ainda
não renderizada aparece em "arquivos citados que faltam": é esperado.

## Limites

Não edite arquivos compartilhados (`tema/`, `cenas/comum.py`, `cenas/objetos.py`, `cenas/renderizar.py`,
`ferramentas/`, `renderizar.py`, `_quarto*.yml`, `index.qmd`, outros capítulos) e não faça commit: quem
coordena integra. Se faltar algo compartilhado, resolva localmente e relate.
