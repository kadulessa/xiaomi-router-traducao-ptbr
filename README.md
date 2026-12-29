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

Testado (via análise estática, descrita abaixo) nos seguintes modelos, que
é o que eu tinha disponível para verificar:

- Xiaomi AX3000T (RD03)
- Redmi AX3000 (RA81)

Deve funcionar em qualquer roteador suportado pelo recurso de idioma do
xmir-patcher, já que o arquivo de tradução usa exatamente as mesmas chaves
do `base.en.po` oficial do projeto (veja "Como foi verificado" abaixo).

## Status: **em teste num Xiaomi AX3000T (RD03) real, ainda não 100% confirmado**

Testado em 2026-12-29 num roteador físico (RD03, firmware 1.0.64):

- O `.lmo` em pt-BR é gerado e instalado sem erro pelo próprio
  xmir-patcher.
- O registro no seletor de idiomas (`data/lang_patch.sh`) é
  **obrigatório**, não opcional — sem editar esse arquivo, o `.lmo` sobe
  mas o idioma não aparece na lista (confirmado).
- A desinstalação original (`data/lang_uninstall.sh`) **não limpa** os
  idiomas já registrados nem os `.lmo` extras — um idioma instalado uma
  vez fica preso no seletor para sempre, mesmo depois de "desinstalar"
  (confirmado; corrigido em `lang_patch.pt-br.diff`).
- O valor `luci.languages.pt-br=Português (Brasil)` **precisa de aspas**
  (tem espaço e parênteses) — sem aspas, o `uci set` falha em silêncio e
  só o inglês é registrado (confirmado). Corrigido com aspas no diff;
  **ainda aguardando confirmação** de que o pt-BR aparece no seletor com
  a correção.

Ainda não revisei a tela inteira em busca de texto cortado ou campos
estourados. Se você testar, abra uma *issue* relatando o que viu.

## O que tem aqui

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

## Como usar

1. Clone o [xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher).
2. Copie `data/base.pt-br.po` deste pacote para a pasta `data/` do clone.
3. **Aplique o ajuste de `lang_patch.pt-br.diff` em `data/lang_patch.sh`.**
   Esse passo é obrigatório: o `lang_patch.sh` original só registra
   manualmente inglês e russo no seletor de idiomas (duas linhas fixas,
   `uci set luci.languages.en=...` / `...ru=...`); ele não detecta sozinho
   cada `.po` que existe na pasta. Sem editar isso, o `.lmo` em português é
   gerado e instalado normalmente, mas **não aparece no seletor** — foi
   exatamente o que aconteceu no primeiro teste real (veja "Status" acima).
   Se você também não quiser o russo, apague `data/base.ru.po` (e o
   `.lmo` gerado, se já existir) antes de instalar, e remova a linha do
   russo do `lang_patch.sh` (o diff já mostra como deve ficar).
4. Siga as instruções normais do xmir-patcher para abrir SSH no roteador e
   use a opção **"5 - Install EN/RU languages"** do menu (`menu.py`). A
   ferramenta converte e envia automaticamente qualquer `.po` que estiver
   na pasta `data/`.
5. Depois de instalado, troque o idioma do painel do roteador (em
   `Configurações do sistema → Idioma`, ou o equivalente em chinês/inglês).
   Se você já tinha instalado antes sem o ajuste do passo 3, rode primeiro
   a opção de desinstalar (em "8 - Other functions → Uninstall EN/RU
   languages") e depois instale de novo, para que o `lang_patch.sh`
   corrigido seja executado.

Para desinstalar (voltar ao chinês original), use a opção correspondente de
desinstalação no mesmo menu — ela reverte todos os arquivos originais que
foram guardados em backup antes do patch.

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

- Não traduzi literalmente do chinês original: traduzi a partir do
  `base.en.po` (inglês) do próprio xmir-patcher, que já é uma tradução da
  Xiaomi/comunidade. Pode haver pequenas imprecisões herdadas dessa segunda
  tradução.
- Tradução feita com apoio de IA (Claude), revisada item a item quanto a
  alinhamento e coerência, mas **não revisada por um tradutor humano nativo
  especializado em redes** nem testada visualmente num roteador ainda.
- O repositório `openwrt-xiaomi/xmir-patcher` não declara uma licença
  explícita no GitHub. Antes de abrir um PR lá com este arquivo, vale
  perguntar aos mantenedores sobre os termos de contribuição.

## Contribuindo de volta para o projeto original

A ideia é que este pacote sirva de base para um PR em
<https://github.com/openwrt-xiaomi/xmir-patcher> adicionando
`data/base.pt-br.po` oficialmente, para quem tiver esses roteadores e quiser
a interface em português sem precisar baixar um arquivo à parte.
