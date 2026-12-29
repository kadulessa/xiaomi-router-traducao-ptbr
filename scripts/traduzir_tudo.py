# -*- coding: utf-8 -*-
"""
Script "tudo em um": aplica a traducao completa para Portugues (Brasil) em
um ou mais roteadores Xiaomi/Redmi de uma vez so, direto por SSH, sem
precisar passar pelo menu interativo do xmir-patcher (run.bat) depois do
primeiro passo.

Faz, em sequencia, para cada IP informado:
  1. Prepara o catalogo de traducao (chama scripts/apply_pt_br_translation.py
     por baixo dos panos: copia data/base.pt-br.po para dentro do
     xmir-patcher e corrige data/lang_patch.sh e data/lang_uninstall.sh).
     Esse passo e local, nao toca no roteador, e so precisa rodar uma vez
     por pasta do xmir-patcher (rodar de novo nao tem problema).
  2. Compila o(s) catalogo(s) .po para .lmo, envia para o roteador junto
     com lang_patch.sh/lang_install.sh/lang_uninstall.sh (ja corrigidos no
     passo 1) e executa lang_install.sh no roteador - e exatamente o que a
     opcao "Instalar idiomas" do run.bat faz, so que direto via SSH, sem
     menu. Depois troca o idioma padrao da interface para pt-BR
     automaticamente (uci set luci.main.lang=pt_br).
  3. Corrige as strings que estao escritas direto no HTML/JS dos templates,
     fora do catalogo (chama scripts/patch_hardcoded_strings.py).

PRE-REQUISITO: o SSH do roteador precisa ja estar habilitado. Se ainda nao
estiver, rode o xmir-patcher normalmente uma vez (run.bat -> opcao
"Conectar") para habilitar o SSH - isso so precisa ser feito uma vez por
roteador, e envolve um exploit especifico de cada modelo/firmware que so
funciona de forma interativa.

Uso:
    C:\\xmir-patcher-main\\python\\python.exe scripts\\traduzir_tudo.py C:\\xmir-patcher-main 192.168.1.1 [192.168.1.2 ...]

(troque o caminho e os IPs pelos seus; pode informar varios roteadores de
uma vez, cada um recebe a traducao completa).

Tudo que este script faz no roteador e reversivel:
  - A instalacao do idioma pode ser desfeita normalmente pelo run.bat
    (opcao "Desinstalar idiomas") ou rodando lang_uninstall.sh.
  - As correcoes de HTML/JS fazem backup automatico de cada arquivo tocado
    como <arquivo>.orig-ptbr no proprio roteador antes de qualquer
    alteracao (ver scripts/patch_hardcoded_strings.py).
  - Uma atualizacao de firmware apaga tudo isso (o roteador volta ao
    chines original); depois de atualizar, basta rodar este script de novo.
"""
import os
import sys
import importlib.util


def step(msg):
    print(f"\n==> {msg}")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def install_language(gateway_mod, po2lmo_mod, ip, data_dir):
    gw = gateway_mod.Gateway(detect_device=False, detect_ssh=False)
    gw.ip_addr = ip
    gw.detect_ssh(verbose=1, interactive=False)

    for name in ("lang_patch.sh", "lang_install.sh", "lang_uninstall.sh"):
        local = os.path.join(data_dir, name)
        if not os.path.isfile(local):
            print(f"  AVISO: '{local}' nao encontrado, pulando")
            continue
        gw.upload(local, f"/tmp/{name}", verbose=0)

    for fn in sorted(os.listdir(data_dir)):
        if not fn.endswith(".po"):
            continue
        lmo = po2lmo_mod.Lmo()
        lmo.skip_dup = True
        lmo.load_from_text(os.path.join(data_dir, fn))
        lmo_name = os.path.splitext(fn)[0] + ".lmo"
        local_lmo = os.path.join(data_dir, lmo_name)
        lmo.save_to_bin(local_lmo)
        gw.upload(local_lmo, f"/tmp/{lmo_name}", verbose=0)
        print(f"  catalogo '{fn}' compilado e enviado")

    gw.run_cmd("chmod +x /tmp/lang_install.sh; /tmp/lang_install.sh", timeout=20)
    gw.run_cmd("rm -f /tmp/lang_patch.sh /tmp/lang_install.sh /tmp/lang_uninstall.sh")

    # troca o idioma padrao direto para pt-BR; sem isso o painel abre em
    # ingles e e preciso trocar manualmente em Configuracoes -> Idioma.
    gw.run_cmd("uci set luci.main.lang=pt_br; uci commit luci")
    gw.run_cmd("rm -f /tmp/luci-indexcache")
    print(f"  idioma instalado e definido como padrao em {ip}")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    xmir_dir = os.path.abspath(sys.argv[1])
    ips = sys.argv[2:]
    data_dir = os.path.join(xmir_dir, "data")
    scripts_dir = os.path.dirname(os.path.abspath(__file__))

    if not os.path.isdir(data_dir):
        print(f'ERRO: pasta "{data_dir}" nao encontrada. Verifique o caminho do xmir-patcher.')
        sys.exit(1)

    step("Passo 1/3: preparando o catalogo de traducao (local, nao toca no roteador)")
    apply_mod = load_module(os.path.join(scripts_dir, "apply_pt_br_translation.py"), "apply_pt_br_translation")
    old_argv = sys.argv
    sys.argv = ["apply_pt_br_translation.py", xmir_dir]
    try:
        apply_mod.main()
    finally:
        sys.argv = old_argv

    sys.path.insert(0, xmir_dir)
    gateway_mod = load_module(os.path.join(xmir_dir, "gateway.py"), "gateway")
    po2lmo_mod = load_module(os.path.join(xmir_dir, "po2lmo.py"), "po2lmo")
    patch_mod = load_module(os.path.join(scripts_dir, "patch_hardcoded_strings.py"), "patch_hardcoded_strings")
    # o patch_hardcoded_strings importa "from gateway import Gateway" no
    # topo do arquivo; garantimos que o modulo certo (o do xmir-patcher do
    # usuario) esteja registrado em sys.modules antes dele ser carregado.
    sys.modules["gateway"] = gateway_mod

    for ip in ips:
        step(f"Passo 2/3: instalando catalogo e idioma pt-BR em {ip}")
        install_language(gateway_mod, po2lmo_mod, ip, data_dir)

        step(f"Passo 3/3: corrigindo textos fixos no HTML/JS em {ip}")
        patch_mod.patch_router(ip)

    print("\nPronto! A interface dos roteadores informados ja deve abrir")
    print('direto em Portugues (Brasil). Se nao abrir, troque manualmente em')
    print('"Configuracoes do sistema -> Idioma".')


if __name__ == "__main__":
    main()
