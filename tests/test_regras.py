# Confere se a janela joga exatamente igual ao FFI.py do Marcelo.
import contextlib
import io
import random

import FFI
from game import regras


### - Joga uma partida inteira pelo jogar_desafio() original, com as jogadas já escolhidas.
def partida_pelo_terminal(semente, rota, escolha, jogadas, monkeypatch):
    random.seed(semente)
    jogador = FFI.criar_jogador("Teste", escolha)
    rivais = FFI.criar_rivais(rota)
    progresso = {"copas": 0, "rotas_vencidas": [1, 2], "conquistas": []}
    controle = FFI.criar_controle()
    fila = [str(j) for j in jogadas]
    monkeypatch.setattr(FFI, "ler_opcao", lambda mensagem, validas: fila.pop(0))
    monkeypatch.setattr(FFI, "pausar", lambda: None)
    with contextlib.redirect_stdout(io.StringIO()):
        indice, ativa = FFI.jogar_desafio(jogador, rivais, 0, rota, progresso, controle)
    return jogador, rivais, progresso, indice


### - Joga a mesma partida pela ponte da janela, um turno por vez.
def partida_pela_janela(semente, rota, escolha, jogadas):
    random.seed(semente)
    estado = regras.novo_estado()
    estado["progresso"]["rotas_vencidas"] = [1, 2]
    regras.criar_personagem(estado, "Teste", escolha)
    regras.iniciar_partida(estado, rota)
    for jogada in jogadas:
        if not estado["partida_ativa"]:
            break
        regras.jogar_turno(estado, jogada)
    return estado


def test_janela_joga_igual_ao_terminal(monkeypatch):
    sorteio = random.Random(7)
    for semente in range(60):
        rota = 1 + semente % 3
        escolha = str(1 + semente % 2 + (semente // 7) % 2)
        jogadas = [sorteio.randint(1, 3) for _ in range(300)]
        jogador, rivais, progresso, indice = partida_pelo_terminal(semente, rota, escolha, list(jogadas), monkeypatch)
        estado = partida_pela_janela(semente, rota, escolha, jogadas)
        assert estado["jogador"] == jogador
        assert estado["rivais"] == rivais
        assert estado["progresso"] == progresso
        assert estado["indice_rival"] == indice


def test_jogada_do_rival_bate_com_o_vencedor():
    random.seed(1)
    estado = regras.novo_estado()
    regras.criar_personagem(estado, "Teste", "1")
    regras.iniciar_partida(estado, 1)
    while estado["partida_ativa"]:
        resultado = regras.jogar_turno(estado, 1)
        assert FFI.descobrir_vencedor(1, resultado["jogada_rival"]) == resultado["vencedor"]
        assert resultado["textos"][0].startswith("Você jogou: Chutar")


def test_copa_libera_a_proxima_rota():
    random.seed(2)
    estado = regras.novo_estado()
    regras.criar_personagem(estado, "Teste", "1")
    for rota in [1, 2, 3]:
        for tentativa in range(200):
            regras.iniciar_partida(estado, rota)
            resultado = None
            while estado["partida_ativa"]:
                # joga a jogada que vence a próxima do padrão (o jogador que aprende o rival ganha)
                rival = estado["rivais"][estado["indice_rival"]]
                proxima = rival["padrao"][rival["turno"] % len(rival["padrao"])]
                vence = {1: 3, 2: 1, 3: 2}[proxima]
                resultado = regras.jogar_turno(estado, vence)
            if resultado["copa"]:
                break
        assert rota in estado["progresso"]["rotas_vencidas"]
    assert FFI.rotas_liberadas(estado["progresso"]) == [1, 2, 3]
    assert "lenda" in estado["progresso"]["conquistas"]


def test_derrota_quando_a_energia_acaba():
    random.seed(4)
    estado = regras.novo_estado()
    regras.criar_personagem(estado, "Teste", "3")
    regras.iniciar_partida(estado, 3)
    resultado = None
    while estado["partida_ativa"]:
        rival = estado["rivais"][estado["indice_rival"]]
        proxima = rival["padrao"][rival["turno"] % len(rival["padrao"])]
        perde = {1: 2, 2: 3, 3: 1}[proxima]
        resultado = regras.jogar_turno(estado, perde)
    assert resultado["derrota"]
    assert estado["jogador"]["energia"] == 0
    assert "Sua energia chegou a zero" in resultado["textos_gol"][-1]


def test_fugir_encerra_a_partida():
    estado = regras.novo_estado()
    regras.criar_personagem(estado, "Teste", "2")
    regras.iniciar_partida(estado, 1)
    regras.fugir(estado)
    assert not estado["partida_ativa"]
    assert FFI.montar_opcoes(estado["jogador"], estado["partida_ativa"])[0] == "Iniciar partida"
