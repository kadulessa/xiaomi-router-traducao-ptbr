# Extensão de navegador: tradução pt-BR sem SSH (Chrome/Edge)

Esta é uma alternativa para roteadores onde o xmir-patcher **não consegue**
abrir SSH (ex: Xiaomi BE3600 2.5G / RD15 com `hackCheck:3`, veja o README
principal). Em vez de alterar algo no roteador, a extensão traduz a
interface **só na tela**, dentro do próprio navegador — o roteador continua
100% em chinês por dentro, nada é enviado a ele além das requisições normais
que o próprio painel já faz.

Por isso:

- **Nunca** atrapalha um login nem quebra nada no roteador (diferente do
  patch por SSH, aqui não existe risco de corromper um arquivo do sistema).
- **Sobrevive a qualquer atualização de firmware** — não há nada instalado
  no roteador para a atualização apagar.
- Funciona totalmente **offline** (o dicionário já vem embutido no arquivo
  `dict.js`, não faz nenhuma requisição a servidores externos).
- Só traduz o que você vê na tela; não altera nenhuma configuração.

## O que ela faz

1. Roda só quando você acessa `http://192.168.4.1/*` (ajuste o IP no
   `manifest.json` se o seu roteador usar outro endereço).
2. Varre o texto da página e troca cada trecho em chinês encontrado no
   dicionário (`dict.js`, gerado a partir de `data/base.pt-br.po` do
   repositório principal, mais algumas strings da tela inicial de boas-vindas
   que não fazem parte do catálogo da interface administrativa).
3. Fica observando a página (`MutationObserver`) porque o painel do MiWiFi
   carrega e troca pedaços da tela via JavaScript depois do carregamento
   inicial — uma tradução única, feita só ao abrir a página, perderia esse
   conteúdo carregado depois.

## Como instalar (Chrome ou Edge)

1. Baixe esta pasta (`extensao-navegador-rd15/`) para o seu computador.
2. Abra `chrome://extensions` (ou `edge://extensions` no Edge).
3. Ative o **"Modo de desenvolvedor"** (canto superior direito).
4. Clique em **"Carregar sem compactação"** (*Load unpacked*) e selecione
   esta pasta.
5. Acesse `http://192.168.4.1` normalmente — a interface deve aparecer
   traduzida.

## Se faltar alguma tradução

O painel do roteador tem muitas telas; é normal que algum texto mais raro
ainda não esteja no dicionário. Para adicionar:

1. Abra as Ferramentas do Desenvolvedor (F12), identifique o texto em
   chinês que não traduziu.
2. Abra `dict.js` e adicione uma nova linha ao objeto no mesmo formato
   (`"texto chinês":"tradução em português",`).
3. Recarregue a extensão em `chrome://extensions` (botão de atualizar no
   card da extensão) e recarregue a página do roteador.

Ou abra uma *issue*/PR no repositório principal com o texto que faltou.

## Limitações

- Só traduz o que está em texto/atributos HTML. Imagens com texto embutido
  (nenhuma conhecida neste painel) não seriam traduzidas.
- Campos de formulário (`<input>`/`<textarea>`) não têm o valor digitado
  alterado — só o `placeholder` (texto de exemplo) é traduzido, nunca o que
  você digitou.
- Como é tradução por substituição de texto, frases maiores em português
  podem, ocasionalmente, ficar um pouco apertadas em botões pequenos.
