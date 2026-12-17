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
- [x] **"Modalidades do EVO":** você decidiu ligar ao setor. Feito: na importação, o recebível que cita a modalidade de um único setor ativo entra nele; a tela diz quantos. Os sem modalidade, ou com modalidades de dois setores, ficam para classificar.
- [x] **Possível duplicata no Orion:** você decidiu pôr o botão. Feito: Transações mostra o aviso e o botão "Não é duplicata"; ao clicar, o lançamento volta ao P&L e ao Fluxo.
- [x] **Equipe:** feito. A tela cria SDR, Designer e Visualizador do cliente já com os clientes, troca qualquer papel (pede confirmação) e edita os clientes de todos.
- [ ] **Tracker:**
  - [x] campanha: renomear, pausar, reativar e arquivar pela tela. Campanha pausada ou arquivada desliga os links dela; reativar volta tudo como estava;
  - [x] telefone sem o 55: a tela agora avisa. Não completo sozinho porque "12…" pode ser DDD 12 ou um número de outro país;
  - [x] pré-visualização de link (robô do WhatsApp, Instagram, Telegram e outros) não conta mais como clique. O navegador interno do Instagram, que é uma pessoa, continua contando;
  - [ ] "UTM Source" é só um rótulo e não entra no redirecionamento.
- [ ] **Do segundo teste (17/12), para você confirmar.** Fiz assim, e qualquer um volta atrás fácil:
  - lead criado já como **Ganho** pelo botão Novo Lead agora conta na comissão de quem criou. O CSV continua fora, como você decidiu;
  - peça que volta e é publicada de novo mantém a data da **primeira** publicação;
  - deixei de fora a proteção contra abrir o app dentro de outro site (`X-Frame-Options`), porque o Chatwoot pode abrir o Helix dentro dele;
  - o botão "Nova senha" da Equipe vale também para outro admin (nunca para a própria conta, que troca pelo perfil).
- [ ] **Fotos de referência do Gerador de imagem:** quando a geração dá certo, a foto enviada como referência fica guardada no servidor; quando falha, é apagada. Para decidir: por quanto tempo guardar (LGPD). Antes, confirmar se o nadia-service volta a ler esse arquivo depois.
- [ ] **Manuais:** atualizei os 3 da pasta Manifesto (mandei os arquivos). Pontos que escrevi pelo código e valem conferir:
  - as telas Central e Pessoal;
  - se a Ana tem acesso ao Tracker;
  - os itens marcados "FALTA" no manual;
  - "contratos ativos": o Orion não conta;
  - a linha do Chatwoot tem um e-mail real (deixei como estava);
  - de onde vem o custo da Prospecção;
  - o AUTOSTART: túnel ou endereço fixo;
  - quando roda a limpeza de dados do Tracker (`tracker-anonymize`).

## 2. Antes de publicar (deploy)

- [ ] **Ordem dos PRs:** do #1 ao #15. A mesclagem depende do seu ok.
- [ ] **Migrations, na ordem.** Simulei o deploy num banco no estado de hoje, com quase 3 mil linhas: as 7 migrations novas rodaram em cerca de 2 s e os dados ficaram. Ao rodar em produção:
  1. Backup do banco (`pg_dump`).
  2. Rodar `scripts/checagens-pre-deploy.sql` **como superusuário**, não com o usuário do `DIRECT_URL`. Com ele, as tabelas com RLS (Lead, FollowUp, Conteúdo, cliques do Tracker) aparecem vazias e as consultas dizem "tudo certo" sem estar. Comando: `psql "<url de superusuário>" -v migrador=<usuário do DIRECT_URL> -f scripts/checagens-pre-deploy.sql`. Conferir:
     - **A:** o usuário do `DIRECT_URL` precisa poder alterar Lead, Client, FinTransaction, FinMonthlySnapshot e LlmCallLog;
     - **D1 precisa vir vazia.** Contato do Chatwoot repetido no mesmo cliente faz a migration `chatwoot_por_cliente` **falhar**. Eu tinha escrito que só deixava de criar o índice: estava errado. Se vier algo, juntar os leads repetidos antes;
     - **D2, D3, D4:** anotar o que sair. São lançamentos e meses do Orion que mudam e precisam de recálculo depois.
  3. `DATABASE_URL="$DIRECT_URL" npx prisma migrate deploy`. Só seguir se terminar em "All migrations have been successfully applied". Se der erro (P3018), **parar**: não fazer build nem reiniciar, porque o app antigo continua funcionando. Corrigir a causa, rodar `npx prisma migrate resolve --rolled-back <migration>` e rodar de novo.
  4. Conferir se os índices novos existem: `select to_regclass('public."Lead_clientId_chatwootContactId_key"'), to_regclass('public."FinTransaction_accountId_fitId_key"');`. Se o segundo vier vazio, havia lançamentos repetidos (D2) e o índice ficou de fora sem aviso na tela. Tirar as cópias e rodar o SQL da migration `fitid_unico` à mão.
  5. Recalcular os meses do Orion anotados em D3/D4.
  6. `npx prisma generate`, `npm run build` e reiniciar. `npx prisma migrate status` deve responder "Database schema is up to date!".
  - **Não usar `prisma migrate dev` nem `prisma db push` em produção.** O `schema.prisma` difere das migrations em detalhes (ON UPDATE de chaves estrangeiras, alguns defaults, um índice parcial que o schema não declara).
  - Depois da migration, leads **sem cliente** podem repetir o mesmo contato do Chatwoot (antes o banco impedia). Só importa se o nadia-service ainda criar lead sem cliente.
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
- [ ] **Telefones de leads:** os novos são gravados só com dígitos (DDD + número, sem +55), como os que vêm do Chatwoot e agora também os da Prospecção. Para padronizar os antigos, depois do deploy:
  - `npx tsx scripts/normalize-lead-phones.ts` só mostra quantos mudariam e alguns exemplos;
  - `npx tsx scripts/normalize-lead-phones.ts --apply` grava. Pode rodar de novo sem problema;
  - só grava o que tem forma de telefone. Texto com dois números, ramal, letras ou "11900001111.0" (vindo do Excel) fica como está e aparece como "revisar". Celular antigo sem o 9 também vai para "revisar";
  - nos dois modos ele grava um CSV com o antes e o depois de cada lead, para conferir e, se preciso, desfazer. Esse arquivo tem telefones: apague depois de conferir.
  - antes do `--apply`, dê uma olhada na lista do modo de mostrar: uma data, um CEP ou um CPF digitado só com espaços no campo de telefone (ex.: "25 05 2024") ainda pode passar como telefone.
- [ ] **Migrations, contagem:** são 27 ao todo. Rodei todas do zero num banco vazio e passaram.
- [ ] **Aviso conhecido no build:** "whole project traced (NFT)". Não quebra nada; o pacote de produção só fica maior.
- [ ] **Trocar a senha agora encerra as outras sessões** do usuário (antes elas continuavam valendo). Quem trocou continua logado. Bom avisar a equipe.
- [ ] **Sessão conferida no banco a cada acesso:** desliguei o cache da sessão no cookie. Antes, uma sessão encerrada ("Nova senha", desativar) ainda valia por até 5 minutos; agora cai na hora. Custa uma consulta rápida ao banco por acesso, o que as páginas já faziam.
- [ ] **Redefinir a senha pelo link do e-mail** encerra todas as sessões do usuário, inclusive no celular.
- [ ] **nadia-service, Conteúdo:** tirar uma peça de "Agendado" agora cancela o horário (`ScheduleSlot.cancelledAt`). O serviço precisa conferir isso antes de publicar, senão publica uma peça que saiu da agenda.
- [ ] **Quiz público:** o WhatsApp agora precisa ter DDD (10 a 13 dígitos) e o envio até 32 KB. Conferir se o formulário do quiz manda nesse formato.
- [ ] **Chatwoot:** conferir os endereços (`chatwootBaseUrl` de cada cliente e `CHATWOOT_BASE_URL`). O app agora só segue redirecionamento para o mesmo endereço (de http para https). Se o endereço salvo redireciona para outro, o teste de conexão avisa e as chamadas falham.
- [ ] **Tracker e nadia-service:** na mensagem do WhatsApp, `{{code}}` sem "ref" antes agora vira "(ref: CÓDIGO)". O nadia-service precisa ler "ref CÓDIGO" para atribuir a conversa ao link. Mensagens antigas com `{{code}}` sem "ref" continuam sem atribuição.
- [ ] **Orion, regras genéricas:** em Configurar › Regras, regras só com o tipo da operação ("PIX", "PIX - RECEBIDO") aparecem com o aviso amarelo "Genérica". Elas pegam o Pix de qualquer pessoa. Pausar as que não fazem sentido; os padrões que elas já ensinaram ficam em Padrões e podem ser excluídos lá.
- [ ] **Orion, Insights:** o alerta de margem agora dispara abaixo de 15% (antes 10%), a mesma meta do P&L.
- [ ] **Manuais:** os 3 da Manifesto vão para a pasta do cliente no servidor junto com o deploy. Um manual genérico, sem dados de cliente, está no repositório em `docs/MANUAL.md`.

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
- Arquivo enviado no modal de Conteúdo fica no disco só se a pessoa fechar a aba do navegador com o modal aberto. Fechar o modal, cancelar ou trocar a arte apaga o que não foi usado.

Do segundo teste (17/12), ficaram (nenhum vaza dado nem quebra tela):
- Transações no celular: a caixa de duplicata fica dentro da tabela, que rola de lado. O botão funciona.
- EVO: a origem "Modalidade EVO" vale só para imports novos.
- Conteúdo: falha de banco ao ler a sessão aparece como "Sessão expirada".
- Orion: se o lançamento original de uma duplicata for apagado direto no banco, o aviso some sozinho, mas o resumo do mês só muda no próximo recálculo.

Do terceiro teste (17/12, noite), ficaram (nenhum vaza dado nem quebra tela):
- CRM: tirar um lead de Ganho e devolver na virada do mês (30/11 → 01/12) conta como fechamento novo de quem moveu, no mês novo. No mesmo mês, fica com quem fechou.
- CRM: o botão Novo Lead não avisa telefone repetido (o CSV e a Prospecção avisam). Já era assim.
- Duas chamadas internas do chat do Orion dão erro 500 com sessão vencida, mas só por chamada direta: as telas mandam para o login antes.
- O login devolve o token da sessão no corpo da resposta. Sem o plugin de token, ele não serve como cookie.

## 4. Fora do meu alcance

- [ ] Revisão com o egm/elephant: só existe no seu Mac.

---

## Depois do "Continua tocando" (17/12, tarde)

Commits d39d6bf, 1d2e494, 65f56fe, b30d89e, 107877d, 583c1db, 41f4530, 2478000 e 55a964c no PR #15. Fechei os pontos menores que tinham ficado:
- **Tracker:** quem não é admin recebe "sem acesso" em vez de erro 500.
- **Chat do Orion:** duas abas abertas juntas usam a mesma sessão; sessão vazia não reabre.
- **Duplicata do Orion:** se o original é apagado, o aviso some sozinho.
- **EVO:**
  - "Pilates Kids" vai para o setor dele, porque o nome mais longo ganha de "Pilates";
  - import que falha no meio reativa a conta se algo entrou.
- **Equipe:** botão "Nova senha". Ele gera uma senha temporária, encerra na hora as sessões da pessoa e apaga os links de redefinição pendentes.
- **Conteúdo:** fechar o modal sem salvar, ou trocar a arte, apaga do servidor o arquivo que subiu e não foi usado. O servidor só apaga um arquivo do cliente ativo, enviado nas últimas 24 h, que nenhum post usa.
- **Telefones:** script para padronizar os antigos (seção 2). A Prospecção e o Chatwoot gravam no mesmo formato.

**Como conferi:**
- cada item testado no app com dados de teste, apagados depois:
  - **"Nova senha":** a senha antiga é recusada e a nova entra; a sessão antiga cai na hora;
  - **descarte de arquivos:** 8 casos na rota (sem uso, em uso, antigo, outro cliente, visualizador, sem login, caminho inválido, URL absoluta); no navegador:
    - fechar com Esc apaga;
    - salvar mantém;
    - trocar a arte e fechar apaga só a nova;
    - upload que termina depois de fechar também é apagado;
  - **script de telefones:** "+55 (11) 90000-1111", "5521988887777", "11.90000.1111", "(011) 3333-4444", "0800 123 4567" e "+1 (415) 555-0100" padronizados. Ficam como estão: dois números juntos, ramal, "11900001111.0" e telefone sem dígito. Uma segunda rodada não muda nada;
- 631 testes automáticos passando, sem erro de tipos; as 27 migrations rodam do zero;
- build de produção ok. No servidor de produção:
  - 19 telas com admin, SDR e Visualizador, sem erro e sem rolagem lateral;
  - o fluxo de descarte de upload completo;
- cada commit com uma checagem independente: nenhum problema grave no app. No script de telefones, ela achou formatos que seriam gravados errado (dois números, ramal, "11900001111.0" do Excel). Corrigi nos commits seguintes, até a última checagem não achar nada novo.

## Terceiro teste de ponta a ponta (17/12, noite)

Pedido: "Quero helix inteiro ajustado e testado". Commits cd1ea00 a f06adae no PR #15.

**Como foi:** quatro testadores independentes, um por área:
- Conteúdo e Tracker;
- CRM;
- Orion e Pessoal;
- transversal: login, sessões, os 4 papéis em 54 telas, 91 ações chamadas direto e 170 visitas a 1280 e 390 px.

**Resultado:** nenhum problema grave (Blocker), 11 importantes (Major) e cerca de 29 menores. Corrigi todos. O transversal só achou pontos menores: login, sessões, papéis e isolamento entre clientes aguentaram todas as tentativas, inclusive com cookie forjado. Os totais do P&L, do Fluxo e do Pessoal bateram ao centavo com a conta feita à mão.

**O que mudou para quem usa:**
- **Conteúdo:**
  - o modal mostra o carrossel inteiro, com setas e "Arte 2 de 3";
  - o Novo Post pergunta antes de descartar o que foi digitado e aceita arrastar o arquivo;
  - trocar a arte apaga a antiga, se nada mais usa;
  - editar uma peça que outra pessoa mudou é recusado com aviso.
- **Tracker:** `oi {{code}} quero saber` vira `oi (ref: ABC123) quero saber`.
- **CRM:**
  - o valor do Novo Lead aceita "1.234,56" e mostra "= R$ 1.234,56";
  - a prospecção não cria o mesmo lead duas vezes;
  - a regex das Automações vale como uma expressão só;
  - a comissão mostra "definir no lead" quando falta o tipo.
- **Orion e Pessoal:**
  - no extrato do BB, a descrição mostra quem pagou;
  - "Pix - Recebido" sozinho não vira regra;
  - o aviso de receita em dobro só aparece quando faz sentido;
  - no Pessoal, a paginação não perde lançamentos, os rótulos estão certos, o import mostra as linhas recusadas, há botão "Ver" e a tela cabe no celular.
- **Para todos:**
  - "Sessão expirada" em vez de tela branca;
  - página 404 e de erro em português, com "Voltar ao início";
  - SDR e Designer só recebem os nomes de quem trabalha nos seus clientes;
  - senha longa com a mensagem certa;
  - nome sem caracteres invisíveis, na Conta e na Equipe.

**Como conferi:**
- cada commit passou por uma checagem independente; o que ela achou foi corrigido no commit seguinte, até a última sair limpa;
- 650 testes automáticos passando e checagem de tipos limpa;
- 37 checagens no app rodando, todas OK, com dados de teste apagados depois;
- build de produção ok. No servidor de produção, 78 telas (admin a 1440 e 390 px; SDR, Designer e Visualizador a 390 px) sem erro, sem erro no console e sem rolagem lateral.

## Segundo teste de ponta a ponta (17/12)

Quatro testadores independentes passaram pelo app todo: CRM/Equipe/Agência, Conteúdo, Orion e um transversal (login, todos os papéis em todas as telas, chamadas diretas ao servidor, celular).

- **Acharam:** 2 graves, 11 importantes e cerca de 35 pequenos.
  - Graves: nota do lead apagada quando duas pessoas salvavam juntas; sessões continuavam abertas depois de redefinir a senha.
  - Os 2 graves e os 11 importantes foram corrigidos. Dos pequenos, os que ficaram estão na seção 3.
- **Nenhum dado de cliente** apareceu para quem não tem acesso, nem com cookie forjado. Nenhuma tela quebrou no celular.
- **Commits** 1966d13 a c1f09c6 no PR #15, cada um com uma checagem independente; o que a checagem achava eu corrigia no commit seguinte.
- **Como conferi:**
  - cada correção testada no app com dados de teste, apagados depois;
  - 626 testes automáticos passando, sem erro de tipos;
  - build de produção da versão final (c1f09c6) ok;
  - servidor de produção com os 4 perfis (admin, SDR, Designer, Visualizador), todas as telas deles a 1280 e 390 px: nenhum erro, nenhuma rolagem lateral.
- **Manual:** `docs/MANUAL.md` no repositório, e os 3 manuais da Manifesto atualizados.
- **Depois, com o tempo que sobrou:**
  - "Não é duplicata" agora avisa quando não consegue;
  - o quiz para de ler envios acima de 32 KB, mesmo quando vêm em partes;
  - Pessoal › Transações não dá mais erro com página ou mês inválido na URL.
  Os três foram testados no app; o Pessoal, no build de produção.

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

**Depois:** commits 3cdd506 e 792dafe (as 4 decisões acima: EVO, duplicata, Equipe e robôs do Tracker). Testados no app com dados temporários, 588 testes passando, checagem independente sem nada grave.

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
