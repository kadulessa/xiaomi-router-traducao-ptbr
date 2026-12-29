# Tradução pt-BR para roteadores Xiaomi/Redmi (firmware MiWiFi chinês)

> Este projeto depende inteiramente da ferramenta
> **[xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher)**, de
> **[openwrt-xiaomi](https://github.com/openwrt-xiaomi)** — é ela quem abre
> SSH no roteador, instala o idioma e faz todo o trabalho pesado. Este
> repositório só adiciona um arquivo de tradução para ela usar e, à parte,
> um menu opcional em português (veja `menu-pt-wrapper/`). Crédito e
> agradecimento aos mantenedores do xmir-patcher.

Este pacote adiciona **português do Brasil** à interface web (LuCI) do
firmware original chinês de roteadores Xiaomi/Redmi da linha MiWiFi, usando
o recurso **"Install EN/RU languages"** da ferramenta
[xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher).

Ele **não troca o firmware** do roteador. A ferramenta abre SSH
temporariamente (usando uma falha conhecida do firmware chinês), copia um
pacote de idioma para dentro do sistema de arquivos já instalado e aplica um
patch que injeta a nova opção no seletor de idiomas. É reversível pela
própria ferramenta (opção "Uninstall EN/RU languages").

Testado em hardware real nos seguintes modelos:

- Xiaomi AX3000T (RD03) — funcionando.
- Redmi AX3000 (RA81) — funcionando.
- Xiaomi BE3600 2.5G (RD15) — **não é possível instalar**, veja a seção
  "Limitação: roteadores com `hackCheck` versão 3" abaixo.

Deve funcionar em qualquer roteador suportado pelo recurso de idioma do
xmir-patcher (ou seja, cujo SSH temporário o xmir-patcher consiga abrir —
veja a limitação abaixo), já que o arquivo de tradução usa exatamente as
mesmas chaves do `base.en.po` oficial do projeto.

## Limitação: roteadores com `hackCheck` versão 3 (ex: Xiaomi BE3600 2.5G)

Este pacote depende inteiramente do xmir-patcher conseguir abrir um SSH
temporário no roteador através de falhas conhecidas do firmware chinês
(`start_binding`, `arn_switch`, `Smartcontroller`, etc.). Em firmwares mais
novos, a Xiaomi corrigiu essas falhas — o próprio roteador reporta isso
como `hackCheck version = 3` ao conectar, e todas as tentativas de exploit
falham com `WARN: Exploits ... not working!!!` / `WARN: Exploit ...
not usable (hackCheck:3)`.

Testado num Xiaomi BE3600 2.5G (RD15), firmware 1.0.111: nenhum dos
exploits do xmir-patcher funciona, então não há como abrir SSH nem instalar
a tradução por este método. O roteador também não tem inglês nativo (só
`zh_cn`/`zh_hk`/`zh_tw` na API `get_languages`), então não há nem um
fallback em inglês para usar.

Não há solução segura *no roteador em si* para isso agora: as alternativas
seriam (a) esperar o projeto xmir-patcher adicionar um novo exploit para
firmwares com `hackCheck:3`, ou (b) fazer downgrade manual para um firmware
mais antigo e vulnerável — o que eu não recomendo, pois reduz de propósito
a segurança do roteador e pode não ser suportado oficialmente pela Xiaomi
para esse modelo. Construir ou distribuir uma firmware modificada (com a
tradução já embutida, dispensando o exploit) também não é uma rota que eu
siga aqui: seria necessário desempacotar, alterar e reempacotar um firmware
assinado/proprietário da Xiaomi — o risco de inutilizar (“brickar”) o
roteador é real (ao contrário do patch de idioma por cima do sistema já
instalado, que é só um ajuste reversível, flashear uma imagem inteira
alterada pode falhar na verificação de assinatura, falhar no meio do
processo, ou simplesmente não ser aceita, sem uma forma simples de
reverter) e também envolve redistribuir uma firmware derivada de um binário
com direitos autorais da Xiaomi, o que este projeto não faz.

**Alternativa sem SSH**: veja `extensao-navegador-rd15/` — uma extensão de
Chrome/Edge que traduz a interface só na tela do navegador, sem tocar no
roteador. Não depende de exploit nenhum, então funciona independente do
`hackCheck`, e sobrevive a qualquer atualização de firmware (porque não
instala nada no roteador).

## Status: **confirmado funcionando num Xiaomi AX3000T (RD03) real**

Testado em 2026-12-29 em dois roteadores físicos (AX3000T/RD03 e Redmi
AX3000/RA81): o seletor de idiomas mostra "Português (Brasil)" e
praticamente toda a interface está traduzida — o catálogo cobre mais de
2300 strings, reunidas a partir de uma varredura completa de todos os 106
templates HTML/JS da interface web dos dois roteadores (status,
configurações de Wi-Fi/rede/LAN, segurança, sistema, backup/restauração,
atualização, Mesh, LED, conexão por toque/NFC, WAN dupla, agregação de
portas LAN, Docker, memória virtual, Samba, DDNS, VPN, QoS, controle de
acesso, assistente de configuração inicial, mensagens de validação de
formulário, entre outras). Detalhes do processo e dos problemas encontrados
(e corrigidos) pelo caminho:

- O registro no seletor de idiomas (`data/lang_patch.sh`) é
  **obrigatório**, não opcional — sem editar esse arquivo, o `.lmo` sobe
  mas o idioma não aparece na lista.
- A desinstalação original (`data/lang_uninstall.sh`) **não limpa** os
  idiomas já registrados nem os `.lmo` extras — um idioma instalado uma
  vez fica preso no seletor para sempre, mesmo depois de "desinstalar".
  Corrigido em `lang_patch.pt-br.diff` / `scripts/apply_pt_br_translation.py`.
- O valor `luci.languages.pt-br=Português (Brasil)` **precisa de aspas**
  (tem espaço e parênteses) — sem aspas, o `uci set` falha em silêncio.
- **Pegadinha importante**: o identificador usado no `uci` (a *chave*,
  ex. `luci.languages.pt_br`) **não aceita hífen** — só letras, números e
  underscore (por isso os idiomas chineses nativos do roteador usam
  `zh_cn`, `zh_hk`, `zh_tw`, nunca `zh-cn`). Só que o **nome do arquivo**
  `.lmo` lido pelo motor de tradução (`luci.i18n`) é baseado no código de
  idioma do LuCI, que usa **hífen** (`base.pt-br.lmo`), não underscore.
  São dois namespaces diferentes: a chave do `uci` tem que ser `pt_br`
  (underscore), mas o arquivo final tem que se chamar `base.pt-br.lmo`
  (hífen). Usar o mesmo "nome" para os dois quebra um ou outro. O
  `data/base.pt-br.po` deste repositório e o `lang_patch.sh` corrigido já
  refletem essa distinção.
- Algumas telas (ex: "灯效控制"/controle de LED, "添加Mesh子路由"/adicionar
  Mesh) usam o sistema de tradução normal (`<%:texto%>`), só que com
  strings que nunca tinham entrado no catálogo `base.en.po` original (são
  recursos mais novos do firmware). Foram extraídas direto dos templates
  do roteador e adicionadas ao catálogo aqui.
- Algumas strings estão **fixas direto no HTML/JS** dos templates, sem
  passar pelo sistema de tradução `<%:texto%>` (ex: a palavra "频段"/faixa
  de frequência na tela inicial, dentro de `<span>频段</span>`, ou textos
  dentro de diálogos de confirmação montados via JavaScript). Essas não são
  corrigíveis só editando o catálogo `.po`. Depois de identificar e
  corrigir manualmente todas as que encontrei nos dois roteadores de teste
  (ver `scripts/patch_hardcoded_strings.py`), esse tipo de caso ficou raro,
  mas pode não cobrir 100% dos modelos/firmwares. Ver "Limitações
  conhecidas".

### Importante: isso não sobrevive a uma atualização de firmware

Atualizar o firmware reflasheia o sistema de arquivos inteiro e apaga os
arquivos que este pacote instala (incluindo a pasta de auto-reaplicação no
reboot). **Depois de qualquer atualização de firmware, é preciso rodar de
novo a opção "Instalar idiomas"** do xmir-patcher (não precisa repetir o
`apply_pt_br_translation.py`, a não ser que você baixe uma cópia nova do
xmir-patcher).

## O que tem aqui

- `extensao-navegador-rd15/` — extensão de navegador (Chrome/Edge) que
  traduz a interface só na tela, sem SSH e sem alterar o roteador. Única
  opção para roteadores com `hackCheck:3` (ex: BE3600/RD15), mas funciona
  em qualquer roteador MiWiFi chinês. Veja o README dentro da pasta.
- `data/base.pt-br.po` — arquivo de tradução pronto, no formato que o
  xmir-patcher espera (mesmo formato de `data/base.en.po` e
  `data/base.ru.po` do projeto original).
- `lang_patch.pt-br.diff` — ajuste **obrigatório** em `data/lang_patch.sh`
  para o pt-BR aparecer no seletor de idiomas (veja "Como usar"), e um
  ajuste em `data/lang_uninstall.sh` para a desinstalação limpar de
  verdade os idiomas antes registrados (sem isso, um idioma já instalado
  uma vez fica preso no seletor mesmo depois de "desinstalar" — veja
  "Status").
- `menu-pt-wrapper/` — um menu interativo opcional em português para rodar
  o xmir-patcher (em vez de traduzir os arquivos originais dele, que não
  têm licença declarada, escrevemos um menu próprio do zero que só chama os
  scripts originais sem modificá-los). Veja o README dentro da pasta.
- `scripts/traduzir_tudo.py` — **script recomendado**: roda, em sequência,
  `apply_pt_br_translation.py`, a instalação do idioma direto por SSH (sem
  precisar abrir o menu do xmir-patcher) e `patch_hardcoded_strings.py`,
  tudo com um único comando (veja "Como usar" abaixo). Único pré-requisito:
  o SSH do roteador já estar habilitado.
- `scripts/apply_pt_br_translation.py` — aplica só a parte local
  automaticamente: copia o catálogo, remove o russo e corrige os dois
  scripts shell. Usado por `traduzir_tudo.py`; chame direto só se quiser
  rodar os passos separadamente (veja "Como usar").
- `scripts/find_missing_translations.py` e `scripts/merge_translations.py`
  — ferramentas para quem quiser **contribuir** ampliando a tradução (veja
  "Contribuindo com mais traduções" abaixo).
- `scripts/patch_hardcoded_strings.py` — corrige, direto no roteador via
  SSH/SCP, os textos chineses que estão escritos literalmente no HTML/JS
  dos templates (fora do catálogo `.po`/`.lmo`, ver "Limitações
  conhecidas"). Faz backup do arquivo original de cada template tocado
  como `<arquivo>.orig-ptbr` no próprio roteador antes de qualquer
  alteração, e pode ser rodado várias vezes sem problema. Uso:
  ```
  C:\xmir-patcher-main\python\python.exe scripts\patch_hardcoded_strings.py 192.168.1.1 192.168.1.2
  ```
  (liste um ou mais IPs de roteadores; o script ignora, sem erro, qualquer
  arquivo da lista que não exista naquele modelo específico). Precisa de
  `gateway.py` do xmir-patcher na mesma pasta de onde é executado (ou
  copie `patch_hardcoded_strings.py` para dentro de `xmir-patcher-main\python\`
  por causa da restrição de import do Python embarcado).

## Como usar (recomendado: um único script, 100% automático)

Pré-requisito único: o **SSH do roteador já precisa estar habilitado**.
Isso é uma etapa própria do xmir-patcher (ele usa uma falha conhecida do
firmware chinês para abrir o SSH, de forma diferente para cada
modelo/versão de firmware) e por isso continua sendo feita pelo menu
interativo dele:

1. Baixe o [xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher)
   (o botão verde "Code → Download ZIP" no GitHub) e extraia em alguma
   pasta, por exemplo `C:\xmir-patcher-main`.
2. Rode `run.bat` dentro dessa pasta e escolha a opção **"Conectar"**,
   informando o IP do roteador. Isso só precisa ser feito uma vez por
   roteador (o SSH, depois de aberto, continua disponível).

A partir daqui, **tudo o resto é automático**. Baixe ou clone este
repositório e rode, usando o Python embarcado que já vem dentro do
próprio xmir-patcher (não precisa instalar Python):

```
C:\xmir-patcher-main\python\python.exe scripts\traduzir_tudo.py C:\xmir-patcher-main 192.168.1.1
```

(troque o caminho e o IP pelos seus — dá para informar vários roteadores
de uma vez, por exemplo `... traduzir_tudo.py C:\xmir-patcher-main 192.168.1.1 192.168.1.2`,
cada um recebe a tradução completa).

Esse único comando faz tudo o que fizemos manualmente, roteador por
roteador, para chegar numa tradução completa:

1. Copia `data/base.pt-br.po` para dentro do xmir-patcher, remove o russo
   (`base.ru.po`/`.lmo`, se existirem) e corrige `data/lang_patch.sh` e
   `data/lang_uninstall.sh` (o que `scripts/apply_pt_br_translation.py`
   já fazia sozinho).
2. Compila o catálogo para `.lmo`, envia para o roteador e roda a
   instalação do idioma — o equivalente exato à opção **"Instalar
   idiomas"** do menu do xmir-patcher, só que direto por SSH, sem precisar
   abrir o menu. Depois já troca o idioma padrão do painel para Português
   (Brasil) automaticamente (sem isso, o painel abriria em inglês e seria
   preciso trocar manualmente no seletor de idiomas).
3. Corrige, direto no roteador, as strings que estão escritas literalmente
   no HTML/JS dos templates e por isso não são alcançadas só pelo catálogo
   (`scripts/patch_hardcoded_strings.py` — ver "Limitações conhecidas").

Pode rodar esse comando quantas vezes quiser: cada passo é idempotente
(não duplica nada, não refaz o que já está certo) e qualquer arquivo de
template alterado no roteador é salvo com backup automático
(`<arquivo>.orig-ptbr`) antes da primeira alteração.

**Depois de qualquer atualização de firmware**, o roteador volta ao chinês
original (a atualização apaga esses arquivos) — basta rodar o mesmo
comando de novo, não precisa repetir o passo "Conectar" (o SSH geralmente
continua ativo; se não continuar, repita o passo 2 antes).

Para desinstalar (voltar ao chinês original sem atualizar o firmware), use
a opção de desinstalação do menu do xmir-patcher (`run.bat` → "Desinstalar
idiomas") — ela reverte os arquivos originais guardados em backup pelo
próprio xmir-patcher. Os arquivos tocados por
`scripts/patch_hardcoded_strings.py` ficam com backup em
`<arquivo>.orig-ptbr` no próprio roteador, e podem ser restaurados
manualmente por SSH (`cp arquivo.orig-ptbr arquivo`) se quiser desfazer só
essa parte.

### Como usar (passo a passo, sem o script tudo-em-um)

Se preferir rodar cada etapa separada (por exemplo, para entender o que
está acontecendo, ou se quiser usar o menu em português de
`menu-pt-wrapper/`):

1. Rode `scripts\apply_pt_br_translation.py C:\xmir-patcher-main` (prepara
   o catálogo localmente).
2. Rode `run.bat` (ou `run-br.bat`) e escolha **"Instalar idiomas"**.
3. Troque o idioma do painel em `Configurações do sistema → Idioma`, se
   não tiver aberto automaticamente em português.
4. Rode `scripts\patch_hardcoded_strings.py 192.168.1.1` (corrige as
   strings fixas no HTML/JS).

### Como usar (manual, sem o script)

Se preferir editar à mão: copie `data/base.pt-br.po` para a pasta `data/`
do xmir-patcher e aplique as mudanças descritas em `lang_patch.pt-br.diff`
em `data/lang_patch.sh` e `data/lang_uninstall.sh` — o diff explica cada
mudança e por quê.

## Como foi feito (e como foi verificado sem acesso a um roteador para teste)

O firmware chinês guarda os textos da interface de duas formas:

1. Como strings de template Lua/HTML, traduzidas via arquivo `.lmo`
   (equivalente compilado de um `.po` do gettext), chave = hash da string
   original em chinês.
2. Como textos vindos de arquivos `.lmo` **já compilados de fábrica**, para
   os quais o texto original em chinês não está disponível — só sobrou o
   hash. O `base.en.po` do próprio xmir-patcher preserva esses casos como
   linhas `msgid 0x........` (hash direto, sem texto), ao lado das entradas
   normais `msgid "texto chinês"`.

O processo que segui:

1. Baixei `data/base.en.po` oficial do xmir-patcher (1903 blocos de
   tradução).
2. Traduzi cada uma das ~1900 strings em inglês para português do Brasil,
   item por item.
3. Para gerar o `.po` final, reescrevi o parser no mesmo algoritmo que o
   `po2lmo.py` do próprio projeto usa para compilar o `.lmo` (em vez de um
   parser improvisado), porque o arquivo de origem tem uma entrada com
   quebra de linha malformada que um parser ingênuo interpreta errado. Isso
   deu uma lista "autoritativa" de 1902 blocos realmente reconhecidos pelo
   compilador.
4. Montei `base.pt-br.po` preservando **exatamente** os mesmos `msgid`
   (texto chinês ou hash) do `base.en.po` original, trocando só o `msgstr`
   pela tradução em português.
5. **Validação automática**: compilei `base.pt-br.po` e o `base.en.po`
   oficial com o `po2lmo.py` do próprio projeto e comparei:
   - Quantidade de entradas compiladas: **1828 em ambos**.
   - Conjunto de chaves (hashes) de busca: **idêntico nos dois arquivos**
     (0 chaves só no inglês, 0 só no português).

   Isso garante que, tecnicamente, cada string que o inglês traduz, o
   português também traduz, usando a mesma chave de busca — ou seja, o
   patch vai encontrar e substituir exatamente os mesmos textos na tela
   que o pacote em inglês já substitui.
6. Também rodei um verificador automático comparando marcadores (`{$0}`,
   números, siglas como "WPA3") entre o inglês original e cada tradução,
   para pegar traduções trocadas de posição — encontrei e corrigi dois
   erros de alinhamento assim antes de finalizar.

O que essa validação **não cobre**: a aparência real na tela (textos em
português tendem a ser mais longos que em chinês ou inglês, e podem
estourar botões ou caixas pequenas), e nomes de cidades/fusos horários que
mantive como no original em inglês (não traduzi "Nova York" versus "New
York" de forma consistente em 100% dos casos — city names foram
traduzidos quando o nome em português é de uso comum no Brasil).

## Limitações conhecidas

- Não traduzi literalmente do chinês original: a maior parte veio do
  `base.en.po` (inglês) do próprio xmir-patcher, que já é uma tradução da
  Xiaomi/comunidade; o restante (strings mais novas, não presentes no
  `base.en.po`) foi extraído e traduzido direto do chinês original dos
  templates do roteador. Pode haver pequenas imprecisões herdadas dessas
  traduções.
- Tradução feita com apoio de IA (Claude), revisada item a item quanto a
  alinhamento e coerência, mas não revisada por um tradutor humano nativo
  especializado em redes.
- Uma varredura completa de todos os templates da interface web (106
  arquivos) foi feita e todas as strings encontradas (mais de 2300 no
  total) já estão traduzidas e no catálogo. Ainda assim, telas muito raras
  ou condicionais (que só aparecem em certos modelos/firmwares) podem ter
  sido deixadas de fora da varredura — ajuda é bem-vinda (veja "Contribuindo
  com mais traduções" abaixo).
- Algumas strings ficam fixas direto no HTML/JS do firmware, sem passar
  pelo sistema de tradução — não são corrigíveis só editando o `.po`.
  Identifiquei e corrigi manualmente todas as que encontrei nos dois
  roteadores de teste (AX3000T/RD03 e Redmi AX3000/RA81), inclusive casos
  em que o mesmo texto chinês é usado para exibição **e** para comparação
  em JavaScript (ex: seletor de canal "automático", nome de dispositivo
  Mesh) — nesses casos traduzi os dois lados juntos para não quebrar a
  lógica. Ver `scripts/patch_hardcoded_strings.py` e "Status" acima.
  Dois casos foram deixados em chinês de propósito, por risco: a lógica do
  agendador de reinicialização (`inc/sysinfo.js.htm`), que usa os nomes dos
  dias da semana tanto para exibir quanto para comparar internamente (sem
  como testar ao vivo com segurança), e os documentos legais
  (`inc/agreement*.htm`, `inc/privacy*.htm`), por serem dezenas de
  parágrafos de texto jurídico denso.
- Não revisei a tela inteira em busca de texto cortado ou campos
  estourados (textos em português tendem a ser mais longos que em chinês).
- O repositório `openwrt-xiaomi/xmir-patcher` não declara uma licença
  explícita no GitHub. Antes de abrir um PR lá com este arquivo, vale
  perguntar aos mantenedores sobre os termos de contribuição.

## Contribuindo com mais traduções

Ainda falta traduzir bastante coisa (veja "Limitações conhecidas"). Para
ajudar:

1. Conecte no roteador pelo xmir-patcher normalmente (opção "Conectar") e,
   com a sessão ativa, rode:

   ```
   C:\xmir-patcher-main\python\python.exe scripts\find_missing_translations.py 192.168.1.1 C:\xmir-patcher-main
   ```

   (troque o IP pelo do seu roteador). Isso baixa todos os templates da
   interface web, encontra o que ainda não está traduzido e salva em
   `scripts/missing_translations.json`.
2. Traduza esse arquivo para português do Brasil — peça para uma IA
   (ChatGPT, Claude, etc.) converter para um dicionário
   `{"texto chinês": "tradução", ...}`, mantendo qualquer coisa entre
   chaves (`{$nome}`) exatamente igual.
3. Aplique e já envie direto para o roteador:

   ```
   C:\xmir-patcher-main\python\python.exe scripts\merge_translations.py traducoes_novas.json C:\xmir-patcher-main 192.168.1.1
   ```
4. Abra um Pull Request aqui com o `data/base.pt-br.po` atualizado.

## Contribuindo de volta para o projeto original

A ideia é que este pacote sirva de base para um PR em
<https://github.com/openwrt-xiaomi/xmir-patcher> adicionando
`data/base.pt-br.po` oficialmente, para quem tiver esses roteadores e quiser
a interface em português sem precisar baixar um arquivo à parte.
