# As telas fora da batalha: início, nome, posição, menu e escolha de copa.
# Cada tela é um dicionário com "nome". Para cada tela existe uma função que trata as teclas
# (tecla_...) e outra que desenha (desenhar_...). A tecla pode devolver a próxima tela.
import pygame

import FFI
from game import fichas
from game import regras
from game import visual as v

POSICOES = {"1": "atacante", "2": "meia", "3": "libero"}


# ------------------------------------------------------------------ início

def tela_inicio():
    v.musica("musica_inicio")
    return {"nome": "inicio"}


def tecla_inicio(jogo, tela, tecla):
    if tecla == "confirmar":
        v.tocar("confirmar")
        return tela_nome()


def desenhar_inicio(tela_jogo, jogo, tela):
    tela_jogo.fill((56, 104, 216))
    pygame.draw.rect(tela_jogo, (64, 168, 72), (0, 88, v.LARGURA, 47))
    pygame.draw.rect(tela_jogo, (248, 248, 240), (0, 88, v.LARGURA, 2))
    v.centralizar(tela_jogo, "FOOTBALL FRONTIER", 120, 22, v.BRANCO)
    v.centralizar(tela_jogo, "INTERNACIONAL", 120, 36, v.AMARELO)
    tela_jogo.blit(v.quadro("sprites/atletas/atacante_frente.png", int(jogo["tempo"] * 2), 40), (100, 52))
    tela_jogo.blit(v.quadro("sprites/objetos/bola.png", int(jogo["tempo"] * 4), 8), (128, 92))
    if int(jogo["tempo"] * 2) % 2 == 0:
        v.centralizar(tela_jogo, "START", 120, 112, v.BRANCO)


# ------------------------------------------------------------------ nome

def tela_nome():
    v.musica("musica_menu")
    return {"nome": "nome", "texto": "", "erro": "", "sim_nao": None, "digitando": True}


def tecla_nome(jogo, tela, tecla):
    if tela["sim_nao"] is not None:
        escolha = v.comando_menu(tela["sim_nao"], tecla)
        if escolha == "SIM":
            return tela_posicao(tela["texto"])
        if escolha == "NÃO" or tecla == "voltar":
            tela["sim_nao"] = None
            tela["digitando"] = True
        return None

    if tecla.startswith("texto:") and len(tela["texto"]) < 10:
        tela["texto"] = tela["texto"] + tecla[6:]
        tela["erro"] = ""
    elif tecla == "apagar":
        tela["texto"] = tela["texto"][:-1]
    elif tecla == "confirmar":
        tela["texto"] = tela["texto"].strip()
        if tela["texto"] == "":
            # mesma mensagem do criar_personagem() do FFI.py
            tela["erro"] = "O espaço reservado ao nome não pode ficar vazio."
            v.tocar("voltar")
        else:
            v.tocar("confirmar")
            tela["sim_nao"] = v.criar_menu(["SIM", "NÃO"])
            tela["digitando"] = False


def desenhar_nome(tela_jogo, jogo, tela):
    tela_jogo.fill((232, 240, 208))
    v.caixa(tela_jogo, 20, 20, 200, 50)
    v.escrever(tela_jogo, "Digite o nome do jogador:", 30, 30)
    cursor = "_" if int(jogo["tempo"] * 2) % 2 == 0 and tela["digitando"] else ""
    v.escrever(tela_jogo, tela["texto"] + cursor, 30, 48, v.AZUL)
    if tela["erro"] != "":
        fala = v.criar_fala([tela["erro"]])
        fala["letras"] = 999
        v.desenhar_fala(tela_jogo, fala, 0)
    if tela["sim_nao"] is not None:
        v.caixa(tela_jogo, 0, 95, v.LARGURA, 40)
        v.escrever(tela_jogo, "Seu nome é " + tela["texto"] + "?", 9, 104)
        v.caixa(tela_jogo, 176, 72, 56, 36)
        v.desenhar_menu(tela_jogo, tela["sim_nao"], 182, 80, 0, 13, jogo["tempo"])


# ------------------------------------------------------------------ posição (classe)

def tela_posicao(nome):
    return {"nome": "posicao", "nome_jogador": nome, "menu": v.criar_menu(["1", "2", "3"], 3), "sim_nao": None}


def tecla_posicao(jogo, tela, tecla):
    escolha = tela["menu"]["opcoes"][tela["menu"]["indice"]]
    if tela["sim_nao"] is not None:
        resposta = v.comando_menu(tela["sim_nao"], tecla)
        if resposta == "SIM":
            regras.criar_personagem(jogo["estado"], tela["nome_jogador"], escolha)
            # mesma mensagem do main() do FFI.py
            return tela_menu(['Personagem criado! Quando quiser começar, escolha "Iniciar partida".'])
        if resposta == "NÃO" or tecla == "voltar":
            tela["sim_nao"] = None
        return None
    if tecla == "voltar":
        return tela_nome()
    if v.comando_menu(tela["menu"], tecla) is not None:
        tela["sim_nao"] = v.criar_menu(["SIM", "NÃO"])


def desenhar_posicao(tela_jogo, jogo, tela):
    tela_jogo.fill((232, 240, 208))
    v.centralizar(tela_jogo, "Escolha seu atleta:", 120, 6)
    for i, escolha in enumerate(["1", "2", "3"]):
        x = 18 + i * 72
        if i == tela["menu"]["indice"]:
            pygame.draw.ellipse(tela_jogo, (120, 184, 120), (x - 4, 58, 48, 12))
            quadro = int(jogo["tempo"] * 2)
        else:
            quadro = 0
        tela_jogo.blit(v.quadro("sprites/atletas/" + POSICOES[escolha] + "_frente.png", quadro, 40), (x, 18))

    # os números vêm do criar_jogador() do FFI.py, então a tela sempre mostra o valor certo
    atleta = FFI.criar_jogador(tela["nome_jogador"], tela["menu"]["opcoes"][tela["menu"]["indice"]])
    v.caixa(tela_jogo, 0, 95, v.LARGURA, 40)
    if tela["sim_nao"] is None:
        v.escrever(tela_jogo, atleta["personagem"], 9, 104, v.AZUL)
        v.escrever(tela_jogo, "Energia " + str(atleta["energia_maxima"]) + "  Ataque " + str(atleta["ataque"])
                   + "  Defesa " + str(atleta["defesa"]), 9, 117)
    else:
        v.escrever(tela_jogo, "Jogar de " + atleta["personagem"] + "?", 9, 104)
        v.caixa(tela_jogo, 176, 72, 56, 36)
        v.desenhar_menu(tela_jogo, tela["sim_nao"], 182, 80, 0, 13, jogo["tempo"])


# ------------------------------------------------------------------ menu principal

### - As opções vêm do montar_opcoes() do FFI.py. A janela só acrescenta "Sala de troféus" e "Créditos".
def tela_menu(mensagens=None):
    v.musica("musica_menu")
    tela = {"nome": "menu", "menu": None, "fala": None}
    if mensagens:
        tela["fala"] = v.criar_fala(mensagens)
    return tela


def opcoes_do_menu(estado):
    opcoes = FFI.montar_opcoes(estado["jogador"], estado["partida_ativa"])
    opcoes.insert(len(opcoes) - 1, "Sala de troféus")
    opcoes.insert(len(opcoes) - 1, "Créditos")
    return opcoes


def tecla_menu(jogo, tela, tecla):
    estado = jogo["estado"]
    if tela["fala"] is not None:
        if v.comando_fala(tela["fala"], tecla):
            tela["fala"] = None
            if jogo["saindo"]:
                jogo["fechar"] = True
        return None

    if tela["menu"] is None or tela["menu"]["opcoes"] != opcoes_do_menu(estado):
        tela["menu"] = v.criar_menu(opcoes_do_menu(estado))
    acao = v.comando_menu(tela["menu"], tecla)

    # mesmos nomes de opção do main() do FFI.py
    if acao == "Criar personagem" or acao == "Criar novo personagem":
        return tela_nome()
    elif acao == "Iniciar partida":
        return tela_rota(FFI.rotas_liberadas(estado["progresso"]))
    elif acao == "Batalhar (Confrontar Rival)":
        from game import partida  # importa aqui dentro porque partida.py também usa este arquivo
        return partida.tela_partida(estado)
    elif acao == "Visualizar status":
        return fichas.tela_status()
    elif acao == "Consultar pontuação":
        return fichas.tela_pontuacao()
    elif acao == "Consultar conquistas":
        return fichas.tela_trofeus(comecar_nas_medalhas=True)
    elif acao == "Sala de troféus":
        return fichas.tela_trofeus()
    elif acao == "Créditos":
        return fichas.tela_creditos()
    elif acao == "Sair":
        # mesma mensagem do main() do FFI.py; a janela fecha quando a fala acaba
        jogo["saindo"] = True
        tela["fala"] = v.criar_fala(["Obrigado por jogar o FOOTBALL FRONTIER INTERNACIONAL!"])
    return None


def comecar_partida(estado, rota):
    regras.iniciar_partida(estado, rota)
    # mesma mensagem do main() do FFI.py
    return tela_menu(["Partida iniciada na " + FFI.nome_da_rota(rota) + "! Seu primeiro desafio será: "
                      + estado["rivais"][0]["nome"] + "."])


def desenhar_menu(tela_jogo, jogo, tela):
    estado = jogo["estado"]
    if tela["menu"] is None or tela["menu"]["opcoes"] != opcoes_do_menu(estado):
        tela["menu"] = v.criar_menu(opcoes_do_menu(estado))
    tela_jogo.fill((232, 240, 208))
    # linhas de 10 pixels: assim as 8 opções cabem acima da caixa de mensagem
    altura = 8 + len(tela["menu"]["opcoes"]) * 10
    v.caixa(tela_jogo, 4, 4, 160, altura)
    v.desenhar_menu(tela_jogo, tela["menu"], 10, 10, 0, 10, jogo["tempo"])

    if estado["personagem"] is not None:
        arquivo = "sprites/atletas/" + POSICOES[estado["personagem"]["escolha"]] + "_frente.png"
        pygame.draw.ellipse(tela_jogo, (120, 184, 120), (176, 62, 48, 12))
        tela_jogo.blit(v.quadro(arquivo, int(jogo["tempo"] * 2), 40), (180, 22))
        v.centralizar(tela_jogo, estado["personagem"]["nome"], 200, 9, v.AZUL)
        v.centralizar(tela_jogo, "Copas: " + str(estado["progresso"]["copas"]), 200, 80)
    if tela["fala"] is not None:
        v.desenhar_fala(tela_jogo, tela["fala"], jogo["tempo"])


# ------------------------------------------------------------------ escolha da copa

### - Mostra sempre as 3 copas, mas só dá pra escolher as que o rotas_liberadas() do FFI.py liberou.
### - As bloqueadas aparecem apagadas, com cadeado, para o jogador saber o que vem depois.
def tela_rota(liberadas):
    return {"nome": "rota", "liberadas": liberadas, "indice": 0, "aviso": ""}


def tecla_rota(jogo, tela, tecla):
    antes = tela["indice"]
    if tecla == "direita":
        tela["indice"] = (tela["indice"] + 1) % 3
    elif tecla == "esquerda":
        tela["indice"] = (tela["indice"] - 1) % 3
    elif tecla == "voltar":
        v.tocar("voltar")
        return tela_menu()
    elif tecla == "confirmar":
        rota = tela["indice"] + 1
        if rota in tela["liberadas"]:
            v.tocar("confirmar")
            return comecar_partida(jogo["estado"], rota)
        v.tocar("voltar")
        tela["aviso"] = "Bloqueada: vença a " + FFI.nome_da_rota(rota - 1) + " para liberar."
    if tela["indice"] != antes:
        v.tocar("mover")
        tela["aviso"] = ""


def desenhar_rota(tela_jogo, jogo, tela):
    tela_jogo.fill((232, 240, 208))
    v.centralizar(tela_jogo, "Escolha a copa:", 120, 6, v.AZUL)
    pisca = int(jogo["tempo"] * 3) % 2 == 0
    for i in range(3):
        rota = i + 1
        x = 10 + i * 76
        liberada = rota in tela["liberadas"]
        v.caixa(tela_jogo, x, 20, 68, 70, v.BRANCO if liberada else (200, 204, 216))
        arquivo = fichas.COPAS[rota] if liberada else "copa_vazia"
        tela_jogo.blit(pygame.transform.scale_by(v.imagem("sprites/objetos/" + arquivo + ".png"), 2), (x + 18, 28))
        if not liberada:
            fichas.icone(tela_jogo, "cadeado", x + 28, 44)
        nome = FFI.nome_da_rota(rota).replace("Copa ", "")
        v.centralizar(tela_jogo, nome, x + 34, 68, v.PRETO if liberada else v.CINZA)
        v.centralizar(tela_jogo, "3 rivais" if liberada else "bloqueada", x + 34, 78, v.AZUL if liberada else v.CINZA)
        if tela["indice"] == i and pisca:
            pygame.draw.rect(tela_jogo, v.VERMELHO, (x - 2, 18, 72, 74), 1)
    rota = tela["indice"] + 1
    if tela["aviso"] != "":
        texto = tela["aviso"]
    elif rota in tela["liberadas"]:
        texto = FFI.nome_da_rota(rota) + ": Enter para começar. Esc para voltar."
    else:
        texto = FFI.nome_da_rota(rota) + ": ainda bloqueada."
    fala = v.criar_fala([texto])
    fala["letras"] = 999
    v.desenhar_fala(tela_jogo, fala, 0)
