# Guia das atividades práticas (apêndice)

Cada capítulo teórico tem um laboratório no apêndice. Regra central: **cada momento teórico do capítulo é
testado em código**, com o opencode escrevendo e executando Python e a pessoa prevendo, conferindo e decidindo.
Leia também `ferramentas/guia-de-autoria.md` (texto, visual, fontes e conferência valem aqui).

## Mapa (atividade, capítulo, o que o código testa)

| Nº | Capítulo | Momentos teóricos → teste em código |
|----|----------|-------------------------------------|
| 01 | oficina | permissão de origem x `ask`; primeiro script (totais de cotações) conferido à mão; versão gravada, estrago provocado e recuperado em *Changes > Discard*; Python instalado |
| 02 | trabalho-tarefas-agentes | cargo = tarefas com horas; automatizar x apoiar; três destinos e as quatro perguntas viram regras explícitas em código; exposição não é substituição (horas expostas x horas liberadas descontada a conferência); fronteira irregular (tarefa que o código faz sempre igual x tarefa de julgamento) |
| 03 | como-funciona | token (cortar e contar); modelo de bigramas treinado num corpus curto = próxima palavra por probabilidade; temperatura (sortear 100 vezes com semente); treinamento (mudar o corpus muda a resposta); contexto (só a última palavra confunde "banco"); por que erra (responde mesmo sem ter visto) |
| 04 | do-chat-ao-agente | ferramenta = função que o agente chama; ciclo ler, agir, observar registrado passo a passo; três níveis de permissão (`allow`, `ask`, `deny` sobre arquivos de origem); quando não usar agente (o script repete igual; duas respostas em conversa podem variar) |
| 05 | delegar | pedido de quatro partes; critério conferível escrito como teste; contexto medido por script (tamanho de cada arquivo, o que entra); AGENTS.md; habilidade em `.opencode/skills/`; passos com parada |
| 06 | conferir | caso de teste nos limites; script com defeito que os casos precisam pegar; o que a amostra garante (simulação com semente); cada erro tem sua conferência (soma refeita, citação procurada no arquivo); quem corrige o teste |
| 07 | automatizar | API (servidor local em Python, incluído na pasta); MCP (só o conceito); fluxo fixo; regra fixa x modelo; ponto de aprovação antes do passo irreversível; custo por resposta calculado |
| 08 | proteger | instrução escondida num documento (observar e barrar); barreira por permissão `deny`; achar dado pessoal com script (CPF falso); código no lugar do nome não basta (contar pessoas únicas por cidade+ano+…); base mínima; prazo de comunicação contado em dias úteis |
| 09 | consulta | SQL de verdade com `sqlite3`: chave; junção interna x esquerda; junção que multiplica; três contagens; agrupamento por região |
| 10 | explorar | média x mediana; dispersão; um ponto por caso (SVG gerado por código); eixo cortado x eixo no zero; título que diz a conclusão |
| 11 | prever | treino e teste; modelo que decora (100% no treino, ruim no teste); linha de base; matriz de quatro resultados; custo de cada erro; corte; coluna que vem do futuro |
| 12 | escala | livro de códigos; sorteio com semente; regra por palavra-chave x agente x pessoa; concordância; kappa; margem da amostra |
| 13 | decidir | critério e peso antes de abrir as propostas; matriz calculada; varredura de pesos (sensibilidade); primeiro número que puxa a resposta (duas sessões); devolutiva assinada |
| 14 | produto | história e critério de aceite viram testes **antes** do produto; ciclo curto (versão 1, depois 2); página ou função que recusa o dado errado; teste com outra pessoa |
| 15 | integrar | um `refazer.py` que roda tudo de novo; caminho feliz x dado errado; procurar dado pessoal e senha antes de abrir a pasta; LEIA-ME que outra pessoa segue; banca de um colega |

Ajuste os testes se o capítulo disser outra coisa: **o capítulo manda**. Leia-o inteiro antes de escrever a atividade,
use os mesmos termos, as mesmas regras e as mesmas fontes, e não repita os dados do "Desafio" do capítulo.

## Arquivos de cada atividade NN

- `capitulos/atividade-NN.qmd` — página do livro e apresentação.
- `desafios/atividade-NN/` — só arquivos na raiz da pasta (o zip ignora subpastas): `LEIA-ME.md`, `opencode.json`
  (copie de `desafios/oficina/opencode.json`; acrescente regras se a atividade testar permissão), `registro.md`,
  dados fictícios pequenos e `conferir.py`. Só biblioteca padrão do Python.

A pessoa mantém **um único repositório** (`laboratorio-ia`), copia para dentro dele a pasta `atividade-NN` e abre
**essa pasta** no opencode. Toda versão começa com `Atividade NN:` (ex.: `Atividade 05: arquivos iniciais`).

## Anatomia da página (7 a 10 telas)

Front matter e bloco inicial (troque NN, o título e o slug do capítulo; a capa é a do capítulo):

```
---
title: "Atividade NN: <título curto>"
subtitle: "Laboratório do capítulo <Título do capítulo>"
title-slide-attributes:
  data-background-image: ../midia/capas/<slug-do-capitulo>.jpg
  data-background-size: cover
---

::: {.content-visible unless-format="revealjs"}
![](../midia/capas/<slug-do-capitulo>.jpg){.capa fig-alt="<descreva a capa>"}

[Apresentar esta atividade](../apresentacao/capitulos/atividade-NN.html){.botao}
[Ler o capítulo](<slug-do-capitulo>.qmd){.botao}
:::
```

Telas, cada uma um `##`:

1. `## O que o código vai testar` — tabela de duas colunas: conceito do capítulo | o que você verá no código.
2. `## Preparar a pasta` — `.fluxo` com 3 ou 4 passos; link `../desafios/atividade-NN.zip`; versão inicial.
3. Três a cinco telas `## Teste 1: <conceito>` … — cada uma com: uma frase do conceito (a definição do capítulo,
   com a mesma fonte); **Preveja** (pergunta fechada, antes de rodar); o pedido ao agente em bloco copiável:

   ````
   ::: {.pedido}
   ```text
   Escreva em um arquivo ... e execute. Antes de gravar, mostre o código.
   ```
   :::
   ````

   depois **Confira** (o número ou comportamento esperado, obtido por você ao resolver a atividade; o que a
   pessoa refaz à mão) e, quando couber, **Se der diferente**. Quando o resultado depende do modelo (não é
   determinístico), diga isso e peça para registrar o que aconteceu, sem prometer um comportamento.
   Se o texto não couber numa tela (1280x720), divida em duas.
4. `## Atenção` (ou integrada a um teste) — o erro concreto desta prática e o mecanismo.
5. `## Entrega` — o que fica na pasta, `.destaque` com o critério (`conferir.py` responde "Confere"), versão final
   no GitHub Desktop e a **decisão de gestão** que a pessoa escreve em `registro.md`.

Visual: ícones, `.cartoes`, `.fluxo`, `.versus`, `.numeros`; nada de duas telas seguidas só de parágrafos.
Telas `.pergunta` ou `.palco` são opcionais. Sem tela de referências se não houver fonte nova além das do capítulo;
nesse caso escreva a fonte curta sob a definição (`::: {.fonte}`), igual à do capítulo.
Não use as palavras proibidas pelo `verificar.py` (encontro, minutos, semestre, turma, professor, docente,
nome de modelo).

## `registro.md`

Um título `## Teste N` por teste, com as linhas `Previ:` e `Vi:`, e ao final `## Decisão` (o que muda na gestão).
As linhas vêm vazias. O `conferir.py` recusa linha vazia.

## `conferir.py`

Verifica os arquivos que a pessoa e o agente produziram, com os números recalculados a partir dos dados (não
copie gabarito em texto claro quando puder recalcular), aceita `,` e `;` como separador de CSV e vírgula
decimal, não quebra com arquivo ausente ou malformado (mensagem em português que diz o que fazer), e nunca
exige um comportamento específico do modelo. Use este bloco para o registro e as versões:

```python
def conferir_registro(testes):
    caminho = PASTA / "registro.md"
    if not caminho.exists():
        return ["Falta o registro.md nesta pasta."]
    texto = caminho.read_text(encoding="utf-8-sig", errors="replace")
    falhas = []
    preenchidas = lambda rotulo: len(re.findall(rf"^[ \t>*-]*{rotulo}:\**[ \t]*\S", texto, re.M))
    if preenchidas("Previ") < testes or preenchidas("Vi") < testes:
        falhas.append(f"No registro.md, preencha 'Previ:' e 'Vi:' nos {testes} testes.")
    decisao = re.split(r"^## +Decisão.*$", texto, flags=re.M)
    if len(decisao) < 2 or len(decisao[-1].split()) < 8:
        falhas.append("No registro.md, escreva a decisão em '## Decisão' (ao menos uma frase).")
    return falhas


def conferir_versoes(numero):
    for pasta in (PASTA, *PASTA.parents):
        registro = pasta / ".git" / "logs" / "HEAD"
        if registro.exists():
            linhas = registro.read_text(encoding="utf-8", errors="replace")
            feitas = re.findall(rf"\tcommit[^:\n]*:\s*atividade\s*0?{numero}\b", linhas, re.I)
            if len(feitas) >= 2:
                return []
            return [f"Grave duas versões que comecem por 'Atividade {numero:02d}:' (a inicial e a conferida)."]
    if any((pasta / ".git").exists() for pasta in (PASTA, *PASTA.parents)):
        return [f"Ainda não há versão gravada. Grave duas versões que comecem por 'Atividade {numero:02d}:'."]
    return ["A pasta não está num repositório. Copie-a para dentro do seu repositório laboratorio-ia."]
```

Termina com `print("Confere: ...")` e código 0, ou a lista de falhas e código 1
(`sys.stdout.reconfigure(encoding="utf-8")` quando existir).

## Teste obrigatório antes de entregar

Para cada atividade, escreva `<scratch>/solucoes/atividade-NN/resolver.py`, que recebe como argumento uma cópia
da pasta da atividade (já dentro de um repositório git temporário) e produz tudo o que a pessoa produziria:
arquivos, `registro.md` preenchido e as duas versões com `git commit`. Então:

1. copie `desafios/atividade-NN` para `<tmp>/laboratorio-ia/atividade-NN`, rode `git init` em `laboratorio-ia`;
2. rode `conferir.py` **antes** de resolver: deve falhar com mensagens claras, sem traceback;
3. rode `python resolver.py <pasta-copiada>` e depois `conferir.py`: deve responder "Confere";
4. confira que todo número escrito na página bate com o que o código calculou.

Nunca escreva solução dentro de `desafios/` (o repositório é público) e nunca rode a solução lá.

Depois: `python ferramentas/conferir_capitulo.py atividade-NN <pasta-temporaria>`, abra as folhas de contato e o
print do livro, corrija telas que estouram.

## Limites

Cada autor cria só os seus `capitulos/atividade-NN.qmd` e `desafios/atividade-NN/`. Não edite arquivos
compartilhados, não faça commit no projeto, não instale nada.
