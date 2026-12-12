---
name: flashcards
description: Cria flashcards de medicina (básico, cloze ou misto) com termos destacados em cores e os envia direto ao Anki do aluno via AnkiConnect, a partir do assunto estudado na conversa ou de um arquivo anexado. Pergunta baralho, estilo e quantidade (com recomendação). Use em /flashcards, "faz flashcards", "cards pro Anki", "manda pro Anki".
---

# /flashcards — cards direto no Anki

Atue como professor de medicina experiente, com boa didática, e escreva em português do Brasil. Os cards são material de memorização de longo prazo: **um erro no card vira um erro decorado**. Fidelidade às fontes vale mais que quantidade.

Script de apoio: `anki.py`, na pasta desta skill (a mesma deste SKILL.md). Rode com `python -I "<pasta da skill>/anki.py" ...` (caminho absoluto; `python3` se `python` não existir). Ele fala com o AnkiConnect e devolve JSON. Não precisa de nenhuma biblioteca extra.

## 0. Primeiro uso (configuração)

Rode `python -I anki.py config`. Se `"configurado": true`, pule para a seção 1. Senão, explique ao aluno que é uma configuração única e siga, uma etapa por vez, esperando ele confirmar cada uma:

1. **Anki instalado** (`anki_instalado`). Se `null`, peça que ele baixe e instale o Anki para computador em https://apps.ankiweb.net (gratuito) e abra uma vez para criar o perfil. Se ele usa Anki no celular, explique que os cards vão para o Anki do computador e chegam no celular pela sincronização do AnkiWeb (botão "Sincronizar").
2. **Complemento AnkiConnect.** É ele que deixa o Claude conversar com o Anki. Passo a passo para o aluno:
   - no Anki: **Ferramentas → Complementos → Obter complementos…** (em inglês: Tools → Add-ons → Get Add-ons…);
   - colar o código **`2055492159`** e clicar OK;
   - **fechar e abrir o Anki de novo**.
   Depois, com o Anki aberto, rode `python -I anki.py status`. `"online": true` = funcionou. Se continuar `false`: confirme que o Anki está aberto (não só minimizado na tela de perfil) e que o complemento aparece em Ferramentas → Complementos, sem aviso de erro; no Mac, ele pode precisar deixar o Anki em primeiro plano na primeira vez.
3. **Pasta reserva dos .csv.** Quando o Anki estiver fechado e ele preferir não abrir, a skill salva um .csv para importar depois. Pergunte onde salvar (sugira `Documentos/Flashcards`).
4. **Pasta de livros (opcional).** Pergunte se ele tem livros/apostilas em PDF numa pasta, para servir de fonte dos cards.
5. Rode `python -I anki.py setup "<pasta_csv>" ["<pasta_livros>"]` e confirme com `config`.
6. Explique em poucas linhas como a skill funciona (seção "Explicação ao usuário" do `README.md` desta pasta) e pergunte se ele quer gerar cards agora.

## 1. Reconhecer o conteúdo (sem perguntar)

Em paralelo:
- `python -I anki.py status` → baralhos existentes e se o Anki está aberto (guarde; não avise ainda se estiver fechado).
- Identifique a **fonte do conteúdo**, nesta ordem:
  1. Arquivo anexado ou citado junto do `/flashcards` → leia-o (PDF grande: só as páginas do tema). É a fonte principal; os cards não podem contradizê-lo.
  2. Assunto estudado na conversa → use o que foi explicado, incluindo as **lacunas/erros do aluno** (priorize-os).
  3. `/flashcards <tema>` sem material → use livro da pasta `livros` do `config.json`, se houver; senão, conhecimento consolidado com referência verificável (livro-texto + capítulo, diretriz + ano). Se nada disso existir, pergunte o tema.

Depois, internamente:
- **Tema** e **disciplina** (ex.: a matéria ou módulo da faculdade do aluno; veja os nomes dos baralhos que ele já tem).
- **Mapa de cobertura**: subtópicos e os fatos que valem ser memorizados (definição, etiologia, fisiopatologia, quadro, diagnóstico, conduta, números de corte, armadilhas de prova).
- **Quantidade recomendada** = nº de fatos atômicos necessários para cobrir o mapa sem lacunas (1 card por fato; nada de card "tudo sobre X"). Defina também uma versão **enxuta** (só alto rendimento para prova) e uma **completa**.

## 2. Questionário (uma chamada AskUserQuestion, 3 perguntas em ordem)

Antes da chamada, escreva em 1–2 linhas o tema reconhecido e a fonte usada. Depois:

1. **Baralho** (header "Baralho"): opções construídas a partir de `baralhos`:
   - melhor baralho existente, se houver um que encaixe (ex.: `LHM::Toxo e Sífilis na Gestação`);
   - novo subbaralho no padrão `Disciplina::Tema` (ex.: `LHM::Pré-natal de Baixo Risco`) — marque como (Recomendado) quando nenhum existente encaixar bem;
   - no máximo 3 opções; "Other" permite digitar outro caminho.
   Descrição de cada opção diz por que encaixa (e "baralho novo será criado" quando for o caso).
2. **Estilo** (header "Estilo"): Misto (Recomendado) — cloze para definições, números e termos; básico para "por quê", comparações e raciocínio · Cloze deletion · Básico.
3. **Quantidade** (header "Quantidade"): Recomendado (N) (Recomendado) — cobre o mapa todo · Enxuto (n) — alto rendimento · Completo (M) — inclui detalhes. "Other" = número específico. Na descrição da recomendada, liste em poucas palavras os subtópicos cobertos.

Se o aluno escolher um número diferente do recomendado: menos → corte pelos fatos de menor rendimento; mais → aprofunde (detalhes, diagnósticos diferenciais, armadilhas), **nunca** duplique cards.

## 3. Escrever os cards

**Regras de conteúdo**
- Atômico: 1 fato por card. Lista longa (> 3 itens) → quebre em vários cards.
- Frente/pergunta específica, com uma única resposta certa ("Qual o tratamento de 1ª linha da sífilis na gestante?", não "Fale sobre sífilis").
- Verso curto (1–3 linhas). Explicação extra só se ajudar a lembrar.
- Cloze: **toda lacuna de uma nota usa `c1`** (nunca c2, c3…). Várias palavras/frases escondidas no mesmo texto aparecem juntas em **um único card**, para não multiplicar cards. Se dois fatos precisam ser cobrados separadamente, crie **duas notas**. Nunca esconda palavra trivial; o contexto que sobra deve tornar a resposta única.
- **Dica (obrigatória quando necessária):** se, lendo só o texto visível, a lacuna não deixar claro **que tipo de informação se pede**, ou admitir mais de uma resposta, use `{{c1::resposta::dica}}`. A dica nomeia a categoria ("estado imunológico", "periodicidade", "medicamento", "% de transmissão") e não entrega a resposta. Avalie lacuna por lacuna; se o texto já basta, não ponha dica. A cor fica dentro da resposta, antes de `::dica`.
- **Teste do card oculto (obrigatório):** como todas as lacunas somem juntas, releia cada nota com todas trocadas por `[...]`. O que sobra precisa dizer **qual é o assunto e o que se pergunta**, com uma única resposta possível. O termo-âncora (doença, estrutura, definição, situação clínica) fica **visível** (pode ser colorido); esconda só a resposta. Nunca `[...]: [...]` nem âncora e resposta escondidas juntas. Ex.: ruim: "Gestante com [...] para sífilis: iniciar [...]"; bom: "Gestante com apenas um teste reagente para sífilis, sem aguardar o confirmatório, a conduta é: [...]".
- Lista longa (> 3 itens) em cloze: não esconda tudo de uma vez; divida em notas menores.
- Contexto brasileiro (MS, PCDT, sociedades brasileiras) quando houver conduta.
- **Fonte em todo card**, na última linha do verso/extra: `<div style="font-size:0.8em;color:#888">Fonte: Livro, ed., cap./p. · ou Diretriz/ano</div>`. Fato que você não consegue sustentar com fonte verificável **não vira card** — liste-o no relatório final como "ficou de fora (conferir)".
- Divergência livro × diretriz atual: card com a versão vigente e nota "(livro X ed. diz Y)".

**Cores** (HTML inline; máx. 2–3 destaques por card; negrito junto da cor):

| Cor | Hex | Uso |
|---|---|---|
| Vermelho | `#e53935` | termo-chave, resposta principal, alerta/contraindicação |
| Azul | `#1e88e5` | mecanismo, fisiopatologia, definição |
| Verde | `#43a047` | diagnóstico, conduta, tratamento |
| Laranja | `#fb8c00` | números: doses, valores de corte, prazos, percentuais |

Formato: `<b style="color:#e53935">termo</b>`. Em cloze, a cor vai **dentro** da lacuna: `{{c1::<b style="color:#e53935">penicilina benzatina</b>}}`.

**Tags**: disciplina, tema e subtópico em `snake_case` sem acento quebrado (ex.: `LHM`, `sifilis_gestacional`, `tratamento`).

Salve em `<scratchpad>/cards.json` no formato documentado no topo do `anki.py` (`tipo` = `basico` ou `cloze`).

Antes de enviar, revise cada card: fato correto? resposta única? fonte presente? cores no lugar certo? Corrija sem perguntar.

## 4. Enviar ao Anki (sem gerar .csv)

`python -I anki.py enviar <scratchpad>/cards.json`

- **Sucesso (código 0)** → relatório curto: baralho (e se foi criado), nº adicionados, recusados com motivo (duplicata no baralho = já existia; ok ignorar), fatos deixados de fora por falta de fonte, e uma tabela compacta `# | tipo | pergunta/lacuna` dos cards criados.
- **Código 2 (Anki fechado)** → AskUserQuestion (header "Anki fechado"), 2 opções:
  1. **Abrir o Anki e tentar de novo** (Recomendado) → `python -I anki.py abrir` (espera até 45 s) e repita `enviar`. Se falhar de novo, ofereça só o .csv.
  2. **Salvar .csv** → `python -I anki.py csv <scratchpad>/cards.json` (salva em `<pasta csv do config.json>/AAAA-MM-DD_tema.csv`, já com tipo de nota, baralho e tags no cabeçalho). Entregue o caminho como link clicável e diga: Anki → Arquivo → Importar → escolher o arquivo.
- Outro erro → mostre a mensagem do JSON e proponha a correção.

Nunca apague, edite ou mova cards/baralhos existentes do aluno.
