# O laço principal: abre a janela, lê as teclas, atualiza e desenha a tela atual 30 vezes por segundo.
import pygame

from game import fichas
from game import partida
from game import regras
from game import telas
from game import visual as v

# Teclas do jogo: setas ou WASD para mexer, Enter/Espaço/Z para confirmar, Esc/X para voltar.
TECLAS = {
    pygame.K_UP: "cima", pygame.K_w: "cima", pygame.K_DOWN: "baixo", pygame.K_s: "baixo",
    pygame.K_LEFT: "esquerda", pygame.K_a: "esquerda", pygame.K_RIGHT: "direita", pygame.K_d: "direita",
    pygame.K_RETURN: "confirmar", pygame.K_KP_ENTER: "confirmar", pygame.K_SPACE: "confirmar", pygame.K_z: "confirmar",
    pygame.K_ESCAPE: "voltar", pygame.K_x: "voltar", pygame.K_BACKSPACE: "voltar",
}

# Para cada tela: a função das teclas e a função que desenha.
TELAS = {
    "inicio": (telas.tecla_inicio, telas.desenhar_inicio),
    "nome": (telas.tecla_nome, telas.desenhar_nome),
    "posicao": (telas.tecla_posicao, telas.desenhar_posicao),
    "menu": (telas.tecla_menu, telas.desenhar_menu),
    "rota": (telas.tecla_rota, telas.desenhar_rota),
    "status": (fichas.tecla_status, fichas.desenhar_status),
    "pontuacao": (fichas.tecla_status, fichas.desenhar_pontuacao),
    "trofeus": (fichas.tecla_trofeus, fichas.desenhar_trofeus),
    "creditos": (fichas.tecla_creditos, fichas.desenhar_creditos),
    "partida": (partida.tecla_partida, partida.desenhar_partida),
}


### - Transforma um evento do pygame em um comando simples ("cima", "confirmar", ...).
### - Na tela do nome, as letras digitadas viram "texto:letra".
def ler_tecla(evento, tela):
    digitando = tela.get("digitando", False)
    if evento.type == pygame.TEXTINPUT and digitando:
        return "texto:" + evento.text
    if evento.type != pygame.KEYDOWN:
        return None
    if digitando:
        if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
            return "confirmar"
        if evento.key == pygame.K_BACKSPACE:
            return "apagar"
        return None
    return TECLAS.get(evento.key)


### - Troca de tela quando a função devolve uma tela nova (None = continua na mesma).
### - A troca não é na hora: começa uma transição, e a tela nova entra no meio dela.
def mudar(jogo, nova_tela):
    if nova_tela is not None:
        jogo["transicao"] = {"nova": nova_tela, "tempo": 0.0, "piscar": nova_tela["nome"] == "partida"}


def novo_jogo():
    return {"estado": regras.novo_estado(), "tela": telas.tela_inicio(), "tempo": 0.0, "saindo": False, "fechar": False,
            "transicao": None}


# ------------------------------------------------------------------ transição de tela

QUADRO_DA_TRANSICAO = 0.05  # cada passo da transição dura 0,05 segundo
FAIXAS = 8                  # a "persiana" tem 8 faixas pretas


### - Desenha a persiana: "fechado" vai de 0 (aberta) a 4 (toda preta).
def desenhar_persiana(tela_jogo, fechado):
    altura_da_faixa = v.ALTURA // FAIXAS + 1
    for faixa in range(FAIXAS):
        pygame.draw.rect(tela_jogo, v.PRETO, (0, faixa * altura_da_faixa, v.LARGURA, altura_da_faixa * fechado // 4))


### - Transição travada, quadro a quadro: na entrada da batalha a tela pisca 2 vezes (como no Pokémon);
### - depois a persiana fecha em 4 passos, a tela nova entra e a persiana abre em mais 4 passos.
def passo_da_transicao(jogo, tela_jogo, dt):
    transicao = jogo["transicao"]
    transicao["tempo"] = transicao["tempo"] + dt
    quadro = int(transicao["tempo"] / QUADRO_DA_TRANSICAO)
    piscadas = 4 if transicao["piscar"] else 0

    if quadro >= piscadas + 4:
        jogo["tela"] = transicao["nova"]
    TELAS[jogo["tela"]["nome"]][1](tela_jogo, jogo, jogo["tela"])

    if quadro < piscadas:
        if quadro % 2 == 0:
            tela_jogo.fill(v.BRANCO)
    elif quadro < piscadas + 4:
        desenhar_persiana(tela_jogo, quadro - piscadas + 1)
    elif quadro < piscadas + 8:
        desenhar_persiana(tela_jogo, piscadas + 7 - quadro)
    else:
        jogo["transicao"] = None


### - Um quadro do jogo: trata as teclas, avança textos e animações e desenha.
def passo(jogo, tela_jogo, eventos, dt):
    jogo["tempo"] = jogo["tempo"] + dt
    if jogo["transicao"] is not None:
        # durante a transição as teclas são ignoradas, só dá pra fechar a janela
        for evento in eventos:
            if evento.type == pygame.QUIT:
                jogo["fechar"] = True
        passo_da_transicao(jogo, tela_jogo, dt)
        return

    for evento in eventos:
        if evento.type == pygame.QUIT:
            jogo["fechar"] = True
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_m and not jogo["tela"].get("digitando"):
            v.alternar_mudo()
        else:
            tecla = ler_tecla(evento, jogo["tela"])
            if tecla is not None:
                mudar(jogo, TELAS[jogo["tela"]["nome"]][0](jogo, jogo["tela"], tecla))
            if jogo["transicao"] is not None:
                break  # as outras teclas deste quadro não vão para a tela antiga

    if jogo["tela"].get("fala") is not None:
        v.atualizar_fala(jogo["tela"]["fala"], dt)
    if jogo["tela"]["nome"] == "partida":
        mudar(jogo, partida.atualizar_partida(jogo, jogo["tela"], dt))
    TELAS[jogo["tela"]["nome"]][1](tela_jogo, jogo, jogo["tela"])


def main():
    pygame.init()
    pygame.display.set_caption("Football Frontier Internacional")
    # SCALED: o jogo desenha em 240x135 e o pygame amplia a janela sem borrar o pixel
    tela_jogo = pygame.display.set_mode((v.LARGURA, v.ALTURA), pygame.SCALED)
    pygame.display.set_icon(pygame.image.load(v.caminho("sprites", "objetos", "icone.png")))
    pygame.key.start_text_input()
    v.iniciar_som()

    relogio = pygame.time.Clock()
    jogo = novo_jogo()
    while not jogo["fechar"]:
        dt = relogio.tick(30) / 1000
        passo(jogo, tela_jogo, pygame.event.get(), dt)
        pygame.display.flip()
    pygame.quit()
