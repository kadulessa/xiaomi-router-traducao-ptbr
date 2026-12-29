# Menu em português (wrapper) para o xmir-patcher

O [xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher) não
declara uma licença, o que **não** quer dizer que seu código possa ser
copiado e republicado livremente (o padrão legal sem licença é "todos os
direitos reservados"). Por isso, em vez de traduzir e redistribuir os
arquivos deles, esta pasta contém só **dois arquivos nossos, originais**:

- `menu_pt.py` — um menu interativo em português, escrito do zero.
- `run-br.bat` — atalho que roda esse menu.

Nenhum dos dois contém código copiado do xmir-patcher. O que eles fazem é
chamar, via `subprocess` (a mesma técnica que o `menu.py` original do
xmir-patcher usa), os scripts **originais e sem nenhuma modificação** do
projeto (`connect.py`, `gateway.py`, `install_lang.py` etc.) pelo nome do
arquivo — o equivalente a um atalho/alias chamando um programa externo,
não uma cópia dele.

## Como usar

1. Baixe o [xmir-patcher](https://github.com/openwrt-xiaomi/xmir-patcher)
   normalmente (não incluímos nem redistribuímos os arquivos dele aqui).
2. Copie `menu_pt.py` e `run-br.bat` deste pacote para dentro da pasta
   raiz do xmir-patcher que você baixou (a mesma pasta onde já estão
   `menu.py`, `connect.py`, `gateway.py` etc.).
3. Rode `run-br.bat` em vez de `run.bat`. O menu aparece em português; as
   mensagens de dentro de cada script chamado (`connect.py` etc.) continuam
   em inglês, porque esses arquivos são do projeto original e não foram
   tocados.

Para voltar ao menu em inglês, use o `run.bat` original de sempre — os
dois convivem na mesma pasta sem conflito.

## Status

Testado apenas com `python -m py_compile` (sintaxe válida) e revisão
manual da lógica de despacho (mesmo mapeamento de opções do `menu.py`
original, traduzido). Ainda não testado de ponta a ponta contra um
roteador real — se usar, conte como foi.
