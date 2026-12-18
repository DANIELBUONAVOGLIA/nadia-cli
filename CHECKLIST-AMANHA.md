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
- [x] **Zernio:** respondido. É o serviço que a NADIA usa para publicar e agendar no Instagram (reels, posts, stories) e responder avaliações do Google Business pela API oficial. Agora o Helix também publica por ele (abaixo). Entrou no Manual (capítulo 12) e nos manuais da Manifesto, Completo e da Ana.
  - [x] **Feito: o Helix publica pelo Zernio** (você disse "Sim"). A peça agendada sai sozinha no horário pelo Zernio e passa para Publicado quando ele confirma, sem esperar a Meta. Para ligar em produção, ver "Publicação pelo Zernio" na seção 2.
  - [ ] **Para conferir na NADIA:** o WhatsApp do Manifesto também está conectado no Zernio (você confirmou). Falta saber para que ela usa: o atendimento que chega ao Helix continua pela Evolution e pelo Chatwoot.
  - [x] **Agendar peça que o cliente ainda não aprovou: travado no servidor** (você disse "Segue"). Com o Zernio ligado, a tela já perguntava "Agendar mesmo assim?". Agora o servidor também exige essa confirmação (81f2058). Quem chamar a ação direto, ou tiver a tela aberta desde antes de ligarem o Zernio, recebe "Recarregue a página e confirme…". A revisão achou um atalho: mover a peça direto para Agendado pelo seletor e depois agendar. Esse caminho agora também pergunta (3515334). Passar a peça por Publicado (a equipe marca como publicada de qualquer etapa) também pergunta (c2c8aed). Só a peça em Agendado, que vem da aprovação, não pergunta. Se preferir proibir de vez (só agendar a partir de Agendado), é outra mudança pequena.
    - [x] **Decidido (629833b):** a equipe continua podendo aprovar pelo cliente (ex.: ele aprovou pelo WhatsApp), agora com a pergunta "Aprovar em nome do cliente?" e o histórico "Aprovado pela equipe em nome do cliente", com quem clicou. Antes: Admin e SDR podem clicar em Aprovar na etapa Aprovação Cliente, no lugar do cliente. Com o Zernio, a peça vai para Agendado e sai sem pergunta. Hoje isso conta como aprovação. Se só o cliente pode aprovar, é uma regra a mudar.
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
  - **Atlas ou Helix para o Conteúdo?** O manual da Manifesto mandava aprovar e publicar posts em `atlas.getsaleshelix.com`, mas os passos descritos (esteira, agendamento, publicação pelo Zernio) são as telas do Helix. Mudei para `helix.getsaleshelix.com/conteudo` e deixei o Atlas como "ferramenta à parte". Se a Manifesto ainda usa o Atlas para conteúdo, me diga e eu ajusto.
  - **Conferência dos 3 manuais na tela (18/12, manhã):** um testador seguiu os manuais no app (Admin e SDR, com e sem a Central). Achou 1 ponto importante (o endereço do Atlas, acima) e 16 menores, todos corrigidos e os PDFs gerados de novo. Exemplos: o interruptor das automações; "Nova senha" na Equipe; níveis em "Gerenciar acesso"; margem dos Insights 15%, e não 10%; coluna "No ar"; Transferência e Custo compartilhado só depois do setor no chat. Nenhuma captura de tela está desatualizada. As partes do App Escola, do Chatwoot, da Manu e do robô de avaliações não estão neste app e não foram conferidas.

## 2. Antes de publicar (deploy)

- [ ] **Ordem dos PRs:** do #1 ao #15. A mesclagem depende do seu ok.
- [ ] **Publicação pelo Zernio (função nova):**
  1. A migration `20261218010000_zernio_publicacao` vai junto com as outras: só cria colunas vazias (2 em Client, 3 em ContentPost). Nada muda até o passo 2.
  2. Pôr `ZERNIO_API_KEY` em `/opt/helix/secrets/helix.env` (a chave da conta do Zernio; a NADIA sabe qual é) e reiniciar o Helix. Sem ela, tudo continua no modo assistido de hoje.
  3. Em Configurações › Clientes › Manifesto › **Publicação pelo Zernio**: Carregar contas do Zernio, escolher o @ do Instagram da Manifesto e Salvar conta. Só os clientes com conta escolhida publicam pelo Zernio.
  4. **Combinar com a NADIA antes de ligar:** se ela também agenda no Zernio as peças que estão no Helix, a mesma peça sai duas vezes. Peça do Helix: só o Helix agenda. O que a NADIA cria por fora (stories do dia, respostas do Google) continua com ela.
  5. **nadia-service, `/content/schedule`:** com o Zernio ligado, o Helix não avisa mais o serviço ao agendar. Só avisa quando o Zernio recusa a peça (ela fica agendada no modo assistido). Se essa peça depois for agendada de novo e for pelo Zernio, o Helix não cancela o aviso antigo. Conferir na NADIA o que esse job faz: se só lembra a equipe, tudo bem; se publica, a peça pode sair duas vezes.
  6. **Arte gerada pelo nadia-service:** desde ae1e215, o Helix só manda ao Zernio arte que esteja em `/uploads/posts/<id do cliente>/` (onde o upload grava) ou num endereço https público. O código diz que o nadia-service grava a arte do piloto nessa mesma pasta. Conferir na NADIA. Se ele gravar em outra pasta, a peça mostra "A arte não é deste cliente." ao agendar.
  7. **Primeiro teste real:** uma peça simples para daqui a 10 minutos. Conferir que aparece agendada no Zernio, esperar sair no Instagram, abrir Conteúdo e ver a peça em Publicado. Depois testar Cancelar numa outra peça e ver que ela some do Zernio.
- [ ] **Migrations, na ordem.** Simulei o deploy num banco no estado de hoje, com quase 3 mil linhas: as 7 migrations novas rodaram em cerca de 2 s e os dados ficaram (a oitava, do Zernio, veio depois e só cria colunas vazias). Ao rodar em produção:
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
- [ ] **Central de Acesso:** se `CENTRAL_ACESSO_ENABLED=true` em produção, o Orion e o Tracker passam a seguir os níveis da Central, **inclusive para você (Admin)**. No teste de produção, com a Central ligada e sem nível dado, o admin caiu em "Sem acesso" no Orion e no Tracker. Ordem:
  1. conferir que as ferramentas ORION e TRACKER existem (`npx tsx prisma/seed-orion.ts` e `npx tsx prisma/seed-tracker.ts` cadastram). Sem elas, a tela avisa "Ferramenta não cadastrada na Central". O do Orion também cria os setores e as categorias da Manifesto que faltarem. **Corrigido esta noite:** antes ele desfazia o nome, a cor, as modalidades do EVO e o Ativo dos setores que já existiam, e recriava categoria renomeada. Agora setor que existe fica como está, e pode rodar de novo sem medo. Rodar de novo também troca o link do Orion e do Tracker no Início da Central para abrir na mesma aba;
  2. ligar a flag;
  3. em Central › Usuários, provisionar você e quem usa o Orion/Tracker, cada um na própria organização, com o nível de cada ferramenta.
  - Login (certo e errado) só vai para a Auditoria de quem tem perfil na Central.
- [ ] **Extratos com coluna D/C** importados antes desta correção gravaram débitos como receita. Reimportar cria duplicatas, então a limpeza é manual: apagar os lançamentos desses imports e importar de novo.
- [ ] **Políticas do banco** (PR #4): comparar `SELECT * FROM pg_policies WHERE tablename IN ('Lead','FollowUp');` com as migrations.
- [ ] **Telefones de leads:** os novos são gravados só com dígitos (DDD + número, sem +55), como os que vêm do Chatwoot e agora também os da Prospecção. Para padronizar os antigos, depois do deploy:
  - `npx tsx scripts/normalize-lead-phones.ts` só mostra quantos mudariam e alguns exemplos;
  - `npx tsx scripts/normalize-lead-phones.ts --apply` grava. Pode rodar de novo sem problema;
  - só grava o que tem forma de telefone. Texto com dois números, ramal, letras ou "11900001111.0" (vindo do Excel) fica como está e aparece como "revisar". Celular antigo sem o 9 também vai para "revisar";
  - nos dois modos ele grava um CSV com o antes e o depois de cada lead, para conferir e, se preciso, desfazer. Esse arquivo tem telefones: apague depois de conferir.
  - antes do `--apply`, dê uma olhada na lista do modo de mostrar: uma data, um CEP ou um CPF digitado só com espaços no campo de telefone (ex.: "25 05 2024") ainda pode passar como telefone.
- [ ] **Migrations, contagem:** são 28 ao todo (8 novas neste PR). Rodei todas do zero num banco vazio e passaram (de novo em 2671ab5, 18/12 de manhã). O banco fica um pouco diferente do `schema.prisma`, e isso é esperado: há um índice único parcial dos snapshots que o Prisma não descreve, e há chaves e defaults antigos. Por isso **nunca use `prisma migrate dev` contra produção**. Se um dia gerar uma migration nova, apague dela o `DROP INDEX "FinMonthlySnapshot_org_period_consolidado_key"`.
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
- [ ] **Orion, P&L depois do deploy:** saída pendente (sem setor) não é mais rateada entre os setores; fica na linha "Sem setor" até ser classificada. Os meses já calculados só mudam ao recalcular: em P&L, clique em **Recalcular mês** nos meses que têm pendentes.
- [ ] **Orion, Conciliação:** a regra mudou. Ela casa primeiro o Pix com o nome de quem pagou, não casa cartão com Pix e deixa de fora transferência entre contas próprias. A lista "EVO sem crédito igual" de meses antigos pode mudar, para melhor.
- [ ] **Orion, fatura do cartão:** na conta de cartão, CSV em que a compra vem positiva (Nubank) agora entra com o sinal certo. Se já importou uma fatura assim, use **Desfazer** no Histórico de importações e importe de novo.
- [ ] **Pessoal, fatura do cartão em CSV:** agora usa a mesma regra do Orion (o sinal das compras é decidido pela linha de pagamento da fatura). Fatura de cartão importada **antes** no Pessoal pode ter entrado com as compras como entrada. Para achar, como superusuário:
  ```sql
  select i.id, a.name, i.filename, i."importedAt",
         count(*) filter (where t.amount > 0) as positivos,
         count(*) filter (where t.amount < 0) as negativos
  from "FinImport" i
  join "FinAccount" a on a.id = i."accountId"
  join "FinTransaction" t on t."importId" = i.id
  where a."organizationId" = '<PESSOAL_ORG_ID>' and a."isCreditCard" and i."sourceType" = 'CSV'
  group by i.id, a.name, i.filename, i."importedAt"
  having count(*) filter (where t.amount > 0) > count(*) filter (where t.amount < 0);
  ```
  Se vier alguma linha, use **Desfazer** nessa importação em Pessoal › Importar (o botão entrou esta noite) e importe o arquivo de novo.
- [ ] **Quiz público:** a resposta agora é só `{success:true}`, sem `leadId`. Conferir se o front do quiz não usa o `leadId`.
- [ ] **Chatwoot, painel do contato:** campo apagado é gravado como texto vazio ("") no Chatwoot.
- [ ] **Histórico do PR:** três imagens de teste entraram num commit (03c154d) e saíram no seguinte (88948f1). Continuam no histórico do PR, porque não reescrevo histórico. `public/uploads/` está no `.gitignore`.
- [ ] **Manual da Manifesto, endereço do Conteúdo:** o Bloco 3 manda abrir o Conteúdo em `atlas.getsaleshelix.com`. Tudo o que ele descreve (esteira, "Na fila do Zernio", selo "Zernio: ver", Gestão de Clientes) está no app do Helix. Se o Atlas não for o mesmo app, trocar para `helix.getsaleshelix.com` → Conteúdo.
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
- (Os três que estavam aqui foram corrigidos depois: Novo Lead avisa telefone repetido, o chat do Orion responde "Sessão expirada" e o login não devolve mais o token.)

Do quarto e do quinto teste (18/12, madrugada), ficaram (nenhum vaza dado nem quebra tela):
- Conteúdo: carrossel com várias artes não é montado no Helix. A peça guarda uma arte (a capa), e as outras são montadas no Instagram. A tela e o Manual dizem isso. Montar carrossel no Helix é uma função nova, para decidir.
- Chatwoot em http que redireciona para https em outra porta ou outro endereço não é seguido; o teste de conexão avisa.
- Estorno de custo compartilhado: a entrada pode ir para uma categoria de despesa de um setor (abate o custo dele), mas não para o rateio.

Do sexto teste (18/12), ficaram (nenhum vaza dado nem quebra tela):
- Modelo de nicho: só o Kanban lê o modelo do cliente; as outras telas usam os nomes padrão das etapas, e o lead numa etapa escondida some do quadro. Nenhum cliente usa modelo hoje e não há tela para escolher um. Vira importante no dia em que alguém usar.
- Orion: Desfazer que tira lançamentos de uma sessão cheia do chat (50) faz a próxima visita abrir uma sessão nova. O que já foi classificado fica.
- Inbox: buscar "(11)" ou "+55" (menos de 3 dígitos) esvazia a lista, como o Manual diz.
- Kanban: lead antigo com telefone gravado com máscara ("+55 (11) 9…") não é achado por um começo de número como "011 9000" (o Inbox acha). Rodar o script de telefones da seção 2 resolve.
- Busca por telefone com DDD 55 (RS) e número parcial ("055 99999") não acha; com o número completo acha.
- Card do contato: depois de "Etiquetas indisponíveis agora.", as etiquetas voltam ao reabrir a conversa (não há botão de tentar de novo).

Da publicação pelo Zernio (18/12), ficaram (nenhum vaza dado nem publica duas vezes):
- A conferência roda quando alguém abre o Conteúdo, com qualquer papel. Se ninguém abrir, a peça publicada continua em Agendado no Helix até a próxima abertura.
- Peça que sai pelo Zernio não dispara aviso de etapa (os avisos são só das aprovações).
- Vídeo vai inteiro para a memória do servidor ao subir para o Zernio (até 100 MB).
- O aviso que aparece logo depois de agendar some quando a peça muda de coluna. O selo "Zernio: ver" no cartão e o motivo dentro da peça continuam.
- O aviso "Calling client.query() when the client is already executing a query" no log vem de dentro do Prisma 7 com o adaptador do Postgres. Não muda resultado; some quando o Prisma corrigir.

## 4. Fora do meu alcance

- [ ] Revisão com o egm/elephant: só existe no seu Mac.

---

## Publicação pelo Zernio (18/12, madrugada)

Pedido: "Sim, faz o Helix publicar pelo Zernio". Commits c361227, 33ae6b7, fe3467b, b5566b9, 5c0a717, ef1fcdd, 62320d8, 7019b25, d9503fe, cec286f e 9e733e7 no PR #15.

- **Como funciona:** com a chave `ZERNIO_API_KEY` no servidor e a conta do Instagram escolhida em Configurações › Clientes, agendar uma peça sobe a arte e a legenda para o Zernio e cria o post agendado lá. No horário, o Zernio publica. Ao abrir o Conteúdo, o Helix confere e passa a peça para Publicado, com a data e o id reais do Instagram.
- **Para não sair duas vezes nem ficar post solto:** cancelar, reagendar, mover ou marcar como publicada tira antes todo post da peça no Zernio (procura também pelo número da peça). Se a peça já saiu, o Helix recusa e avisa. Resposta perdida: a peça fica "Sem confirmação do Zernio" e o Helix procura de novo ao abrir o Conteúdo.
- **Avisos na peça:** recusa, falha no horário, segurada, atrasada, apagada lá, sem confirmação. O cartão ganha o selo "Zernio: ver".
- **Revisões:** dez rodadas com revisor independente. A primeira achou 5 problemas importantes (resposta perdida, corridas, 404, contagem sem RLS); a segunda achou 2 (post de uma publicação anterior travava a peça; resposta perdida sem achar o post); da terceira em diante, só pontos menores, também corrigidos. Todos testados.
- **Teste de ataque no app (sétimo teste, abaixo):** um testador tentou quebrar a publicação na tela e por chamadas diretas, com um Zernio falso que perde respostas. Achou 3 graves (resposta perdida + nova tentativa deixava dois posts lá; cancelar/mover/marcar publicado de peça "sem confirmação" seguiam com o post ainda lá; o mesmo com a conta do cliente desligada) e 4 importantes (capa do carrossel não ia; data da republicação; quem perdia a corrida recebia "sucesso"; agendar peça não aprovada). Todos corrigidos e conferidos por ele num segundo teste, que achou só uma corrida rara (1 em 40, a peça ficava ligada a um post apagado, sem sair duas vezes), também corrigida e conferida pelo revisor em todas as ordens possíveis. No terceiro teste (build de produção), 655 corridas entre reagendar, cancelar, mover e marcar publicado, sem nenhuma falha: nunca sobrou post solto, nunca dois posts esperando, nunca peça ligada a post apagado sem aviso. Sobraram só textos, corrigidos em 9e733e7.
- **Testes:** 56 testes do Zernio, com um Zernio falso que perde respostas e sai do ar. Bateria inteira: 73 arquivos, 742 passaram. Na tela, com um Zernio falso local: escolher a conta, agendar, fila, cancelar, já saiu, publicado, falha, resposta perdida achada depois, peça republicada, mover tirando post solto, desligar com peça na fila, celular. Build de produção OK.
- **Manuais:** `docs/MANUAL.md` (5.5, 11.2 e 12) e os 3 da Manifesto atualizados; os 4 PDFs gerados de novo.

## Sétimo teste de ponta a ponta (18/12, madrugada)

Pedido: "Quero ajustes e testes rodando a noite toda". Commits ef1fcdd a bba3ced no PR #15.

**Como foi:** três testadores independentes, cada um com o servidor e os dados de teste, apagados no fim:
- regressão do app inteiro (448 telas abertas, computador e celular);
- Conteúdo com o Zernio, tentando quebrar a publicação (três rodadas, a última no build de produção);
- Central de Acesso e Finanças Pessoais, com a Central ligada.

**Resultado:**
- **Regressão:** 1 importante e 5 menores, todos corrigidos (o Gerador de Imagem não rolava e não cabia no celular; tabela da Agência; sessão abandonada do chat do Orion; nota do P&L; e-mail em maiúsculas na Equipe; botão de automação sem teclado).
- **Zernio:** ver a seção acima.
- **Central e Pessoal:** a segurança aguentou tudo (não-admins, cookie de org trocado, chamadas diretas, nível Leitura, org pessoal com outro e-mail, Tracker revogado). Achou 2 importantes e 10 menores, todos corrigidos em cec286f:
  - **o seed do Orion desfazia a configuração dos setores da Manifesto** (ver o passo 1 da Central, na seção 2);
  - **o Pessoal não tinha Desfazer**, e a mensagem de arquivo repetido mandava usar. Agora tem;
  - a revisão de cec286f e de 9e733e7 achou só pontos menores, corrigidos em 9e733e7 e 4276b53;
  - menores: coluna Tracker em Usuários; quem tem só Leitura no Orion via o formulário de importar e o "Identificar agora", que não podia usar; Central sem ferramentas não orientava o Admin; "Sem acesso" agora diz se o perfil está desativado ou a org pausada; janela de organização e link da Auditoria cortados no celular; nome de org que gera um id já usado dava erro genérico; rótulos em inglês ou técnicos; desativar perfil sem confirmação; textos do Pessoal herdados do Orion; página da Auditoria além da última.

- **Teste final (build de produção e Central ligada):** conferiu na tela cada correção acima e abriu todas as telas com Admin, SDR, Designer e Visualizador, no computador e no celular, nas duas configurações. Nenhum problema grave ou importante, nenhum erro 500, nenhuma rolagem lateral. Os 2 detalhes que achou (chat sem setores não explicava o que fazer; níveis com dois nomes, VER/INTERAGIR e Leitura/Operador) foram corrigidos em 42d55f0. Os níveis agora se chamam **Leitura, Operador e Admin** em todo lugar, inclusive nos manuais.
- **CRM (Kanban, gaveta, CSV de leads, Follow-ups, Visão Geral, Agência, Comissão):** nenhum problema grave ou importante. Os 4 menores foram corrigidos em b1f456e: valor com centavos aparecia arredondado (R$ 1.234,56 virava R$ 1.235); a prévia do CSV não mostrava o valor; o texto do CSV não citava tabulação; o manual não dizia que follow-up de lead perdido sai da agenda. A revisão de b1f456e achou 2 menores (total somado mostrando ",00"; foco da gaveta do lead), corrigidos em 541c289; a de 541c289 pediu que o foco volte a quem abriu a gaveta, feito em 2671ab5. O testador marcou sem querer como feito o follow-up do "Lead 7" da base de teste e desfez.

**Ficou de fora, de propósito (pequeno, registrado):**
- duas pessoas agendando a mesma peça no mesmo segundo: uma recebe "Esta peça mudou…" e recarrega;
- depois que o Zernio some com um post logo após criá-lo, a peça pede alguns minutos antes de mudar de novo (a mensagem diz isso);
- na corrida rara (18 em 655 tentativas forçadas) em que duas pessoas mudam a mesma peça juntas, a que "ganhou" vê sucesso, mas a peça fica sem post no Zernio, com o aviso "Saiu da fila do Zernio…". O estado é seguro (nada sai sozinho), só a mensagem de sucesso fica otimista;
- se o seed do Orion cair no meio das categorias de um setor, rodar de novo não completa aquele setor (as que faltam se criam pela tela);
- as 3 categorias "Transferência entre contas" repetidas na Manifesto são dados antigos de teste;
- o teste de regressão salvou um mapeamento de CSV na conta "Itaú Manifesto" da base de teste. Não vai para produção.
- acessibilidade: a gaveta do lead e os rótulos da Conta e do Tracker foram ajustados (os 10 rótulos do Tracker conferidos na tela no build final: cada um leva ao seu campo); o resto do app não passou por revisão completa com leitor de tela. A gaveta não prende o Tab: quem usa só teclado pode sair dela para a página de trás. Se nos Follow-ups abrir outro lead assim, ao fechar o foco volta ao botão do primeiro.

**Não testado:** recibo por foto (Telegram) e a duplicata recibo x fatura; fatura em PDF com IA (sem chave aqui).

**Professores (18/12, manhã):** a tela lê dois arquivos JSON do servidor (`PROFESSORES_DATA_DIR`). Testei no build de produção com arquivos de teste no mesmo formato, completos e com um professor faltando. Nos dois casos abre sem erro, sem "NaN" e sem rolagem lateral, no computador e no celular. Os textos de análise da tela são fixos, escritos para os dados de março a junho de 2026.

**Desempenho com volume grande (18/12, manhã):** banco separado, apagado depois, com 5 mil leads, 21 mil eventos de etapa, 2 mil follow-ups, 300 peças e 40 mil lançamentos do Orion (2021 a 2026), no build de produção.
- Nenhuma tela passou de 1,5 s para começar a responder, nenhuma deu erro e nenhuma consulta ao banco passou de 40 ms.
- O **Orion** aguenta bem: todas as telas abrem em 20 a 40 ms, igual ao banco pequeno.
- O **CRM** fica de 3 a 5 vezes mais lento com esse volume, porque carrega coisa demais, e não porque o banco é lento. Exemplos: o Kanban leva 0,4 s e monta 1.481 cartões; os Follow-ups levam 0,13 s.
- Corrigido em 0707d20 e 3f95bb6: a Visão Geral carregava o histórico de etapas de todos os clientes. Agora carrega só o do cliente escolhido, ou o dos clientes de quem vê. O funil dá os mesmos números para admin e SDR.
- Para depois, se o volume real chegar perto disso (não mexi para não complicar):
  - Kanban: 50 cartões por coluna com "carregar mais", em vez de 200;
  - Kanban e Follow-ups: carregar o histórico do lead só ao abrir a gaveta;
  - Conteúdo: mostrar só as publicadas e arquivadas recentes, com "ver mais";
  - Follow-ups: limitar os atrasados antigos;
  - busca por nome com índice próprio;
  - na importação do Orion, buscar só os lançamentos que chegaram, para checar repetidos.
- Tirar a revalidação depois de salvar notas pouparia muito, mas o botão "voltar" do navegador mostraria notas velhas e daria um falso "as notas mudaram". Deixei como está.

**Revisão de segurança das mudanças da noite (18/12, manhã):** nada crítico. O agendamento sem aprovação está na seção 1, para você decidir. Corrigi 3 pontos menores em ae1e215:
- a arte enviada ao Zernio só pode vir da pasta de posts do próprio cliente;
- a mesma conta do Instagram não pode ficar ligada a dois clientes;
- o cliente visualizador vê um aviso genérico no lugar do motivo cru do Zernio.

Ficou de fora um caso raro: duas pessoas agendam a mesma peça juntas e, em seguida, o Zernio falha ao apagar o post repetido. Aí ele pode sair duas vezes. É o mesmo caso da corrida já registrada acima.

A revisão dessas 3 correções não achou nada importante. Em 28fa5fe, a mensagem de conta repetida passou a dizer "(arquivado)" quando a conta está num cliente arquivado, porque esse cliente não aparece no seletor. Aceitei como estão:
- o banco não impede a mesma conta em dois clientes; só o app checa. Dois admins salvando juntos poderiam passar, o que é muito raro;
- o visualizador ainda vê o selo "Zernio: ver" na peça com problema, só sem o motivo;
- arte com endereço fora do padrão recebe a mensagem "A arte não é deste cliente.", mesmo que o problema seja outro.

**Na tela, build de produção de 28fa5fe com o Zernio falso:**
- peça com arte do próprio cliente: a arte subiu e o post foi agendado no Zernio com a legenda, a conta e o horário certos;
- peça com arte na pasta de outro cliente: recusada com "A arte não é deste cliente.", nada subiu e a peça ficou agendada no modo assistido;
- a conta já ligada à Academia A foi recusada no Cliente B, com a mensagem nova;
- o visualizador não vê o motivo do Zernio em lugar nenhum.

Dados de teste apagados.

**Regressão no build final (28fa5fe):** 33 telas com 4 papéis (admin, SDR, designer, visualizador), no computador e no celular. 248 abriram sem erro, sem tela estourada e sem texto em inglês. As 16 restantes deram 404: são a Central e o Pessoal, desligados nesse servidor de teste e testados antes no outro. O visualizador cai em "sem acesso" onde deve. A prévia do CSV com a coluna Valor cabe no celular.

**Manual (14d39b7):** explica que a conta do Zernio fica em um cliente só e a mensagem "A arte não é deste cliente.". O mesmo entrou no Manual Completo. Os PDFs do SalesHelix e do Completo foram gerados de novo.

**Revisão de todos os commits da noite juntos (ef1fcdd a 14d39b7):** nada importante. Corrigi os 6 pontos menores em 76ef8df:
- no Pessoal, o link de uma sessão de classificação encerrada agora avisa e leva à atual, como no Orion. Conferido na tela;
- o aviso "N peças continuam no Zernio", ao trocar ou desligar a conta, também conta as peças que ainda podem estar lá;
- falha dupla rara: o Helix não grava o post e não consegue tirá-lo do Zernio. Agora a peça fica "sem confirmação" e o Helix a acha pelo número na conferência. O nadia-service não é avisado. Antes a tela dizia que ela não sairia sozinha, mas sairia;
- organização arquivada diz "arquivada", não "pausada";
- uma citação do manual e um comentário no código.

A revisão de 76ef8df não achou nada importante. Em bba3ced: o texto da falha dupla ficou "o post pode ter ficado lá" (antes contradizia o "não confirmou"); o aviso de peças no Zernio só conta as que ainda vão sair; o teste confere que a conferência acha o post. Aceito: se o banco cair justamente nessa falha dupla, nem a marcação "sem confirmação" grava. O post sai no horário, mas o Helix não passa a peça para Publicado sozinho. Cancelar ainda tira o post de lá.

**Modo standalone (o que o `start.sh` usa):** testei o `node server.js` do build de 2671ab5 com os arquivos estáticos e o `public` copiados, como o script faz. As 15 telas principais abriram com o CSS, sem erro no console e sem arquivo faltando. Os uploads abrem com login, e sem login vão para a tela de login. No servidor, o script espera o `server.js` em `.next/standalone/saleshelix-app/`. Aqui ele saiu direto em `.next/standalone/`, porque depende de onde o Next acha a raiz do projeto. Se depois do build o script disser que o app não respondeu, confira primeiro esse caminho.

## Bateria final com testadores Fable (18/12, manhã)

Pedido: "Teste com fable / Use esse tempo e limite da melhor forma". Build de 81f2058 em duas portas (Central desligada e ligada) e o código mais novo numa terceira, com o Zernio falso. Três testadores Fable, cada um com uma área, e um revisor Fable para cada commit.
- **CRM e Equipe:** 1 problema médio e 2 menores. O médio: o Funil de Conversão da Visão Geral contava como Novo Lead qualquer lead com um Perdido no histórico, mesmo reaberto (corrigido em 2300d0a e conferido contra o banco). Menor: cliente com nome repetido era aceito; agora é recusado (43a8c1d). Passou: Kanban, gaveta, CSV, follow-ups, comissão, Equipe, Clientes, Conta e as permissões.
- **Conteúdo, Zernio e Tracker:** nada médio. A trava da aprovação funcionou em todos os casos, na tela e no servidor, inclusive com a tela aberta antes de ligarem o Zernio. Ciclo da peça, visualizador e Tracker ok.
- **Orion, Central e Pessoal:** nada médio, 6 menores. Passou: importação, chat de classificação, P&L, Fluxo de caixa, Configurar, Central (usuários, níveis, auditoria) e Pessoal. Corrigidos em e3d6e10, ee7e335 e 1b2418c, cada um revisado por um Fable:
  - linha TOTAL do P&L: o "Custo Direto" incluía o rateado e a coluna Rateado mostrava "—"; agora separa direto e rateado, e as colunas fecham (o card "Custo Total" diz "diretos + rateados do período");
  - textos sem acento ou em inglês: tela Professores inteira (Conversão, Presença, Mapa de calor, Retenção e Cancelamentos, mês, VARIÁVEL…), porcentagem e ROI com vírgula, "CRÍTICO"/"ATENÇÃO" no P&L, "Nova importação" no Pessoal;
  - chat do Orion: o aviso da regra permanente prometia classificar "as próximas ocorrências", mas os itens já na fila não mudam; agora diz que vale para os próximos lançamentos importados ou enviados por recibo (Manual alinhado).
- **Aceitos (menores, sem conserto agora):**
  - Central: a auditoria mostra códigos ("ORION:INTERACT") e não o nível dado na criação do usuário; os seletores de nível oferecem Helix, Atlas, Prospector e Kanban mesmo sem a ferramenta cadastrada. A Central está desligada por padrão; ajustar quando for ligada para valer.
  - Orion › Configurar: quem tem só leitura vê os formulários. O aviso "Você pode ver, mas não alterar" aparece e o servidor recusa a gravação.
- **Segunda rodada no build final (1b2418c), dois testadores Fable:**
  - Celular (iPhone, tocando na tela): lead do começo ao Ganho, peça do Rascunho ao Publicado com o cliente aprovando pelo celular, Orion. Os fluxos terminam e os números batem com o banco. Corrigido (0e8aed3, 9742f29, 9e3363c): o contador da coluna do Kanban somava um lead a mais depois de criar lead, até recarregar; P&L com margem "0,0%" sem receita (agora "—") e "Meses com dados" que escondia os meses depois do visto.
  - Atendimento e Gestão: Inbox, Follow-ups, Prospecção, Automações, Agência, Comissão, Attend e Configurações; permissões testadas também chamando as ações direto (todas negadas para SDR, Designer e Visualizador). Corrigido em 9742f29: follow-up agendado fora do fuso de Brasília aparecia em outro horário (agora o horário digitado vale como Brasília, e o campo diz isso); busca sem resultado no Inbox dizia "Nenhuma conversa ainda"; "Username" na Pesquisa de Perfil.
  - Banco conferido depois das duas rodadas: contagens de base, tabelas da Central vazias.
  - Build de produção de 9742f29 e 9e3363c ok; varredura final (33 telas × 4 papéis × computador e celular) sem erro. 749 testes automáticos passando.
- **Aceitos (menores):**
  - não há como editar ou excluir um follow-up, só "Agendar" e "Feito" (funcionalidade nova, se quiser);
  - arte enviada em "Novo Post" e abandonada sem salvar fica na pasta de uploads;
  - "Leads Quentes" (Agência e Kanban) conta por pontuação, inclusive leads já ganhos;
  - telas do Attend com termos técnicos (Chatwoot, BotConfig); são só do admin;
  - Professores: análises em texto com números fixos de um relatório antigo, que não batem com os cards dos dados de teste. Conferir com os dados reais;
  - campos obrigatórios usam o aviso do navegador (em inglês se o navegador estiver em inglês);
  - aprovar pelo cliente não preenche `approvedAt`/`approvedBy` (campos sem uso; quem aprovou fica no histórico de etapas);
  - em modo assistido, agendar avisa "serviço de publicação não confirmou o disparo" quando o nadia-service está fora (no teste ele não existe).
- **Verificação final com Fable (20 min, build de 9e3363c):** três verificadores em paralelo.
  - Segurança entre clientes: nada vazou nem mudou. SDR, Designer e Visualizador da Academia A tentaram ler e alterar lead, follow-up, peça e arquivo da Cliente B pela tela, URL, cookie e chamando 17 ações do servidor direto; tudo negado e o banco intacto.
  - Tracker, Conteúdo e Orion: cliques contam certo (robô de pré-visualização e HEAD não contam; link pausado responde "Link indisponível"); Fluxo de caixa, P&L, Conciliação e Transações batem com o banco.
  - Revisão de código do conjunto de hoje: nada importante.
  - Corrigido: nome do mês nos botões e no gráfico do P&L mostrava o mês anterior se o servidor estiver no fuso de Brasília (50cc56d); concordância no aviso do Tracker e "1 transação encontrada" (34067bc).
  - Aceitos (menores): Insights soma no alerta "sem setor" os créditos do banco que o P&L ignora (a receita vem do EVO); "canal" no painel do Tracker é o tipo de destino do link, não a rede social; Gerador de imagem com termos técnicos; com o Zernio ligado, peça que já estava em Agendado antes de ligar é reagendada sem pergunta (Agendado vale como aprovada); a gaveta do lead aberta não se atualiza quando outra aba move o lead; nome de cliente com e sem acento ("Açaí"/"Acai") conta como diferente.
- [x] **Decidido (629833b):** mantém o acesso de leitura ao CRM do próprio cliente; o rótulo passou a "Cliente — vê o próprio CRM (só leitura) e aprova o conteúdo" (Manual alinhado). Antes: o papel Visualizador aparece na Equipe como "Cliente — só vê e aprova o conteúdo", mas ele também abre Kanban, Inbox, Visão Geral, Follow-ups, Prospecção e Automações em modo leitura, só do cliente dele. O código faz isso de propósito. Se o cliente não deve ver o CRM, é uma regra a mudar. Se deve, é só ajustar o texto do rótulo.

## Sexto teste de ponta a ponta (18/12, madrugada)

Pedido: "Quero tudo testado e ajustado / Todas as funcoes / E o manual de uso" e os manuais em PDF com índice. Commits 55f7e5f a 1b04343 no PR #15.

**Como foi:** quatro testadores independentes:
- Conteúdo, Tracker, Pessoal e Comissão;
- Gestão e conferência do Manual contra as telas;
- Orion com extratos realistas;
- CRM e Atendimento (Inbox, Attend, Follow-ups).

**Resultado:** nenhum problema grave, 3 importantes e 24 menores, mais 16 diferenças entre o Manual e as telas. Todos corrigidos, menos os da seção 3.
- **Importantes (corrigidos):**
  - peça republicada voltava para Agendado com a data antiga;
  - duas abas trocando a arte da mesma peça: a segunda apagava a troca da primeira sem aviso;
  - no Inbox, o texto digitado numa conversa passava para a próxima conversa aberta (podia ir para o lead errado).
- **Menores (corrigidos), entre outros:**
  - Pessoal: fatura do cartão em CSV com o mesmo sinal do Orion, e tela **Contas** no próprio Pessoal;
  - Orion: estorno numa conta coberta pelo EVO fica (antes sumia); **Desfazer** também apaga as perguntas do chat; sugestão do chat que abate custo aparece como "estorno de …";
  - Painel do Attend com o Chatwoot fora do ar mostra "sem dados", não zeros;
  - busca do Inbox sem acento e por telefone; nome de lead sem letra nem número recusado no Novo Lead e no CSV;
  - datas no horário de Brasília (Analytics dos bots, campanhas do Tracker, históricos de importação).
- **Manual:** capítulo novo **12. Integrações** (Chatwoot, WhatsApp, Instagram e o que fazer quando algo para).

**Como conferi:**
- cada correção testada no app com dados de teste, apagados depois;
- 685 testes automáticos passando, sem erro de tipos;
- `next build` de produção do último código ok; no servidor de produção, as telas do admin no computador e no celular, mais SDR e Visualizador no celular: nenhum erro e nenhuma rolagem lateral;
- cada commit com uma checagem independente, e os achados corrigidos no seguinte.

**Manuais em PDF** (capa, sumário com página e link, marcadores e "página N de M" no rodapé), enviados aqui na conversa:
- Manual do SalesHelix (genérico, 47 páginas): o mesmo texto de `docs/MANUAL.md`;
- Helix no Manifesto, Manual Completo e Manual da Ana: têm dados do cliente e **não** vão para o repositório. Guardar na pasta do cliente no servidor.

## Quarto e quinto testes de ponta a ponta (18/12, madrugada)

Pedido: "Quero helix inteiro ajustado e testado" e usar o limite até as 11h. Commits ca00971 a 98df6b8 no PR #15.

**Como foi:** sete testadores independentes:
- Gestão: Visão Geral, Agência, AI Ops, Prospecção, Automações, Comissão e quiz;
- Atendimento: Inbox, Attend, Follow-ups e Central;
- auditoria de segurança, só lendo o código;
- simulação do deploy das migrations num banco com dados;
- regressão das correções do terceiro teste;
- um "dia real" do CRM, com várias pessoas e abas ao mesmo tempo;
- Orion com três meses de extratos realistas (BB, Itaú, Nubank conta e cartão, EVO).

**Resultado:** 1 problema grave, 11 importantes e 51 menores. Todos corrigidos, menos os da seção 3.
- **Grave (corrigido):** as telas da Central (usuários, organizações, auditoria) só conferiam ADMIN no layout, e o Next pode pular o layout numa navegação. Agora cada página confere.
- **Importantes (corrigidos):**
  - uma aba desatualizada desfazia um "Ganho" e trocava o valor sem aviso. Agora é recusada e mostra o valor atual;
  - o Orion rateava entre os setores as saídas ainda não classificadas;
  - a Conciliação trocava alunos de mensalidade igual, casava cartão com Pix e usava o mesmo Pix em dois meses;
  - a fatura Nubank em CSV virava receita;
  - na Inbox, a mensagem enviada sumia ao trocar de conversa;
  - apagar um campo do contato mostrava "Salvo!" sem apagar;
  - o Analytics do Attend misturava clientes;
  - o mês e as datas do Attend e do AI Ops estavam no fuso errado;
  - mais dois na simulação de deploy, que viraram as checagens da seção 2.
- **Novidades que vieram dos testes:**
  - mover para Perdido pede o motivo;
  - estorno abate o custo do setor;
  - botão **Desfazer** no Histórico de importações do Orion, para o extrato importado na conta errada.

**Como conferi:**
- cada correção testada no app com dados de teste, apagados depois:
  - **quiz:** recusa texto invisível e dígitos repetidos, e o reenvio não mexe no lead manual;
  - **Kanban:** o selo de follow-up aparece no card na hora e some ao perder o lead, com o motivo gravado. "1500,555" grava R$ 1.500,56. Valor mudado em outra tela é recusado e a tela mostra o atual;
  - **Orion:** fatura Nubank na conta de cartão entrou com as compras como saída e o pagamento como transferência. O **Desfazer** apagou os 4 lançamentos, a importação e o mês;
  - **celular:** Fluxo de caixa, AI Ops e Visão Geral a 390 px sem rolagem lateral;
- 678 testes automáticos passando, sem erro de tipos;
- cada commit com uma checagem independente, e os achados corrigidos no seguinte.

**Depois, de madrugada (6300a08 a 98df6b8):** três rodadas de revisão do Orion, cada uma corrigida no commit seguinte, até a revisão aprovar:
- estorno na fatura do cartão abate a despesa (antes virava receita no P&L);
- a fatura em CSV guarda na conta o sinal das compras; juros, multa e "pagamento de boleto" não confundem;
- conta de luz/telefone não vira pagamento de fatura, e "NET EMPRESA" ou "VIA INTERNET" (canal do banco) não viram conta de consumo;
- Conciliação: Pix de aluno via Mercado Pago não é tratado como repasse do cartão; "Pix recorrente" não é cartão; o que casou com o mês vizinho aparece à parte;
- Desfazer avisa quando outra importação cobre o mesmo período;
- Follow-ups: lead reaberto volta para a agenda sem recarregar; `/attend` leva ao painel.

**Teste em produção com a Central ligada** (build do último código):
- 29 telas do admin no computador e no celular, mais SDR e Visualizador no celular: nenhum erro, nenhuma rolagem lateral; SDR e Visualizador não entram na Central;
- Central pela tela: dar acesso ao Orion e ao Tracker liberou as duas; login certo, login errado e "Usuário criado" apareceram na Auditoria com o horário de Brasília;
- dados de teste apagados depois.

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
