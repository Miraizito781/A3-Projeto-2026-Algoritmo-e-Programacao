# Testa as telas de verdade (sem abrir janela): apertando teclas como um jogador faria.
import json
import os
import random

import pygame

import FFI
from game import jogo as J
from game import visual as v

pygame.init()
TELA = pygame.display.set_mode((v.LARGURA, v.ALTURA))
v.iniciar_som()


def apertar(jogo, tecla, vezes=1):
    for _ in range(vezes):
        J.passo(jogo, TELA, [pygame.event.Event(pygame.KEYDOWN, key=tecla)], 1 / 30)
        esperar(jogo, 0.6)  # tempo da transição de tela (piscar + persiana)


def digitar(jogo, texto):
    for letra in texto:
        J.passo(jogo, TELA, [pygame.event.Event(pygame.TEXTINPUT, text=letra)], 1 / 30)


def esperar(jogo, segundos):
    for _ in range(max(1, int(segundos * 30))):
        J.passo(jogo, TELA, [], 1 / 30)


def criar_personagem(jogo, nome="Leo"):
    apertar(jogo, pygame.K_RETURN)          # START
    digitar(jogo, nome)
    apertar(jogo, pygame.K_RETURN)          # confirma o nome
    apertar(jogo, pygame.K_RETURN)          # SIM
    apertar(jogo, pygame.K_RETURN)          # escolhe o Atacante
    apertar(jogo, pygame.K_RETURN)          # SIM
    esperar(jogo, 3)                        # o texto termina de aparecer
    apertar(jogo, pygame.K_RETURN)          # fecha a mensagem


def test_comeco_pede_nome_e_posicao_com_confirmacao():
    jogo = J.novo_jogo()
    assert jogo["tela"]["nome"] == "inicio"
    apertar(jogo, pygame.K_RETURN)
    assert jogo["tela"]["nome"] == "nome"
    apertar(jogo, pygame.K_RETURN)  # nome vazio não passa
    assert jogo["tela"]["nome"] == "nome" and jogo["tela"]["erro"] != ""
    digitar(jogo, "Leo")
    apertar(jogo, pygame.K_RETURN)
    apertar(jogo, pygame.K_DOWN)    # NÃO
    apertar(jogo, pygame.K_RETURN)
    assert jogo["tela"]["nome"] == "nome" and jogo["tela"]["texto"] == "Leo"
    apertar(jogo, pygame.K_RETURN)
    apertar(jogo, pygame.K_RETURN)  # SIM
    assert jogo["tela"]["nome"] == "posicao"
    apertar(jogo, pygame.K_RIGHT)
    apertar(jogo, pygame.K_RETURN)
    apertar(jogo, pygame.K_RETURN)  # SIM
    assert jogo["tela"]["nome"] == "menu"
    assert jogo["estado"]["personagem"] == {"nome": "Leo", "escolha": "2"}


def test_menu_usa_as_opcoes_do_ffi():
    jogo = J.novo_jogo()
    criar_personagem(jogo)
    opcoes = jogo["tela"]["menu"]["opcoes"]
    assert opcoes[:-3] == FFI.montar_opcoes(jogo["estado"]["jogador"], False)[:-1]
    assert opcoes[-3:] == ["Sala de troféus", "Créditos", "Sair"]


def test_partida_inteira_pelo_teclado():
    random.seed(5)
    jogo = J.novo_jogo()
    criar_personagem(jogo)
    apertar(jogo, pygame.K_RETURN)      # Iniciar partida
    apertar(jogo, pygame.K_RETURN)      # escolhe a Copa Regional
    esperar(jogo, 3)
    apertar(jogo, pygame.K_RETURN)      # fecha a mensagem
    assert jogo["estado"]["partida_ativa"]
    apertar(jogo, pygame.K_RETURN)      # Batalhar
    assert jogo["tela"]["nome"] == "partida"
    for _ in range(3000):
        if jogo["tela"]["nome"] != "partida":
            break
        apertar(jogo, pygame.K_RETURN)  # sempre CHUTAR e passa os textos
        esperar(jogo, 0.2)
    assert jogo["tela"]["nome"] == "menu"
    assert not jogo["estado"]["partida_ativa"]
    progresso = jogo["estado"]["progresso"]
    assert progresso["copas"] == 1 or jogo["estado"]["jogador"]["energia"] == 0


def test_teclas_aleatorias_nao_quebram_o_jogo():
    sorteio = random.Random(11)
    teclas = [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_RETURN,
              pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_m]
    jogo = J.novo_jogo()
    for _ in range(4000):
        if jogo["tela"].get("digitando"):
            digitar(jogo, "Ana")
        tecla = sorteio.choice(teclas)
        J.passo(jogo, TELA, [pygame.event.Event(pygame.KEYDOWN, key=tecla)], 1 / 30)
        if jogo["fechar"]:
            jogo = J.novo_jogo()


def test_todos_os_desenhos_e_sons_existem():
    for rota in [1, 2, 3]:
        for rival in FFI.criar_rivais(rota):
            assert os.path.exists(v.caminho("sprites", "rivais", v.nome_de_arquivo(rival["nome"]) + ".png"))
    for nome in ["atacante", "meia", "libero"]:
        assert os.path.exists(v.caminho("sprites", "atletas", nome + "_costas.png"))
        assert os.path.exists(v.caminho("sprites", "atletas", nome + "_frente.png"))
    for som in ["mover", "confirmar", "voltar", "chute", "drible", "defesa", "dano", "impacto", "gol", "conquista"]:
        assert os.path.exists(v.caminho("sons", som + ".wav"))
    for musica in ["musica_inicio", "musica_menu", "musica_partida", "musica_copa", "musica_derrota"]:
        assert os.path.exists(v.caminho("sons", musica + ".ogg"))


def test_fonte_tem_todas_as_letras_dos_textos():
    with open(v.caminho("fonte", "fonte.json"), encoding="utf-8") as arquivo:
        letras = json.load(arquivo)["letras"]
    textos = []
    for rota in [1, 2, 3]:
        for rival in FFI.criar_rivais(rota):
            textos += [rival["nome"], rival["estilo"]] + list(rival["acoes"].values())
    for dados in FFI.CONQUISTAS.values():
        textos += dados
    textos.append("Você jogou: Chutar | O rival jogou: Chutão (Chutar) [x] 10/34")
    faltando = {letra for texto in textos for letra in texto if letra not in letras}
    assert faltando == set()


def test_telas_de_consulta_abrem_e_voltam_pelo_menu():
    jogo = J.novo_jogo()
    criar_personagem(jogo)
    for opcao, nome_da_tela in [("Visualizar status", "status"), ("Consultar pontuação", "pontuacao"),
                                ("Consultar conquistas", "trofeus"), ("Sala de troféus", "trofeus"), ("Créditos", "creditos")]:
        jogo["tela"]["menu"]["indice"] = jogo["tela"]["menu"]["opcoes"].index(opcao)
        apertar(jogo, pygame.K_RETURN)
        assert jogo["tela"]["nome"] == nome_da_tela
        apertar(jogo, pygame.K_RIGHT, 12)  # anda pelos troféus e pelas páginas dos créditos
        apertar(jogo, pygame.K_ESCAPE)
        assert jogo["tela"]["nome"] == "menu"


def test_conquista_tem_animacao_e_aviso_do_ffi():
    from game import partida
    passos = partida.animar_conquistas(["CONQUISTA DESBLOQUEADA: Primeiro Gol - Marque o seu primeiro gol."])
    assert passos[0]["conquista"] == "Primeiro Gol" and passos[0]["som"] == "conquista"
    assert {"fala": ["CONQUISTA DESBLOQUEADA: Primeiro Gol - Marque o seu primeiro gol."]} in passos
    assert passos[-1]["conquista"] is None


def test_escolha_da_copa_respeita_o_rotas_liberadas():
    jogo = J.novo_jogo()
    criar_personagem(jogo)
    apertar(jogo, pygame.K_RETURN)      # Iniciar partida
    assert jogo["tela"]["nome"] == "rota"
    apertar(jogo, pygame.K_RIGHT)       # Copa Continental, ainda bloqueada
    apertar(jogo, pygame.K_RETURN)
    assert jogo["tela"]["nome"] == "rota" and "Bloqueada" in jogo["tela"]["aviso"]
    assert not jogo["estado"]["partida_ativa"]
    jogo["estado"]["progresso"]["rotas_vencidas"].append(1)
    apertar(jogo, pygame.K_ESCAPE)
    apertar(jogo, pygame.K_RETURN)      # Iniciar partida de novo, agora com a Continental liberada
    apertar(jogo, pygame.K_RIGHT)
    apertar(jogo, pygame.K_RETURN)
    assert jogo["estado"]["partida_ativa"] and jogo["estado"]["rota"] == 2


def test_transicao_troca_a_tela_no_meio_e_termina():
    jogo = J.novo_jogo()
    J.passo(jogo, TELA, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)], 1 / 30)
    assert jogo["transicao"] is not None and jogo["tela"]["nome"] == "inicio"
    esperar(jogo, 0.6)
    assert jogo["transicao"] is None and jogo["tela"]["nome"] == "nome"
