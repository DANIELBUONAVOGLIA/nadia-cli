---
name: vinheta
description: Cria vinhetas 3D cinematográficas de logo (intro de estúdio estilo "câmera rasante sobre ouro líquido ao nascer do sol → grua revelando o logo → letreiro voando → brilhos") renderizadas com Blender/Cycles em Python, com trilha original sintetizada. Use quando o usuário pedir vinheta, intro de logo, abertura animada, logo animado 3D ou "uma vinheta igual a da DNAI / Tribunus" para qualquer marca. Inclui o pipeline completo, templates de cena (logo de letras e logo-medalha), render parcial para correções e checklist dos defeitos já encontrados.
---

# Vinheta 3D de logo

Pipeline usado nas vinhetas **DNAI Global Studio** (logo de letras) e **Tribunus.IA** (logo-medalha). Resultado: MP4 1920×1080, 24 fps, 13,5 s (324 quadros), com trilha original.

Princípios pedidos pelo cliente:
- **Fidelidade à referência**: qualidade, estilo visual e *tipo de movimento* da referência (ex.: intro estilo Morgan Creek). Reutilizar o estilo, **nunca** o logo nem a música da referência (direitos autorais).
- As **formas do logo do cliente** são o cenário: a câmera voa *dentro* da forma do logo antes de revelá-lo.
- Nada de movimentos bruscos que não existam na referência (ver "Câmera").

## 0. Ambiente

```bash
SP=<scratchpad>
cd $SP && uv venv -q -p /usr/bin/python3.11 bvenv && VIRTUAL_ENV=bvenv uv pip install -q bpy==4.2.0 numpy opencv-python-headless pillow
```
- `bpy` 4.2 roda como módulo Python (sem GUI). Execute scripts direto: `bvenv/bin/python scene.py` (não usar `exec`, `__file__` some).
- Sem GPU: Cycles em CPU. ffmpeg do sistema para montar o vídeo.
- Referências do YouTube não abrem no container: peça ao usuário para subir o vídeo no Drive e baixe pelo conector Google Drive. Logo idem (PNG com alfa ideal; JPG funciona).
- Mostre o logo ao usuário primeiro para confirmar que é o arquivo certo.

Estrutura de trabalho:
```
$SP/<marca>/logo.(png|jpg)
$SP/<marca>/work/{prep.py, scene.py, render.py, audio.py, campose.py}
```
Copie `scripts/*` e o template adequado de `templates/` desta skill para `work/`.

## 1. Estudar a referência
Extraia quadros (`ffmpeg -i ref.mp4 -vf fps=2 ref_%03d.jpg`) e monte contact sheets. Anote os tempos dos beats. O roteiro padrão (já casado com `audio.py`):

| Quadros | Tempo | Beat |
|---|---|---|
| 1–60 | 0–2,5 s | fade-in; câmera rasante sobre ouro líquido dentro da forma do logo |
| 30–118 | 1,2–4,9 s | sol nasce no horizonte (brilho + reflexo + streaks) |
| 115–175 | 4,8–7,3 s | câmera desacelera, **sobe e recua (grua)**, sol se apaga |
| 140–222 | | estúdio acende; (medalha) ouro escoa revelando o relevo |
| 186–240 | 7,8–10 s | demais elementos/letreiro voam para o lugar (ease-out forte) |
| 236 | 9,83 s | **impacto** na trilha = logo assentado |
| 238–298 | | luz "sweep" passa pelo logo |
| 256 / 272 | 10,7 / 11,3 s | brilhos (sparkles) com chimes |
| 300–324 | | fade-out por exposição |

## 2. Preparar as formas (prep)
Coordenadas: pixel → mundo com `S=0.01`, origem no centro do logo (`px(x,y) = ((x-CX)*S, -(y-CY)*S)`).

**Logo de letras** (`templates/letras_trace.py` + `letras_scene.py`):
- Máscaras por cor (ouro vs preto) via OpenCV; contornos `RETR_CCOMP` + `approxPolyDP` viram curvas 2D com furos, extrudadas e convertidas em malha.
- Se o logo tem lados 3D desenhados, o trace automático fica serrilhado: **defina os polígonos das letras principais à mão** (como A e I da DNAI).
- Letras-canal: anel externo (contorno externo + contorno interno erodido ~16 px) + base; ouro líquido = grade densa (2 px) recortada pela máscara erodida ~8 px.

**Logo-medalha / emblema com relevo** (`templates/medalha_prep.py` + `medalha_scene.py`):
- Meça centro e raio da moeda (bbox do threshold) e do letreiro.
- Heightmap do relevo a partir da própria imagem: `0.65*(passa-alta da luminância) + 0.35*luminância`, normalizado; malha em grade de 1 px recortada no disco, z = 0.02 + h·0.085.
- Cor do material = a própria imagem projetada (coordenadas de objeto), com saturação/valor aumentados, metálico, rugosidade pela luminância.
- Borda (lip) da moeda serve de parede para o ouro líquido; o líquido **escoa** (z 0.19 → −0.06, frames 150–222) revelando o relevo e depois é ocultado (`hide_render`).
- Letreiro: trace a 4× (upscale cúbico + blur) para contornos lisos.
- Imagem pequena = relevo menos nítido: peça versão maior do logo se houver.

## 3. Cena (scene.py)
Elementos comuns nos dois templates — reaproveite:
- **Ouro líquido**: 2 modificadores Displace (texturas CLOUDS dirigidas por empties em movimento) + Subsurf render 1; força diminui na revelação.
- **Mundo**: brilho de sol (pow 900/120/12 na direção do sol) × `SunK` animado + faixa de horizonte; mistura para um "estúdio" (hemisfério + softboxes) via `StudioFac`.
- **Sol**: point light + esfera emissiva no horizonte, na direção do olhar inicial da câmera.
- **Luzes**: Key, Rim, Sweep (atravessa o logo no fim), fill da abertura, (medalha) Rake rasante para marcar o relevo.
- **Backdrop**: plano emissivo com gradiente radial na cor de fundo do logo (âmbar DNAI, carvão Tribunus) + ruído leve.
- **Fly-ins**: empty pai com keyframes e handles editados para ease-out forte.
- **Render**: Cycles, OIDN, motion blur 0.5, DOF no alvo da câmera, AgX Medium High Contrast, glossy bounces 3, clamp indireto 8, persistent data; compositor Fog Glow + Streaks + dispersão de lente; exposição −6→0 (fade-in) e 0→−8 (fade-out).

### Ícone no flare do sol (opcional, aprovado na Tribunus)
Um "fantasma" do ícone do logo surge dentro do brilho do sol (frames ~50–142):
- `templates/medalha_icone_flare.py` extrai o ícone de uma imagem em alta resolução como máscara de luz (passa-alta do relevo + massa da figura, vinheta suave, cortes de letras com borda esfumada) → `work/icon.png`.
- Na cena: plano emissivo aditivo (Transparent + Emission × alpha) em frente ao sol, `ICON_H` (altura, padrão 4.0) e `ICON_S` (força, aprovado 5.0), aparece/some acompanhando o sol; `hide_render` fora do trecho.
- O DOF apaga linhas finas: ícone pequeno demais some. Gere 2 variações do quadro ~96 e **peça aprovação do quadro antes** de renderizar o trecho.

## 4. Câmera — regras (lição do "giro rápido")
- Track To com `UP_Y`. **A câmera nunca pode passar por cima/atrás do alvo**: se cruzar, o yaw gira ~180° em menos de 2 s (foi o defeito que o cliente reprovou na DNAI).
- Movimento após o voo rasante = **grua**: desacelera, sobe e recua, sempre olhando para o logo; yaw total ≤ ~25°.
- Sempre verifique numericamente antes de renderizar: rode `campose.py` e imprima yaw/pitch por quadro (yaw = atan2(fw.x, fw.y)). Variação brusca = refazer keys.
- Lentes 22 → 33 mm; f-stop 5.6 → 16 no fim.
- Enquadramento final: logo ocupando ~75–80 % da largura, câmera quase de topo (pitch ~−82°) com leve inclinação.

## 5. Testes antes do render final
1. Quadros soltos em 640×360, 10 samples (~4 s/quadro): `RX=640 RY=360 SAMPLES=10 python render.py cena.blend test1 20,70,110,150,185,205,236,290`.
2. Contact sheet com PIL e **olhe** cada quadro.
3. Prévia completa opcional em 960×540 (~8 s/quadro) com áudio para o cliente aprovar movimento.

### Checklist de defeitos já vistos
- **Buraco/rasgo preto no ouro líquido**: o deslocamento fez o líquido descer abaixo do topo da base. Suba o líquido / desça a base / reduza a força do Displace.
- **Borda com cara de papel-alumínio amassado**: bump do material da borda → 0.
- **Ouro preto/sem brilho**: metal não tem o que refletir → mundo/estúdio mais claro e mais quente (cor do mundo ~ (1.0, 0.74, 0.45)).
- **Faixa branca estourada no líquido**: area light refletida no espelho → `light.visible_glossy = False` na luz de preenchimento; reduzir sol.
- **Pontinhos pretos no céu**: esferas emissivas com força 0 (sol, sparkles) → keyframe `hide_render` enquanto apagadas.
- **~1 s quase preto antes do logo**: estúdio/key light entrando tarde → antecipar `StudioFac` e Key (começar em ~140).
- **Sol enorme/persistente quando a câmera sobe**: animar `SunK` e a energia do sol para zerar até ~160.
- **Texto ilegível**: clarear o backdrop / material do texto.
- **Ouro alaranjado ou Dn cinza**: reajustar cores base e cor do mundo.
- **DOF exagerado**: subir f-stop.

## 6. Render final
```bash
cd work && SKIP=1 RX=1920 RY=1080 SAMPLES=14 ../../bvenv/bin/python render.py cena.blend final 1-324 > final.log 2>&1
```
- ~30–40 s/quadro em 4 núcleos ≈ 3–3,5 h. Rode em background com timeout máximo (2 h); se for morto, **reinicie com o mesmo comando**: `SKIP=1` pula quadros prontos.
- Acompanhe com `grep -c FRAME final.log`.

### Correção parcial (refazer só o trecho)
1. Antes de editar, salve as poses: `python campose.py cena.blend pose_old.json`.
2. Edite `scene.py`, reconstrua o .blend, gere `pose_new.json` e compare: só os quadros cuja câmera/animação mudou precisam de render. Keys Bezier auto-clamped alteram também o segmento vizinho — confira.
3. Faça backup (`cp -r final final_vN`), apague só os quadros afetados e rode o render com o intervalo (`61-239`) e `SKIP=1`.
4. Confira as emendas (quadro antes/depois de cada borda) num contact sheet.
- Prévias em resolução/configuração diferentes **não** podem ser misturadas com o final.

## 7. Trilha e entrega
- `python audio.py trilha.wav` → 48 kHz estéreo, 13,5 s: drone, vento, shimmer quando o sol nasce, riser, **impacto em 9,83 s**, acorde tipo metais em Ré maior, chimes nos brilhos, reverb. Se mudar os tempos da animação, ajuste `T0` e os chimes.
- Não é possível ouvir o áudio: sempre peça feedback da trilha ao usuário.
- Montagem:
```bash
ffmpeg -y -framerate 24 -i final/f%04d.png -i trilha.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart vinheta_1080p.mp4
```
- Gere um contact sheet do MP4 final (`select=eq(n\,30)+...,tile=2x3`), confira e envie o arquivo ao usuário. Ofereça subir na pasta do Drive do cliente.
- Versione as entregas (`_v2`, `_v3`) e guarde os quadros anteriores.

## 8. Cartela com textos (slogans) e segurar no final
Pedido aprovado na Tribunus: frases PNG com fundo transparente entram com motion depois do logo assentar e a cartela fica ~3 s antes do fade.
- Estenda a cena: `FEND` 324 → 416; mantenha os empties das ondas com key em 324 (senão o líquido muda nos quadros já prontos); acrescente key de câmera em 416 (deriva lenta); exposição `(300,0),(392,0),(416,-8)`. Rode `scripts/campose_expo.py` antes/depois e confirme que 1–299 não mudaram (≤ poucos mm); renderize só 300–416.
- Textos em pós (2D, nítidos): `scripts/cartela_textos.py final comp pose.json 270-416` — fade + desfoque→nítido + leve deslize/escala, ease-out; posições/larguras pela referência do cliente; acompanha o fade de exposição e escurece até preto total no fim (os sparkles ficavam como pontinhos).
- Trilha: `scripts/audio_estendido.py` (17,34 s; acorde sustentado sob a cartela).
- Monte com os quadros de `comp/` (links para 1–269 + compostos).

## Arquivos desta skill
- `scripts/render.py` — renderiza quadros (`blend outdir a-b|lista`; env RX, RY, SAMPLES, SKIP).
- `scripts/campose.py` — exporta pose da câmera por quadro (para diff e verificação de giro).
- `scripts/audio.py` — trilha original sintetizada.
- `templates/letras_trace.py`, `templates/letras_scene.py` — vinheta DNAI (logo de letras com canal de ouro líquido).
- `templates/medalha_prep.py`, `templates/medalha_scene.py` — vinheta Tribunus (moeda em relevo que emerge do ouro líquido + letreiro).
Os templates têm valores do logo original (coordenadas, polígonos, cores): adapte ao novo logo.
