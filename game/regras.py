# Ponte entre a janela e o FFI.py (a parte do Marcelo). As regras são todas dele; aqui só guardamos
# as mesmas variáveis do main() dele e jogamos UM turno por vez, na mesma ordem do jogar_desafio().
# Os textos que aparecem na caixa de diálogo são os próprios print das funções dele.
import contextlib
import io

import FFI


### - O estado do jogo tem as mesmas variáveis que o main() do FFI.py usa.
def novo_estado():
    return {
        "personagem": None,
        "jogador": None,
        "rivais": [],
        "indice_rival": 0,
        "rota": 1,
        "partida_ativa": False,
        "controle": FFI.criar_controle(),
        "progresso": {"copas": 0, "rotas_vencidas": [], "conquistas": []},
        "vida_cheia": [],  # resistência inicial de cada rival, só para desenhar a barra
    }


### - Roda uma função do FFI.py e guarda o que ela escreveria no terminal, linha por linha.
def texto_de(funcao, *valores):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        funcao(*valores)
    linhas = []
    for linha in saida.getvalue().split("\n"):
        if linha.strip() != "" and not linha.startswith("====="):
            linhas.append(linha.strip())
    return linhas


### - Mesma coisa que a opção "Criar personagem" do main().
def criar_personagem(estado, nome, escolha):
    estado["personagem"] = {"nome": nome, "escolha": escolha}
    estado["jogador"] = FFI.criar_jogador(nome, escolha)
    estado["rivais"] = []
    estado["indice_rival"] = 0


### - Mesma coisa que a opção "Iniciar partida" do main().
def iniciar_partida(estado, rota):
    personagem = estado["personagem"]
    estado["rota"] = rota
    estado["jogador"] = FFI.criar_jogador(personagem["nome"], personagem["escolha"])
    estado["rivais"] = FFI.criar_rivais(rota)
    estado["indice_rival"] = 0
    estado["controle"] = FFI.criar_controle()
    estado["partida_ativa"] = True
    estado["vida_cheia"] = [rival["resistencia"] for rival in estado["rivais"]]


### - Um turno da batalha: é o miolo do laço do jogar_desafio(), usando o executar_rodada() do Marcelo.
### - Devolve o que aconteceu (para a animação) e os textos (para a caixa de diálogo).
def jogar_turno(estado, jogada):
    jogador = estado["jogador"]
    rival = estado["rivais"][estado["indice_rival"]]
    controle = estado["controle"]
    progresso = estado["progresso"]
    avisos = []
    energia_antes = jogador["energia"]
    resistencia_antes = rival["resistencia"]

    textos = texto_de(FFI.executar_rodada, jogador, rival, jogada, controle, progresso, avisos)

    # Quem venceu dá pra saber pelo que mudou: o dano mínimo é 1, então sempre muda alguma coisa.
    if rival["resistencia"] < resistencia_antes:
        vencedor = "jogador"
    elif jogador["energia"] < energia_antes:
        vencedor = "rival"
    else:
        vencedor = "empate"

    # Com a jogada do jogador e o vencedor, só uma jogada do rival encaixa (é tipo pedra, papel e tesoura).
    jogada_rival = jogada
    for numero in [1, 2, 3]:
        if FFI.descobrir_vencedor(jogada, numero) == vencedor:
            jogada_rival = numero

    resultado = {"rival": rival, "jogada": jogada, "jogada_rival": jogada_rival, "vencedor": vencedor,
                 "textos": textos, "textos_gol": [], "gol": False, "copa": False, "derrota": False}

    # Daqui pra baixo é igual ao jogar_desafio().
    if rival["resistencia"] == 0:
        energia_do_gol = jogador["energia"]
        FFI.tentar_conquista(progresso, "primeiro_gol", avisos)
        if not controle["levou_dano_rival"]:
            FFI.tentar_conquista(progresso, "gol_limpo", avisos)
        resultado["textos_gol"] = texto_de(FFI.registrar_gol, jogador)
        resultado["gol"] = True
        estado["indice_rival"] = estado["indice_rival"] + 1
        controle["levou_dano_rival"] = False

        if estado["indice_rival"] == len(estado["rivais"]):
            resultado["textos_gol"] += texto_de(FFI.registrar_copa, progresso, estado["rota"], controle, energia_do_gol, avisos)
            resultado["copa"] = True
            estado["partida_ativa"] = False
        else:
            resultado["textos_gol"].append("Próximo desafio: " + estado["rivais"][estado["indice_rival"]]["nome"])

    if jogador["energia"] == 0:
        resultado["textos_gol"].append("Sua energia chegou a zero. Você perdeu a partida.")
        resultado["derrota"] = True
        estado["partida_ativa"] = False

    resultado["avisos"] = texto_de(FFI.mostrar_avisos, avisos)
    return resultado


### - Opção 4 do jogar_desafio(): fugir da partida.
def fugir(estado):
    estado["partida_ativa"] = False
