#!/usr/bin/env python3
"""
Aplica a traducao Portugues (Brasil) deste repositorio em uma copia local
do projeto xmir-patcher (https://github.com/openwrt-xiaomi/xmir-patcher).

Uso:
    python apply_pt_br_translation.py "C:\\caminho\\para\\xmir-patcher-main"

Ou, usando o Python embarcado que vem dentro do proprio xmir-patcher:
    xmir-patcher-main\\python\\python.exe apply_pt_br_translation.py "C:\\caminho\\para\\xmir-patcher-main"

O que este script faz (tudo reversivel, nada e sobrescrito sem backup):
  1. Copia data/base.pt-br.po deste repositorio para dentro de <xmir-patcher>/data/
  2. Remove data/base.ru.po e data/base.ru.lmo de dentro do xmir-patcher,
     caso existam (retira o Russo da lista de idiomas instalados).
  3. Edita <xmir-patcher>/data/lang_patch.sh para registrar o idioma
     "Portugues (Brasil)" no uci (luci.languages.pt_br) - sem isso o idioma
     nunca aparece no seletor da interface do roteador.
  4. Edita <xmir-patcher>/data/lang_uninstall.sh para de fato limpar essas
     entradas ao desinstalar (o uninstall original do projeto nao faz isso).

Depois de rodar este script, so falta:
  - Rodar run.bat (ou run-br.bat, se usar tambem o menu-pt-wrapper deste
    repositorio) e escolher a opcao "Instalar idiomas".

IMPORTANTE: uma atualizacao de firmware apaga esses arquivos do roteador.
Depois de atualizar o firmware, repita o passo "Instalar idiomas" (nao
precisa rodar este script de novo, a nao ser que voce baixe uma copia nova
do xmir-patcher).
"""
import os
import re
import shutil
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PO_SOURCE = os.path.join(REPO_DIR, "data", "base.pt-br.po")

UCI_LANG_LINE = "uci set luci.languages.pt_br='Portugu\u00eas (Brasil)'\n"

UNINSTALL_CLEANUP_BLOCK = """
# --- Limpeza adicionada pela traducao pt-br (xiaomi-router-traducao-ptbr) ---
# O uninstall original do xmir-patcher nao remove os idiomas registrados no
# uci nem os .lmo extras ja copiados para o diretorio real de i18n - faz
# isso aqui para a desinstalacao funcionar de verdade.
uci delete luci.languages.ru 2>/dev/null
uci delete luci.languages.en 2>/dev/null
uci delete luci.languages.pt_br 2>/dev/null
uci delete luci.languages.pt-br 2>/dev/null
uci commit luci
rm -f /usr/lib/lua/luci/i18n/base.en.lmo
rm -f /usr/lib/lua/luci/i18n/base.ru.lmo
rm -f /usr/lib/lua/luci/i18n/base.pt-br.lmo
rm -f /usr/lib/lua/luci/i18n/base.pt_br.lmo
"""


def die(msg):
    print("ERRO: " + msg)
    sys.exit(1)


def step(msg):
    print("==> " + msg)


def patch_lang_patch_sh(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()

    changed = False

    # remove a linha do russo, se existir (idioma retirado deste pacote)
    new_content = re.sub(r"^uci set luci\.languages\.ru=.*\n", "", content, flags=re.MULTILINE)
    if new_content != content:
        content = new_content
        changed = True
        print("    - linha do idioma Russo removida")

    if "luci.languages.pt_br" not in content and "luci.languages.pt-br" not in content:
        # insere logo depois da linha "uci set luci.languages.en=English"
        marker = "uci set luci.languages.en=English\n"
        if marker in content:
            content = content.replace(marker, marker + UCI_LANG_LINE, 1)
        else:
            # fallback: insere antes do primeiro "uci commit luci"
            content = content.replace("uci commit luci", UCI_LANG_LINE + "uci commit luci", 1)
        changed = True
        print("    - linha do idioma Portugues (Brasil) adicionada")
    elif "luci.languages.pt-br" in content and "luci.languages.pt_br" not in content:
        content = content.replace(
            "uci set luci.languages.pt-br=", "uci set luci.languages.pt_br="
        )
        changed = True
        print("    - chave pt-br corrigida para pt_br (uci nao aceita hifen)")

    if changed:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(content)
    return changed


def patch_lang_uninstall_sh(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()

    if "xiaomi-router-traducao-ptbr" in content:
        return False  # ja aplicado

    content = content.rstrip("\n") + "\n" + UNINSTALL_CLEANUP_BLOCK
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    return True


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        die("informe o caminho da pasta do xmir-patcher (ex: C:\\Users\\voce\\Downloads\\xmir-patcher-main)")

    target = os.path.abspath(sys.argv[1])
    data_dir = os.path.join(target, "data")

    if not os.path.isdir(data_dir):
        die(f'pasta "{data_dir}" nao encontrada. Verifique o caminho do xmir-patcher.')
    if not os.path.isfile(PO_SOURCE):
        die(f'arquivo de traducao nao encontrado em "{PO_SOURCE}". Rode este script de dentro do repositorio.')

    step(f"Aplicando traducao pt-br em: {target}")

    step("Copiando catalogo de traducao (base.pt-br.po)")
    shutil.copy2(PO_SOURCE, os.path.join(data_dir, "base.pt-br.po"))

    step("Removendo arquivos do idioma Russo (se existirem)")
    for fn in ("base.ru.po", "base.ru.lmo"):
        fp = os.path.join(data_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)
            print(f"    - removido: {fn}")

    lang_patch_sh = os.path.join(data_dir, "lang_patch.sh")
    lang_uninstall_sh = os.path.join(data_dir, "lang_uninstall.sh")

    if not os.path.isfile(lang_patch_sh):
        die(f'"{lang_patch_sh}" nao encontrado - esta e mesmo a pasta do xmir-patcher?')
    if not os.path.isfile(lang_uninstall_sh):
        die(f'"{lang_uninstall_sh}" nao encontrado - esta e mesmo a pasta do xmir-patcher?')

    step("Corrigindo data/lang_patch.sh")
    if not patch_lang_patch_sh(lang_patch_sh):
        print("    - nada a fazer (ja estava corrigido)")

    step("Corrigindo data/lang_uninstall.sh")
    if not patch_lang_uninstall_sh(lang_uninstall_sh):
        print("    - nada a fazer (ja estava corrigido)")

    print()
    print("Pronto! Agora rode run.bat (ou run-br.bat deste repositorio) dentro de")
    print(f'  "{target}"')
    print('e escolha a opcao "Instalar idiomas".')
    print()
    print("Lembrete: uma atualizacao de firmware apaga isso do roteador -")
    print('depois de atualizar, basta rodar "Instalar idiomas" de novo (nao')
    print("precisa rodar este script outra vez, a menos que baixe um xmir-patcher novo).")


if __name__ == "__main__":
    main()
