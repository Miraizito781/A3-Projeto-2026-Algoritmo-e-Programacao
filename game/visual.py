# O que desenha: janela, letras, caixas, menus, imagens e sons. A tela do jogo tem 240x135 pixels
# e é ampliada sempre em número inteiro, para o pixel não deformar.
import os
import sys
import json

import pygame

LARGURA, ALTURA = 240, 135
PRETO = (24, 24, 40)
BRANCO = (248, 248, 240)
CINZA = (150, 156, 176)
VERMELHO = (224, 56, 56)
AMARELO = (248, 208, 64)
VERDE = (64, 168, 72)
AZUL = (56, 104, 216)
guardadas = {}
som_ligado = {"ligado": False, "mudo": False, "musica": None}
# Volume de 0 a 1. Os arquivos já foram equilibrados (músicas em -23 LUFS), então aqui é só o ajuste fino.
VOLUME_MUSICA = 0.6
VOLUME_EFEITOS = 0.6


### - Essa função acha a pasta assets, também dentro do .exe (PyInstaller usa sys._MEIPASS).
def caminho(*partes):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "assets", *partes)


def imagem(nome):
    if nome not in guardadas:
        guardadas[nome] = pygame.image.load(caminho(*nome.split("/"))).convert_alpha()
    return guardadas[nome]


### - Nome do rival vira nome de arquivo: "Capitão do time rival" -> "capitao_do_time_rival".
def nome_de_arquivo(nome):
    trocas = {"á": "a", "ã": "a", "â": "a", "é": "e", "ê": "e", "í": "i", "ó": "o", "õ": "o", "ç": "c", " ": "_"}
    return "".join(trocas.get(letra, letra) for letra in nome.lower())


### - Essa função devolve um quadro de uma folha de sprites (os quadros ficam lado a lado).
def quadro(nome, numero, largura):
    folha = imagem(nome)
    total = folha.get_width() // largura
    return folha.subsurface(((numero % total) * largura, 0, largura, folha.get_height()))


# ------------------------------------------------------------------ letras

def letras():
    if "fonte" not in guardadas:
        with open(caminho("fonte", "fonte.json"), encoding="utf-8") as arquivo:
            guardadas["fonte"] = json.load(arquivo)
    return guardadas["fonte"]


def letra(caractere, cor):
    chave = ("letra", caractere, cor)
    if chave not in guardadas:
        info = letras()
        x, largura = info["letras"].get(caractere, info["letras"]["?"])
        parte = imagem("fonte/fonte.png").subsurface((x, 0, largura, info["altura"]))
        guardadas[chave] = pygame.mask.from_surface(parte).to_surface(setcolor=cor + (255,), unsetcolor=(0, 0, 0, 0))
    return guardadas[chave]


def largura(texto):
    info = letras()["letras"]
    return max(0, sum(info.get(c, info["?"])[1] + 1 for c in texto) - 1)


### - Essa função escreve um texto (y é o topo da linha; a fonte tem espaço para acento em cima).
def escrever(tela, texto, x, y, cor=PRETO):
    for caractere in texto:
        if caractere != " ":
            tela.blit(letra(caractere, cor), (x, y - 3))
        x = x + letras()["letras"].get(caractere, letras()["letras"]["?"])[1] + 1


def centralizar(tela, texto, x, y, cor=PRETO):
    escrever(tela, texto, x - largura(texto) // 2, y, cor)


### - Essa função quebra o texto em linhas que cabem na largura.
def quebrar(texto, limite):
    linhas, atual = [], ""
    for palavra in texto.split(" "):
        teste = palavra if atual == "" else atual + " " + palavra
        if largura(teste) <= limite or atual == "":
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    return linhas


# ------------------------------------------------------------------ caixas e menus

### - Essa função desenha uma caixa de texto com borda dupla, do jeito dos RPGs antigos.
def caixa(tela, x, y, l, a, fundo=BRANCO):
    pygame.draw.rect(tela, PRETO, (x, y, l, a))
    pygame.draw.rect(tela, fundo, (x + 1, y + 1, l - 2, a - 2))
    pygame.draw.rect(tela, AZUL, (x + 2, y + 2, l - 4, a - 4), 1)


### - Essa função desenha a barra de energia: verde, amarela ou vermelha conforme o que sobrou.
def barra(tela, x, y, l, valor, maximo):
    parte = max(0.0, min(1.0, valor / maximo))
    cor = VERDE if parte > 0.5 else (AMARELO if parte > 0.2 else VERMELHO)
    pygame.draw.rect(tela, PRETO, (x, y, l, 5))
    pygame.draw.rect(tela, CINZA, (x + 1, y + 1, l - 2, 3))
    if valor > 0:
        pygame.draw.rect(tela, cor, (x + 1, y + 1, max(1, int((l - 2) * parte)), 3))


### - Menu simples: lista de textos e a posição da seta.
def criar_menu(opcoes, colunas=1):
    return {"opcoes": opcoes, "indice": 0, "colunas": colunas}


### - Essa função mexe a seta ou escolhe. Devolve o texto escolhido ou None.
def comando_menu(menu, tipo):
    total, colunas, antes = len(menu["opcoes"]), menu["colunas"], menu["indice"]
    if tipo == "cima":
        menu["indice"] = (menu["indice"] - colunas) % total
    elif tipo == "baixo":
        menu["indice"] = (menu["indice"] + colunas) % total
    elif tipo == "esquerda" and colunas > 1:
        menu["indice"] = (menu["indice"] - 1) % total
    elif tipo == "direita" and colunas > 1:
        menu["indice"] = (menu["indice"] + 1) % total
    elif tipo == "confirmar":
        tocar("confirmar")
        return menu["opcoes"][menu["indice"]]
    if menu["indice"] != antes:
        tocar("mover")
    return None


### - Essa função desenha as opções com a seta piscando na escolhida.
def desenhar_menu(tela, menu, x, y, largura_da_coluna, altura_da_linha, tempo):
    for i, texto in enumerate(menu["opcoes"]):
        cx = x + (i % menu["colunas"]) * largura_da_coluna
        cy = y + (i // menu["colunas"]) * altura_da_linha
        escrever(tela, texto, cx + 8, cy)
        if i == menu["indice"] and int(tempo * 2.5) % 2 == 0:
            pygame.draw.polygon(tela, PRETO, [(cx + 1, cy + 1), (cx + 5, cy + 4), (cx + 1, cy + 7)])


### - Fala da caixa de baixo. Cada texto é quebrado em linhas e cada página mostra 2 linhas,
### - com as letras aparecendo aos poucos, como nos RPGs antigos.
def criar_fala(textos):
    linhas = []
    for texto in textos:
        linhas = linhas + quebrar(texto, LARGURA - 20)
    paginas = []
    for i in range(0, len(linhas), 2):
        paginas.append(linhas[i:i + 2])
    return {"paginas": paginas, "pagina": 0, "letras": 0}


def letras_da_pagina(fala):
    return len(" ".join(fala["paginas"][fala["pagina"]]))


def atualizar_fala(fala, dt):
    fala["letras"] = min(letras_da_pagina(fala), fala["letras"] + dt * 50)


### - Enter mostra o resto do texto ou passa a página. Devolve True quando a fala acabou.
def comando_fala(fala, tipo):
    if tipo != "confirmar":
        return False
    if fala["letras"] < letras_da_pagina(fala):
        fala["letras"] = letras_da_pagina(fala)
        return False
    if fala["pagina"] + 1 < len(fala["paginas"]):
        fala["pagina"] = fala["pagina"] + 1
        fala["letras"] = 0
        tocar("mover")
        return False
    return True


### - Essa função desenha a caixa de baixo com a fala e a setinha de "continua".
def desenhar_fala(tela, fala, tempo):
    caixa(tela, 0, 95, LARGURA, 40)
    sobrando = int(fala["letras"])
    y = 104
    for linha in fala["paginas"][fala["pagina"]]:
        escrever(tela, linha[:max(0, sobrando)], 9, y)
        sobrando = sobrando - len(linha) - 1
        y = y + 13
    if fala["letras"] >= letras_da_pagina(fala) and int(tempo * 2.5) % 2 == 0:
        pygame.draw.polygon(tela, VERMELHO, [(LARGURA - 14, 125), (LARGURA - 8, 125), (LARGURA - 11, 128)])


# ------------------------------------------------------------------ som

def iniciar_som():
    try:
        pygame.mixer.init(44100, -16, 2, 512)
        for arquivo in os.listdir(caminho("sons")):
            if arquivo.endswith(".wav"):
                guardadas["som_" + arquivo[:-4]] = pygame.mixer.Sound(caminho("sons", arquivo))
                guardadas["som_" + arquivo[:-4]].set_volume(VOLUME_EFEITOS)
        som_ligado["ligado"] = True
    except (pygame.error, OSError):
        som_ligado["ligado"] = False


def tocar(nome):
    if som_ligado["ligado"] and not som_ligado["mudo"] and "som_" + nome in guardadas:
        guardadas["som_" + nome].play()


### - Essa função troca a música. A mesma música não recomeça.
def musica(nome, repetir=True):
    if som_ligado["musica"] == nome or not som_ligado["ligado"]:
        return
    som_ligado["musica"] = nome
    pygame.mixer.music.load(caminho("sons", nome + ".ogg"))
    pygame.mixer.music.set_volume(0 if som_ligado["mudo"] else VOLUME_MUSICA)
    pygame.mixer.music.play(-1 if repetir else 0)


### - Tecla M: liga e desliga todo o som.
def alternar_mudo():
    som_ligado["mudo"] = not som_ligado["mudo"]
    if som_ligado["ligado"]:
        pygame.mixer.music.set_volume(0 if som_ligado["mudo"] else VOLUME_MUSICA)
