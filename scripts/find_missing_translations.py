#!/usr/bin/env python3
"""
Ferramenta para quem quiser CONTRIBUIR com mais traducoes neste repositorio.

O que ela faz:
  1. Conecta no roteador via SSH (usando o gateway.py do proprio xmir-patcher)
  2. Baixa todos os templates .htm/.html usados pela interface web
     (/usr/lib/lua/luci/view/web/...)
  3. Encontra todas as chamadas de traducao "<%:TEXTO%>" que contem
     caracteres chineses
  4. Compara com o catalogo atual (data/base.pt-br.po) deste repositorio
  5. Salva em missing_translations.json a lista do que AINDA NAO esta
     traduzido

O que ela NAO faz:
  - Nao traduz nada sozinha. A traducao de cada string precisa ser feita
    por uma pessoa ou por uma IA (ex: peca para o ChatGPT/Claude traduzir
    o conteudo de missing_translations.json para portugues do Brasil,
    mantendo qualquer coisa entre chaves como {$nome} exatamente igual).

Depois de ter as traducoes (um dicionario texto_chines -> texto_portugues),
use merge_translations.py para incorporar ao catalogo e gerar o .lmo final.

Uso:
    xmir-patcher-main\\python\\python.exe find_missing_translations.py <IP_DO_ROTEADOR> <caminho_do_xmir-patcher>

Exemplo:
    xmir-patcher-main\\python\\python.exe find_missing_translations.py 192.168.4.3 C:\\Users\\voce\\Downloads\\xmir-patcher-main
"""
import glob
import json
import os
import re
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PO_PATH = os.path.join(REPO_DIR, "data", "base.pt-br.po")

TRANSLATE_RE = re.compile(r"<%:(.*?)%>", re.DOTALL)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def die(msg):
    print("ERRO: " + msg)
    sys.exit(1)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        die("uso: find_missing_translations.py <IP_DO_ROTEADOR> <pasta_do_xmir-patcher>")

    router_ip = sys.argv[1]
    xmir_dir = os.path.abspath(sys.argv[2])

    sys.path.insert(0, xmir_dir)
    try:
        import gateway  # noqa: E402  (vem do xmir-patcher)
    except ImportError:
        die(f'nao consegui importar gateway.py de "{xmir_dir}". Confira o caminho.')

    print(f"==> Conectando em {router_ip} ...")
    gw = gateway.Gateway(detect_ssh=False)
    gw.ip_addr = router_ip
    gw.detect_ssh(verbose=1, interactive=True)

    print("==> Listando templates da interface web (.htm/.html) ...")
    listing = gw.run_cmd(
        "find /usr/lib/lua/luci/view/web -type f \\( -iname '*.htm' -o -iname '*.html' \\) 2>/dev/null"
    )
    files = [line.strip() for line in listing.splitlines() if line.strip()]
    print(f"    {len(files)} arquivos encontrados")

    tmp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_router_templates_tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    print("==> Baixando arquivos (isso pode levar um minuto) ...")
    local_paths = []
    for i, remote in enumerate(files):
        local = os.path.join(tmp_dir, remote.replace("/", "_"))
        try:
            gw.download(remote, local, verbose=0)
            local_paths.append(local)
        except Exception as exc:
            print(f"    aviso: falha ao baixar {remote}: {exc}")
        if (i + 1) % 20 == 0:
            print(f"    {i + 1}/{len(files)} baixados")

    print("==> Extraindo strings com texto em chines ...")
    found = {}
    for local in local_paths:
        try:
            with open(local, encoding="utf-8", errors="replace") as f:
                content = f.read()
        except OSError:
            continue
        for match in TRANSLATE_RE.findall(content):
            if CJK_RE.search(match):
                found.setdefault(match, []).append(os.path.basename(local))

    print(f"    {len(found)} strings unicas com texto em chines")

    if not os.path.isfile(PO_PATH):
        die(f'catalogo nao encontrado em "{PO_PATH}"')
    with open(PO_PATH, encoding="utf-8") as f:
        po_content = f.read()
    existing_msgids = set(re.findall(r'^msgid "((?:[^"\\]|\\.)*)"', po_content, re.MULTILINE))

    missing = {k: v for k, v in found.items() if k not in existing_msgids}
    print(f"    {len(found) - len(missing)} ja estao traduzidas")
    print(f"    {len(missing)} ainda PRECISAM de traducao")

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "missing_translations.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(sorted(missing.keys(), key=len), f, ensure_ascii=False, indent=1)

    print()
    print(f"Lista salva em: {out_path}")
    print("Peca para uma IA (ou traduza manualmente) gerar um dicionario")
    print('{"texto chines": "traducao em portugues", ...} a partir dessa lista,')
    print("e depois use merge_translations.py para aplicar ao catalogo.")


if __name__ == "__main__":
    main()
