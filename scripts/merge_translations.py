#!/usr/bin/env python3
"""
Aplica novas traducoes (geradas a partir de missing_translations.json, veja
find_missing_translations.py) ao catalogo data/base.pt-br.po deste
repositorio, recompila o .lmo usando o po2lmo.py do proprio xmir-patcher e
(opcionalmente) ja envia o resultado para o roteador.

Uso:
    xmir-patcher-main\\python\\python.exe merge_translations.py <novas_traducoes.json> <caminho_do_xmir-patcher> [IP_DO_ROTEADOR]

novas_traducoes.json deve ser um objeto no formato:
    {"texto em chines": "traducao em portugues", ...}

Se IP_DO_ROTEADOR for informado, o script tambem conecta por SSH e envia o
.lmo atualizado direto para /usr/lib/lua/luci/i18n/base.pt-br.lmo (o arquivo
usa HIFEN no nome, mesmo a chave do uci sendo "pt_br" com underscore - sao
duas coisas diferentes, veja o README para a explicacao completa).
"""
import json
import os
import re
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PO_PATH = os.path.join(REPO_DIR, "data", "base.pt-br.po")


def die(msg):
    print("ERRO: " + msg)
    sys.exit(1)


def po_escape(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def main():
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        die("numero de argumentos invalido")

    translations_path = sys.argv[1]
    xmir_dir = os.path.abspath(sys.argv[2])
    router_ip = sys.argv[3] if len(sys.argv) == 4 else None

    if not os.path.isfile(translations_path):
        die(f'arquivo "{translations_path}" nao encontrado')
    with open(translations_path, encoding="utf-8") as f:
        new_translations = json.load(f)

    if not os.path.isfile(PO_PATH):
        die(f'catalogo nao encontrado em "{PO_PATH}"')
    with open(PO_PATH, encoding="utf-8") as f:
        po_content = f.read()

    existing_msgids = set(re.findall(r'^msgid "((?:[^"\\]|\\.)*)"', po_content, re.MULTILINE))

    to_add = [(k, v) for k, v in new_translations.items() if k not in existing_msgids]
    skipped = len(new_translations) - len(to_add)
    print(f"==> {skipped} ja existiam no catalogo (ignoradas)")
    print(f"==> {len(to_add)} novas entradas serao adicionadas")

    if not to_add:
        print("Nada para fazer.")
        return

    block = ["\n# --- Entradas adicionadas via merge_translations.py ---\n"]
    for msgid, msgstr in to_add:
        block.append(f'msgid "{po_escape(msgid)}"\n')
        block.append(f'msgstr "{po_escape(msgstr)}"\n\n')

    new_po_content = po_content.rstrip("\n") + "\n" + "".join(block)
    with open(PO_PATH, "w", encoding="utf-8") as f:
        f.write(new_po_content)
    print(f"==> {PO_PATH} atualizado ({len(new_po_content)} bytes)")

    print("==> Compilando .lmo com o po2lmo.py do xmir-patcher ...")
    sys.path.insert(0, xmir_dir)
    try:
        import po2lmo  # noqa: E402  (vem do xmir-patcher)
    except ImportError:
        die(f'nao consegui importar po2lmo.py de "{xmir_dir}". Confira o caminho.')

    lmo = po2lmo.Lmo(verbose=0)
    lmo.skip_dup = True
    lmo.load_from_text(PO_PATH)
    print(f"    {len(lmo.entries)} entradas compiladas")

    out_lmo = os.path.join(xmir_dir, "data", "base.pt-br.lmo")
    lmo.save_to_bin(out_lmo)
    print(f"==> .lmo gerado em: {out_lmo}")

    if router_ip:
        print(f"==> Enviando para o roteador {router_ip} ...")
        import gateway  # noqa: E402  (vem do xmir-patcher)

        gw = gateway.Gateway(detect_ssh=False)
        gw.ip_addr = router_ip
        gw.detect_ssh(verbose=1, interactive=True)
        gw.upload(out_lmo, "/usr/lib/lua/luci/i18n/base.pt-br.lmo", verbose=1)
        gw.run_cmd("rm -f /tmp/luci-indexcache")
        print("==> Enviado. Reinicie o roteador e teste numa aba anonima do navegador.")
    else:
        print()
        print("Para enviar ao roteador agora, rode de novo informando o IP, ou use")
        print('a opcao "Instalar idiomas" do proprio xmir-patcher (ela recompila e')
        print("envia tudo sozinha a partir do base.pt-br.po atualizado).")


if __name__ == "__main__":
    main()
