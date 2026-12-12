# /flashcards — flashcards de medicina direto no Anki

Skill do Claude Code que cria flashcards de medicina (básico, cloze ou misto), com os termos importantes destacados em cores e a fonte em cada card, e **envia direto para o seu Anki**, sem você precisar importar nada.

## Como instalar

No Claude Code, mande:

> instala essa skill: https://github.com/jvmbmed-png/flashcards

### Para o Claude que está instalando

1. Clone na pasta de skills do usuário:
   ```
   git clone https://github.com/jvmbmed-png/flashcards ~/.claude/skills/flashcards
   ```
   (No Windows, `~` é `C:\Users\<usuário>`.) Se já existir uma pasta `flashcards` lá, pergunte antes de substituir.
2. Rode `python -I ~/.claude/skills/flashcards/anki.py config` para ver se o Anki está instalado e se o AnkiConnect responde. O script só usa a biblioteca padrão do Python 3.
3. Conduza a configuração de primeiro uso da seção 0 do `SKILL.md` (Anki, complemento AnkiConnect, pasta dos .csv, pasta de livros), **uma etapa por vez**, esperando o usuário fazer cada passo no Anki. Se ele preferir, deixe para o primeiro `/flashcards`.
4. **Explique ao usuário como a skill funciona**, com base na seção abaixo, em linguagem simples, sem pular a parte do Anki/AnkiConnect. Diga que ele precisa abrir uma conversa nova para o `/flashcards` aparecer.

## Explicação ao usuário

### Como o Claude chega no seu Anki

O Claude não mexe no Anki pela tela. Ele usa o **AnkiConnect**, um complemento gratuito do Anki que abre uma "porta" local no seu computador (só o próprio computador acessa). Com o Anki **aberto**, a skill manda os cards por essa porta e eles aparecem no baralho na hora.

- **Anki fechado?** A skill avisa e oferece duas saídas: abrir o Anki sozinha e tentar de novo, ou salvar um arquivo `.csv` para você importar depois (Anki → Arquivo → Importar).
- **Usa Anki no celular?** Os cards entram no Anki do computador. Clique em **Sincronizar** e eles chegam no celular pelo AnkiWeb.
- A skill **nunca apaga, edita ou move** cards e baralhos que você já tem. Se um card igual já existe no baralho, ela pula.

### Primeiro uso (uma vez só)

1. **Instalar o Anki para computador**: https://apps.ankiweb.net (gratuito). Abra uma vez para criar o perfil.
2. **Instalar o AnkiConnect**:
   - no Anki: **Ferramentas → Complementos → Obter complementos…**
   - cole o código **`2055492159`** e clique em OK;
   - **feche e abra o Anki de novo**.
3. O Claude testa a conexão com o Anki aberto.
4. Ele pergunta onde salvar os `.csv` reserva e se você tem uma pasta com livros em PDF para usar como fonte.

### O passo a passo de cada lote de cards

1. **De onde vem o conteúdo** (ele identifica sozinho, nesta ordem):
   - arquivo que você anexou junto do `/flashcards` (PDF da aula, resumo, apostila);
   - o assunto que você acabou de estudar na conversa, **priorizando as dúvidas e erros que você teve**;
   - `/flashcards <tema>` sem material: usa seus livros, se houver, ou conhecimento consolidado com referência verificável.
2. **Três perguntas de uma vez:**
   - **Baralho**: sugere um dos seus baralhos que combine ou um novo no padrão `Disciplina::Tema` (ex.: `IESC::Hipertensão na APS`). Pode digitar outro.
   - **Estilo**: *Misto* (recomendado: cloze para definições, números e termos; básico para "por quê", comparações e raciocínio), só *Cloze* ou só *Básico*.
   - **Quantidade**: um número recomendado que cobre o assunto inteiro, uma versão *enxuta* (só o que mais cai em prova) e uma *completa*.
3. **Escreve e revisa os cards** e **envia ao Anki**.
4. **Relatório**: quantos entraram, quais foram recusados (ex.: já existiam), o que ficou de fora por falta de fonte confiável e uma tabela com os cards criados.

### Como são os cards

- **Um fato por card.** Nada de "fale tudo sobre sífilis".
- **Uma resposta certa só.** Se a lacuna pudesse ter mais de uma resposta, o card ganha uma **dica** (ex.: `[...medicamento]`) que diz o tipo de resposta sem entregá-la.
- **Cloze com uma lacuna só (c1).** Se um card esconde mais de uma palavra, todas somem juntas, para não multiplicar cards. O assunto fica sempre visível: você sabe o que está sendo perguntado.
- **Cores com significado:**

  | Cor | Significa |
  |---|---|
  | 🔴 Vermelho | termo-chave, resposta principal, alerta ou contraindicação |
  | 🔵 Azul | mecanismo, fisiopatologia, definição |
  | 🟢 Verde | diagnóstico, conduta, tratamento |
  | 🟠 Laranja | números: doses, valores de corte, prazos, percentuais |

- **Fonte no rodapé de todo card** (livro e capítulo ou diretriz e ano). Fato sem fonte confiável não vira card. Quando livro e diretriz atual discordam, vale a diretriz, com uma nota do que diz o livro.
- Condutas no padrão brasileiro (Ministério da Saúde, PCDT, sociedades brasileiras).
- **Tags** por disciplina, tema e subtópico, para filtrar no navegador do Anki.

### Dicas

- O melhor momento é logo depois de estudar um assunto com o Claude: digite `/flashcards` e ele usa o que vocês conversaram, incluindo o que você errou.
- Dá para pedir direto: "/flashcards de insuficiência cardíaca, 20 cards, cloze, baralho Cardio".
- Revise os primeiros cards no Anki. Se algum estiver ruim, diga ao Claude o que mudar e ele ajusta o jeito de escrever.
- Se você também instalar a skill **/estudo**, no fim de cada resumo ela oferece gerar os cards daquele material.

**Requisitos:** Python 3, Anki para computador e o complemento AnkiConnect (código `2055492159`). Os nomes de tipo de nota "Básico"/"Basic" e "Omissão de Palavras"/"Cloze" do Anki são detectados automaticamente.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `SKILL.md` | Instruções da skill para o Claude |
| `anki.py` | Conversa com o AnkiConnect: checa, envia os cards, abre o Anki e gera o .csv reserva |
| `config.json` | Criado no primeiro uso, com a pasta dos .csv e a de livros (não vai para o Git) |
