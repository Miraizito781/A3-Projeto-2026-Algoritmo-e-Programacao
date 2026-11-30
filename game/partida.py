# Tela da batalha no estilo dos RPGs antigos: o rival de frente em cima e o nosso atleta de costas embaixo.
# A animação é uma lista de "passos". Cada passo troca alguma coisa da cena (um quadro, a bola, a barra)
# e espera um pouquinho, ou mostra um texto e espera o Enter. Não tem movimento suave: só troca de imagem.
import pygame

import FFI
from game import regras
from game import telas
from game import visual as v

JOGADAS = ["CHUTAR", "DRIBLAR", "DEFENDER", "FUGIR"]
SOM_DA_JOGADA = {1: "chute", 2: "drible", 3: "defesa"}
ICONE_DA_JOGADA = {"CHUTAR": "chutar", "DRIBLAR": "driblar", "DEFENDER": "defesa", "FUGIR": "fugir"}

# lugares da bola (x, y) no caminho entre os dois
PERTO_DO_JOGADOR = [(70, 72), (90, 62)]
MEIO = (110, 52)
PERTO_DO_RIVAL = [(140, 42), (166, 36)]
LUGAR_DO_RIVAL = (178, 33)
LUGAR_DO_JOGADOR = (60, 66)


def arquivo_do_rival(rival):
    return "sprites/rivais/" + v.nome_de_arquivo(rival["nome"]) + ".png"


def arquivo_do_jogador(estado):
    return "sprites/atletas/" + telas.POSICOES[estado["personagem"]["escolha"]] + "_costas.png"


### - Texto do mostrar_rival() e a regra do mostrar_jogadas(), os dois do FFI.py.
def apresentar_rival(rival):
    return regras.texto_de(FFI.mostrar_rival, rival) + regras.texto_de(FFI.mostrar_jogadas)[-1:]


def tela_partida(estado):
    v.musica("musica_partida")
    rival = estado["rivais"][estado["indice_rival"]]
    cena = {
        "rival": estado["indice_rival"], "quadro_rival": 0, "quadro_jogador": 0,
        "mostra_rival": True, "mostra_jogador": True, "desce_rival": 0, "desce_jogador": 0,
        "bola": None, "estrela": None, "taca": False, "conquista": None, "conquista_y": -30, "brilho": False,
        "vida_rival": rival["resistencia"], "energia": estado["jogador"]["energia"], "nivel": estado["jogador"]["nivel"],
    }
    return {"nome": "partida", "cena": cena, "passos": [{"fala": apresentar_rival(rival)}],
            "espera": 0, "fala": None, "menu": v.criar_menu(JOGADAS, 2), "fim": False}


# ------------------------------------------------------------------ passos da animação

### - Começa um passo: troca o que ele manda na cena, toca o som e marca quanto tempo esperar.
def comecar_passo(tela, passo):
    for chave in passo:
        if chave in tela["cena"]:
            tela["cena"][chave] = passo[chave]
    if "som" in passo:
        v.tocar(passo["som"])
    if "musica" in passo:
        v.musica(passo["musica"], False)
    if "fala" in passo:
        tela["fala"] = v.criar_fala(passo["fala"])
    tela["espera"] = passo.get("espera", 0)


### - Chamada a cada quadro do jogo. Quando os passos acabam e a partida terminou, volta pro menu.
def atualizar_partida(jogo, tela, dt):
    if tela["fala"] is not None:
        return None
    if tela["espera"] > 0:
        tela["espera"] = tela["espera"] - dt
        return None
    if len(tela["passos"]) > 0:
        comecar_passo(tela, tela["passos"].pop(0))
    elif tela["fim"]:
        return telas.tela_menu()
    return None


### - A bola vai até quem perdeu a disputa, ele pisca 3 vezes e a barra desce em 3 degraus.
def acertar(quem, caminho, lugar, som, barra, antes, depois):
    passos = [{"bola": caminho[0], "espera": 0.12},
              {"bola": caminho[1], "espera": 0.12},
              {"bola": None, "estrela": lugar, "som": som, "espera": 0.2}]
    for vez in range(3):
        passos.append({"mostra_" + quem: False, "estrela": None, "espera": 0.08})
        passos.append({"mostra_" + quem: True, "espera": 0.08})
    for degrau in [1, 2, 3]:
        passos.append({barra: antes - (antes - depois) * degrau // 3, "espera": 0.1})
    return passos


### - Animação de conquista: a faixa desce do topo em 3 passos, a medalha brilha 2 vezes
### - e depois a caixa de diálogo mostra o aviso do FFI.py ("CONQUISTA DESBLOQUEADA: ...").
def animar_conquistas(avisos):
    passos = []
    for aviso in avisos:
        nome = aviso.split(": ", 1)[1].split(" - ")[0]
        passos.append({"conquista": nome, "conquista_y": -18, "som": "conquista", "espera": 0.07})
        passos.append({"conquista_y": -8, "espera": 0.07})
        passos.append({"conquista_y": 4, "espera": 0.1})
        for vez in range(2):
            passos.append({"brilho": True, "espera": 0.15})
            passos.append({"brilho": False, "espera": 0.15})
        passos.append({"fala": [aviso]})
        passos.append({"conquista_y": -8, "espera": 0.07})
        passos.append({"conquista": None, "conquista_y": -30})
    return passos


### - Monta a animação de um turno a partir do que o regras.jogar_turno() devolveu.
def montar_passos(estado, tela, resultado):
    jogador = estado["jogador"]
    rival = resultado["rival"]
    cena = tela["cena"]
    passos = []

    # 1. o nosso atleta faz a jogada e a bola vai até o meio
    passos.append({"quadro_jogador": 2, "bola": PERTO_DO_JOGADOR[0], "som": SOM_DA_JOGADA[resultado["jogada"]], "espera": 0.15})
    passos.append({"bola": PERTO_DO_JOGADOR[1], "espera": 0.15})
    passos.append({"bola": MEIO, "quadro_jogador": 0, "espera": 0.2})

    # 2. o rival responde ("Você jogou: ... | O rival jogou: ...")
    passos.append({"quadro_rival": 2, "som": SOM_DA_JOGADA[resultado["jogada_rival"]], "espera": 0.35})
    passos.append({"quadro_rival": 0, "fala": resultado["textos"][:1]})

    # 3. quem venceu a disputa manda a bola em quem perdeu
    if resultado["vencedor"] == "jogador":
        passos += acertar("rival", PERTO_DO_RIVAL, LUGAR_DO_RIVAL, "impacto", "vida_rival", cena["vida_rival"], rival["resistencia"])
    elif resultado["vencedor"] == "rival":
        caminho = [PERTO_DO_JOGADOR[1], PERTO_DO_JOGADOR[0]]
        passos += acertar("jogador", caminho, LUGAR_DO_JOGADOR, "dano", "energia", cena["energia"], jogador["energia"])
    else:
        passos.append({"bola": None, "som": "defesa", "espera": 0.3})
    passos.append({"fala": resultado["textos"][1:]})

    # 4. gol: o rival desce e some, como nos jogos antigos
    if resultado["gol"]:
        passos.append({"som": "gol", "espera": 0.2})
        for desce in [8, 16, 24, 32, 40, 48]:
            passos.append({"desce_rival": desce, "espera": 0.06})
        if resultado["copa"]:
            passos.append({"mostra_rival": False, "taca": True, "energia": jogador["energia"], "nivel": jogador["nivel"],
                           "musica": "musica_copa", "fala": resultado["textos_gol"]})
        else:
            passos.append({"mostra_rival": False, "energia": jogador["energia"], "nivel": jogador["nivel"],
                           "fala": resultado["textos_gol"]})
            passos += animar_conquistas(resultado["avisos"])
            resultado["avisos"] = []
            proximo = estado["rivais"][estado["indice_rival"]]
            passos.append({"rival": estado["indice_rival"], "desce_rival": 0, "mostra_rival": True,
                           "vida_rival": proximo["resistencia"], "som": "confirmar", "fala": apresentar_rival(proximo)})

    # 5. derrota: o nosso atleta desce e some
    if resultado["derrota"]:
        for desce in [8, 16, 24, 32, 40, 48]:
            passos.append({"desce_jogador": desce, "espera": 0.06})
        passos.append({"mostra_jogador": False, "musica": "musica_derrota", "fala": resultado["textos_gol"]})

    # 6. conquistas liberadas no turno (se ainda não foram mostradas)
    passos += animar_conquistas(resultado["avisos"])

    tela["fim"] = resultado["copa"] or resultado["derrota"]
    return passos


# ------------------------------------------------------------------ teclas

def tecla_partida(jogo, tela, tecla):
    if tela["fala"] is not None:
        if v.comando_fala(tela["fala"], tecla):
            tela["fala"] = None
        return None
    if len(tela["passos"]) > 0 or tela["espera"] > 0 or tela["fim"]:
        return None  # a animação ainda está rodando

    escolha = v.comando_menu(tela["menu"], tecla)
    if escolha == "FUGIR":
        regras.fugir(jogo["estado"])
        tela["fim"] = True
        # mesma mensagem do jogar_desafio() do FFI.py
        tela["passos"] = [{"fala": ["Você abandonou a partida e voltou ao menu principal."]}]
    elif escolha is not None:
        jogada = JOGADAS.index(escolha) + 1  # CHUTAR = 1, DRIBLAR = 2, DEFENDER = 3, igual ao FFI.py
        resultado = regras.jogar_turno(jogo["estado"], jogada)
        tela["passos"] = montar_passos(jogo["estado"], tela, resultado)
    return None


# ------------------------------------------------------------------ desenho

### - Menu de jogadas 2x2, cada uma com o seu ícone do lado (seta, ícone e nome).
def desenhar_jogadas(tela_jogo, menu, tempo):
    v.caixa(tela_jogo, 92, 95, 148, 40)
    for i, nome in enumerate(menu["opcoes"]):
        x = 97 + (i % 2) * 70
        y = 103 + (i // 2) * 14
        if i == menu["indice"] and int(tempo * 2.5) % 2 == 0:
            pygame.draw.polygon(tela_jogo, v.PRETO, [(x, y + 2), (x + 4, y + 5), (x, y + 8)])
        tela_jogo.blit(v.imagem("sprites/icones/" + ICONE_DA_JOGADA[nome] + ".png"), (x + 6, y - 1))
        v.escrever(tela_jogo, nome, x + 20, y + 1)

def desenhar_partida(tela_jogo, jogo, tela):
    estado = jogo["estado"]
    cena = tela["cena"]
    rival = estado["rivais"][cena["rival"]]
    respira = int(jogo["tempo"] * 2) % 2  # quadro 0 e 1 se alternam: o personagem "respira"

    # fundo: céu, gramado e as duas bases ovais
    tela_jogo.fill((200, 228, 248))
    pygame.draw.rect(tela_jogo, (168, 216, 136), (0, 44, v.LARGURA, 51))
    pygame.draw.ellipse(tela_jogo, (120, 184, 104), (144, 47, 70, 16))
    pygame.draw.ellipse(tela_jogo, (120, 184, 104), (16, 82, 88, 20))

    if cena["mostra_rival"]:
        quadro = 2 if cena["quadro_rival"] == 2 else respira
        imagem = v.quadro(arquivo_do_rival(rival), quadro, 40)
        tela_jogo.blit(imagem, (158, 9 + cena["desce_rival"]), (0, 0, 40, 48 - cena["desce_rival"]))
    if cena["mostra_jogador"]:
        quadro = 2 if cena["quadro_jogador"] == 2 else respira
        imagem = v.quadro(arquivo_do_jogador(estado), quadro, 56)
        tela_jogo.blit(imagem, (32, 38 + cena["desce_jogador"]), (0, 0, 56, 56 - cena["desce_jogador"]))
    if cena["bola"] is not None:
        tela_jogo.blit(v.quadro("sprites/objetos/bola.png", int(jogo["tempo"] * 8), 8), (cena["bola"][0] - 4, cena["bola"][1] - 4))
    if cena["estrela"] is not None:
        tela_jogo.blit(v.imagem("sprites/objetos/impacto.png"), (cena["estrela"][0] - 6, cena["estrela"][1] - 6))
    if cena["taca"]:
        tela_jogo.blit(pygame.transform.scale_by(v.imagem("sprites/objetos/taca.png"), 2), (164, 30))

    # caixa do rival (em cima) e caixa do nosso atleta (embaixo), como nos RPGs antigos
    # (os nomes "Resistência" e "Energia" são os mesmos que o FFI.py usa)
    v.caixa(tela_jogo, 6, 6, 124, 36)
    v.escrever(tela_jogo, rival["nome"], 12, 11)
    v.barra(tela_jogo, 12, 22, 112, cena["vida_rival"], estado["vida_cheia"][cena["rival"]])
    v.escrever(tela_jogo, "Resistência " + str(cena["vida_rival"]) + "/" + str(estado["vida_cheia"][cena["rival"]]), 12, 30, v.AZUL)

    jogador = estado["jogador"]
    v.caixa(tela_jogo, 122, 58, 112, 36)
    v.escrever(tela_jogo, jogador["nome"], 128, 63)
    v.escrever(tela_jogo, "Nível " + str(cena["nivel"]), 228 - v.largura("Nível " + str(cena["nivel"])), 63)
    v.barra(tela_jogo, 128, 74, 100, cena["energia"], jogador["energia_maxima"])
    v.escrever(tela_jogo, "Energia " + str(cena["energia"]) + "/" + str(jogador["energia_maxima"]), 128, 82, v.AZUL)

    # faixa de conquista (por cima de tudo, menos da caixa de diálogo)
    if cena["conquista"] is not None:
        y = cena["conquista_y"]
        v.caixa(tela_jogo, 36, y, 168, 27, (252, 240, 196))
        tela_jogo.blit(v.imagem("sprites/icones/medalha.png"), (44, y + 8))
        if cena["brilho"]:
            for dx, dy in [(0, -3), (0, 3), (-3, 0), (3, 0), (0, 0)]:
                tela_jogo.fill(v.BRANCO, (55 + dx, y + 8 + dy, 1, 1))
        v.escrever(tela_jogo, "CONQUISTA!", 62, y + 5, v.AZUL)
        v.escrever(tela_jogo, cena["conquista"], 62, y + 15)

    # caixa de baixo: texto, ou o menu de jogadas quando é a vez do jogador
    if tela["fala"] is not None:
        v.desenhar_fala(tela_jogo, tela["fala"], jogo["tempo"])
    elif len(tela["passos"]) == 0 and tela["espera"] <= 0 and not tela["fim"]:
        v.caixa(tela_jogo, 0, 95, 92, 40)
        y = 104
        for linha in v.quebrar("O que " + jogador["nome"] + " vai fazer?", 76):
            v.escrever(tela_jogo, linha, 9, y)
            y = y + 13
        desenhar_jogadas(tela_jogo, tela["menu"], jogo["tempo"])
    else:
        v.caixa(tela_jogo, 0, 95, v.LARGURA, 40)
