#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# menu_pt.py — menu em portugues do Brasil para o xmir-patcher
# (https://github.com/openwrt-xiaomi/xmir-patcher)
#
# Este arquivo e original (escrito do zero para o pacote de traducao
# https://github.com/kadulessa/xiaomi-router-traducao-ptbr) e NAO contem
# codigo copiado do xmir-patcher. Ele so chama, via subprocess, os scripts
# .py originais e sem modificacao do xmir-patcher (connect.py, gateway.py,
# install_lang.py etc.) do mesmo jeito que o menu.py original faz - e por
# isso precisa ser colocado DENTRO de uma copia do xmir-patcher que voce
# baixou separadamente (nao incluimos nem redistribuimos esses arquivos).
#
# Uso: copie este arquivo e o run-br.bat para a pasta raiz do xmir-patcher
# (onde ja estao menu.py, connect.py, gateway.py, etc.) e rode run-br.bat.

import sys
import os
import json
import subprocess


def get_ip_addr():
    try:
        with open("config.txt", "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("device_ip_addr", "192.168.31.1")
    except Exception:
        return "192.168.31.1"


def cabecalho(delim, sufixo=""):
    linha = delim * 58 + "\n\n"
    linha += "Xiaomi MiR Patcher {} (menu em portugues, nao oficial)\n\n".format(sufixo)
    return linha


def menu1_mostrar():
    print(cabecalho("="))
    print(" 1 - Definir endereco IP (valor atual: {})".format(get_ip_addr()))
    print(" 2 - Conectar ao dispositivo (instalar exploit)")
    print(" 3 - Ler informacoes completas do dispositivo")
    print(" 4 - Criar backup completo")
    print(" 5 - Instalar idiomas (EN/RU/PT-BR etc., conforme pasta data/)")
    print(" 6 - Instalar SSH permanente")
    print(" 7 - Instalar firmware (da pasta \"firmware\")")
    print(" 8 - {{{ Outras funcoes }}}")
    print(" 9 - [[ Reiniciar dispositivo ]]")
    print(" 0 - Sair")


def menu1_processar(id_):
    if id_ == 1:
        ip = input("Digite o endereco IP do dispositivo: ")
        return ["gateway.py", ip]
    if id_ == 2:
        return "connect.py"
    if id_ == 3:
        return "read_info.py"
    if id_ == 4:
        return "create_backup.py"
    if id_ == 5:
        return "install_lang.py"
    if id_ == 6:
        return "install_ssh.py"
    if id_ == 7:
        return "install_fw.py"
    if id_ == 8:
        return "__menu2"
    if id_ == 9:
        return "reboot.py"
    if id_ == 0:
        sys.exit(0)
    return None


def menu2_mostrar():
    print(cabecalho("-", "(funcoes avancadas)"))
    print(" 1 - Definir endereco IP (valor atual: {})".format(get_ip_addr()))
    print(" 2 - Trocar senha de root")
    print(" 3 - Ler dmesg e syslog")
    print(" 4 - Criar backup de uma particao especifica")
    print(" 5 - Desinstalar idiomas (EN/RU/PT-BR etc.)")
    print(" 6 - Definir endereco de boot do kernel")
    print(" 7 - Instalar bootloader Breed")
    print(" 8 - __test__")
    print(" 9 - [[ Reiniciar dispositivo ]]")
    print(" 0 - Voltar ao menu principal")


def menu2_processar(id_):
    if id_ == 1:
        ip = input("Digite o endereco IP do dispositivo: ")
        return ["gateway.py", ip]
    if id_ == 2:
        return "passw.py"
    if id_ == 3:
        return "read_dmesg.py"
    if id_ == 4:
        return ["create_backup.py", "part"]
    if id_ == 5:
        return ["install_lang.py", "uninstall"]
    if id_ == 6:
        return "activate_boot.py"
    if id_ == 7:
        return ["install_bl.py", "breed"]
    if id_ == 8:
        return "test.py"
    if id_ == 9:
        return "reboot.py"
    if id_ == 0:
        return "__menu1"
    return None


def menu_mostrar(nivel):
    if nivel == 1:
        menu1_mostrar()
        return "Escolha: "
    menu2_mostrar()
    return "Opcao: "


def menu_processar(nivel, id_):
    if nivel == 1:
        return menu1_processar(id_)
    return menu2_processar(id_)


def menu():
    nivel = 1
    while True:
        print("")
        prompt = menu_mostrar(nivel)
        print("")
        escolha = input(prompt)
        print("")
        if not escolha:
            continue
        try:
            id_ = int(escolha)
        except Exception:
            id_ = -1
        if id_ < 0:
            continue
        cmd = menu_processar(nivel, id_)
        if not cmd:
            continue
        if cmd == "__menu1":
            nivel = 1
            continue
        if cmd == "__menu2":
            nivel = 2
            continue
        if isinstance(cmd, str):
            subprocess.run([sys.executable, cmd])
        else:
            subprocess.run([sys.executable] + cmd)


if __name__ == "__main__":
    if not os.path.exists("menu.py"):
        print("Aviso: menu.py (do xmir-patcher) nao foi encontrado nesta pasta.")
        print("Copie menu_pt.py e run-br.bat para dentro da pasta do xmir-patcher")
        print("que voce baixou (onde ja estao connect.py, gateway.py etc.) e rode de la.")
        sys.exit(1)
    menu()
