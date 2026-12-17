# SalesHelix: checklist para amanhã

Os itens abaixo dependem de você. O resumo do que fiz durante a noite está no fim do arquivo.

Nada foi mesclado. Tudo está no PR #15 (branch `claude/fase4-rodada1`), empilhado sobre os PRs #1 a #14.

## 1. Decisões de produto

- [ ] **Uploads (`/uploads`): correção do que expliquei antes.** Eu disse que qualquer pessoa com o link abria a imagem sem login. Testei de novo esta noite:
  - sem login, o endereço manda para a tela de login, antes e depois deste trabalho;
  - com um cookie falso qualquer, o arquivo abre.

  Por isso **o Instagram não consegue baixar a imagem por `helix.getsaleshelix.com/uploads/...` hoje**. O nadia-service deve estar entregando a imagem de outro jeito. Se isso se confirmar, dá para fechar os uploads de vez: só quem está logado e tem acesso ao cliente veria o arquivo, sem quebrar a publicação. É uma mudança pequena. Não mexi porque você decidiu deixar como está.
  - Para decidir: confirmar como o nadia-service manda a imagem ao Instagram.
- [ ] **Valores das regras de comissão:** `COMMISSION_RULES` e, se quiser regras por SDR, `COMMISSION_RULES_BY_USER`.
- [x] **Leads importados por CSV como "Fechado — Ganho":** você decidiu que não contam na comissão. A importação agora avisa quantos entraram assim.
- [x] **Peça aprovada sem data:** você decidiu manter em "Agendado" com o selo amarelo "Sem data".
- [x] **Cliente arquivado:** você decidiu que arquivar só tira o cliente do seletor. Feito no commit 936f7ea: o admin volta a mover e anotar os leads dele, e o SDR vinculado continua como antes. Um SDR que também tem um cliente ativo não vê os leads do arquivado no Kanban, porque não tem a visão "Todos".
- [x] **Chat de classificação do Orion:** feito. Ao escolher o setor, o chat mostra as categorias do setor e as gerais, as de transferência à parte e a opção de custo compartilhado.
- [ ] **"Modalidades do EVO"** em Configurar › Setores são gravadas, mas nada as usa. Decidir: ligar o recebível do EVO ao setor por elas, ou tirar o campo.
- [ ] **Possível duplicata no Orion.** O lançamento sai do P&L e do Fluxo de caixa; agora a importação avisa quando isso acontece. Só que o Orion não tem botão para dispensar a marcação (existe só em `/pessoal`). Hoje é raro, porque só a organização pessoal cria lançamento manual. Decidir se quer o botão em Transações.
- [ ] **Equipe:** a tela não cria nem configura Designer e Visualizador de cliente. O código diz que isso é escopo do MVP: hoje se faz por SQL.
- [ ] **Tracker:**
  - [x] campanha: renomear, pausar, reativar e arquivar pela tela. Campanha pausada ou arquivada desliga os links dela; reativar volta tudo como estava;
  - [x] telefone sem o 55: a tela agora avisa. Não completo sozinho porque "12…" pode ser DDD 12 ou um número de outro país;
  - [ ] pré-visualização de link (robô do WhatsApp e de redes sociais) ainda conta como clique quando usa GET. O HEAD já não conta;
  - [ ] "UTM Source" é só um rótulo e não entra no redirecionamento.

## 2. Antes de publicar (deploy)

- [ ] **Ordem dos PRs:** do #1 ao #15. A mesclagem depende do seu ok.
- [ ] **Migrations:** `DATABASE_URL="$DIRECT_URL" npx prisma migrate deploy`. Testei as 26 migrations num banco vazio e todas rodaram.
  - **Não usar `prisma migrate dev` nem `prisma db push` em produção.** O `schema.prisma` difere das migrations em detalhes (ON UPDATE de chaves estrangeiras, alguns defaults, um índice parcial que o schema não declara). Quase tudo já era assim antes. Com `migrate deploy` não há problema.
- [ ] **Contatos duplicados do Chatwoot** (PR #7). Antes da migration, rodar:
  `select "clientId","chatwootContactId",count(*) from "Lead" where "chatwootContactId" is not null group by 1,2 having count(*)>1;`
  Se houver duplicados, o índice novo não é criado.
- [ ] **nadia-service** (não tenho acesso a ele):
  - (PR #7) não pode mais fazer `upsert`/`ON CONFLICT` só por `chatwootContactId`;
  - (PR #6) se ele junta `hashtags` à legenda, os posts da IA saem com hashtags repetidas;
  - (PR #2) a prospecção precisa de `PROSPECTION_SERVICE_URL` (ou `NADIA_SERVICE_URL`).
- [ ] **Variáveis de ambiente:**
  - `IG_TOKEN_ENCRYPTION_KEY`, para salvar os tokens do Chatwoot por cliente;
  - `UPLOADS_DIR` numa pasta fora do build (ex.: `/opt/helix/uploads`), copiando para ela o conteúdo atual de `public/uploads`;
  - **`TRACKER_LINK_DOMAIN`**. Sem ela, o "Copiar link" do Tracker gera `link.getsaleshelix.com/SLUG`, mas o app não reconhece esse endereço e o visitante cai no login.
- [ ] **Uploads grandes:** vídeos de até 100 MB agora chegam ao app (antes parava em 10 MB). Se houver nginx ou outro proxy na frente, o limite dele precisa permitir 100 MB. O túnel da Cloudflare no plano gratuito para em 100 MB.
- [ ] **Trocar as senhas** que estiveram versionadas no git (PR #1).
- [ ] **Perfis do Orion:** se `CENTRAL_ACESSO_ENABLED=true` em produção, quem usa o Orion precisa de perfil na própria organização (PR #1).
- [ ] **Extratos com coluna D/C** importados antes desta correção gravaram débitos como receita. Reimportar cria duplicatas, então a limpeza é manual: apagar os lançamentos desses imports e importar de novo.
- [ ] **Políticas do banco** (PR #4): comparar `SELECT * FROM pg_policies WHERE tablename IN ('Lead','FollowUp');` com as migrations.
- [ ] **Telefones de leads:** os novos são gravados só com dígitos (DDD + número, sem +55), como os que vêm do Chatwoot. Os antigos continuam como estão, e a busca acha os dois formatos. Se quiser padronizar os antigos, é uma limpeza única que posso preparar.
- [ ] **Aviso conhecido no build:** "whole project traced (NFT)". Não quebra nada; o pacote de produção só fica maior.
- [ ] **Trocar a senha agora encerra as outras sessões** do usuário (antes elas continuavam valendo). Quem trocou continua logado. Bom avisar a equipe.

## 3. Pontos menores

Corrigidos no commit 69a0af8:
- o Inbox e a conversa do lead avisam quando o Chatwoot não responde;
- a busca do Kanban ignora acentos ("LUCIA" acha "Lúcia"), e `%` e `_` são texto comum;
- a gaveta do lead permite editar o valor estimado;
- o servidor recusa follow-up com data no passado;
- o upload confere o tipo real do arquivo pelo conteúdo;
- o CSV de leads mostra a linha certa mesmo com quebra de linha dentro de aspas;
- em Transações, "Alterar" numa linha de setor desativado abre com esse setor.

Ficaram:
- Nome e telefone do lead não são editados na gaveta. O nome se edita no Inbox; o telefone vem do Chatwoot.
- Arquivos enviados num modal cancelado ficam no disco.

## 4. Fora do meu alcance

- [ ] Revisão com o egm/elephant: só existe no seu Mac.

---

## O que fiz hoje (depois das suas respostas)

Commits 69a0af8, 9aecd27 e 7aabec0 no PR #15:
- os pontos menores da seção 3;
- o chat do Orion completo;
- as campanhas no Tracker;
- o aviso de leads "Ganho" importados por CSV.

**Como conferi:**
- 574 testes automáticos passando, sem erro de tipos;
- cada item testado no navegador com dados temporários, que depois apaguei:
  - **busca:** "LUCIA" acha "Lúcia";
  - **follow-up:** data passada recusada, nada gravado;
  - **Chatwoot fora do ar:** aviso na gaveta e no Inbox;
  - **CSV:** linha 6 apontada certo; aviso de Ganho;
  - **chat do Orion:** custo compartilhado e transferência gravados certos no banco;
  - **campanha:** pausada → link responde 404; reativada → volta a redirecionar;
  - **upload:** arquivo falso recusado;
  - **celular (390 px):** telas novas sem rolagem lateral.
- build de produção ok, e teste rápido no servidor de produção (3 perfis, telas mexidas): sem erro e sem rolagem lateral;
- uma checagem independente do commit: nada grave, 3 detalhes que corrigi no commit 9aecd27:
  - busca muito ampla (mais de 5 mil nomes) cortava resultados; agora volta à busca antiga;
  - nomes com letras fora do português, como "Žofia", deixaram de ser achados; voltaram;
  - no chat do Orion, depois de "Ignorar" o painel aberto podia mandar uma categoria escondida; agora ele fecha;
- uma checagem de 9aecd27: nada grave. Ela apontou um caso extremo: uma busca feita só com um sinal de acento solto mostrava todos os leads. Corrigi no commit 7aabec0, com teste automático, e conferi no app.

**Depois:** commit 936f7ea (cliente arquivado).
- Testado no app com um cliente de teste arquivado: admin e SDR moveram o lead e salvaram nota, e o banco gravou.
- O cliente arquivado não aparece no seletor.
- 575 testes passando; checagem independente sem problemas.

## O que fiz durante a noite

**Testes de ponta a ponta.** Três testadores independentes usaram o app no navegador, com 5 perfis (admin, SDR, designer, visualizador e uma conta de teste) e telas de 1280 e 390 px:
- CRM;
- Conteúdo e Tracker;
- Financeiro.

Nenhum achou problema bloqueante. A segurança por papel e por cliente resistiu a todas as tentativas, inclusive chamando o servidor direto. Os números do P&L, do Fluxo e dos Insights bateram ao centavo com a conta feita à mão.

**O que corrigi** (4 commits no PR #15):
- **Financeiro:**
  - o chat de classificação mandava a resposta para o lançamento errado e "Ignorar" não avançava;
  - o seletor de mês do P&L não trocava o mês;
  - setor desativado com valor sumia do P&L;
  - filtros e mensagens de importação.
- **Conteúdo:**
  - vídeo aparecia como imagem quebrada;
  - upload acima de 10 MB falhava;
  - "Pedir alteração" não mostrava o comentário em lugar nenhum;
  - publicar não pedia confirmação e não dava para desfazer;
  - datas fora do horário de Brasília;
  - contadores errados;
  - opções de admin aparecendo para SDR.
- **Tracker:** erros que apareciam em JSON cru e cliques contados por robôs (HEAD).
- **CRM:**
  - erro 500 ao salvar Chatwoot sem `https://`;
  - lead criado sem cliente;
  - busca por telefone com máscara;
  - Automações: regra nascia pausada;
  - histórico do lead só atualizava ao recarregar a página;
  - outros detalhes de validação e mensagens.

**Como conferi:**
- 562 testes automáticos passando, sem erro de tipos;
- build de produção ok;
- varredura de 17 telas × 4 perfis no servidor de produção, sem erro no console nem no log e sem rolagem lateral no celular;
- cada correção principal testada no navegador com dados temporários, que depois apaguei;
- uma checagem final independente (Fable) sobre os 3 primeiros commits. Ela não achou nada bloqueante, mas achou 2 problemas que eu mesmo tinha introduzido:
  - trocar a senha derrubava a sessão de quem trocou;
  - o movimento novo aparecia no topo do histórico do lead, fora de ordem.
- Corrigi os dois no commit a9faff0. A troca de senha foi testada no navegador com duas sessões: quem trocou continua logado, a outra sessão cai no login e a senha antiga é recusada. Uma checagem independente de a9faff0 não achou nenhum problema.

**Relatórios completos** (pasta temporária da sessão):
- CRM: `/tmp/claude-0/s/374457742447/scratchpad/fase4/e2e/crm/RELATORIO.md`;
- Conteúdo e Tracker: `/tmp/claude-0/s/374457742447/scratchpad/fase4/e2e/conteudo/RELATORIO.md`;
- Financeiro: `/tmp/claude-0/s/374457742447/scratchpad/fase4/e2e/orion/RELATORIO.md`.
