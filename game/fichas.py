# Telas de consulta com ícones: status, pontuação, sala de troféus e créditos.
# Os números vêm dos mesmos dicionários que o FFI.py usa (jogador, rivais e progresso);
# a diferença é que aqui cada informação tem um ícone em vez de virar uma linha de texto.
import pygame

import FFI
from game import visual as v

FUNDO = (232, 240, 208)
PAREDE = (206, 170, 120)
MADEIRA = (150, 100, 60)
ROTAS = [1, 2, 3]
COPAS = {1: "copa_regional", 2: "copa_continental", 3: "copa_mundial"}
CREDITOS = [
    ("EQUIPE", [("equipe", "Marcelo", "Back: regras e menu (FFI.py)"),
                ("equipe", "Leônidas", "Front: janela, desenhos e animação"),
                ("equipe", "Ewerthon", "Executável para Windows")]),
    ("SONS", [("musica", "Efeitos sonoros", "harvey656, no itch.io (CC0)"),
              ("musica", "Músicas", "dancramp, no itch.io (CC0)")]),
    ("FERRAMENTAS", [("computador", "Python e pygame-ce", "a janela, as imagens e os sons"),
                     ("computador", "PyInstaller", "o arquivo .exe"),
                     ("computador", "Piskel", "os desenhos em pixel art")]),
]


def icone(tela_jogo, nome, x, y):
    tela_jogo.blit(v.imagem("sprites/icones/" + nome + ".png"), (x, y))


def voltar_ao_menu():
    from game import telas  # importa aqui dentro porque telas.py também usa este arquivo
    v.tocar("voltar")
    return telas.tela_menu()


def desenhar_atleta(tela_jogo, jogo, x, y):
    from game import telas
    escolha = jogo["estado"]["personagem"]["escolha"]
    pygame.draw.ellipse(tela_jogo, (120, 184, 120), (x - 4, y + 40, 48, 12))
    tela_jogo.blit(v.quadro("sprites/atletas/" + telas.POSICOES[escolha] + "_frente.png", int(jogo["tempo"] * 2), 40), (x, y))


# ------------------------------------------------------------------ status (mesmos dados do mostrar_status)

def tela_status():
    return {"nome": "status"}


def tecla_status(jogo, tela, tecla):
    if tecla == "confirmar" or tecla == "voltar":
        return voltar_ao_menu()


def desenhar_status(tela_jogo, jogo, tela):
    estado = jogo["estado"]
    jogador = estado["jogador"]
    tela_jogo.fill(FUNDO)
    desenhar_atleta(tela_jogo, jogo, 18, 14)
    v.centralizar(tela_jogo, jogador["nome"], 38, 70, v.AZUL)
    v.centralizar(tela_jogo, jogador["personagem"], 38, 81)

    v.caixa(tela_jogo, 80, 4, 156, 88)
    linhas = [
        ("energia", "Energia", str(jogador["energia"]) + "/" + str(jogador["energia_maxima"])),
        ("ataque", "Ataque", str(jogador["ataque"])),
        ("defesa", "Defesa", str(jogador["defesa"])),
        ("nivel", "Nível", str(jogador["nivel"])),
        ("gols", "Gols", str(jogador["gols"])),
        ("pontos", "Pontuação", str(jogador["pontuacao"])),
    ]
    y = 10
    for nome_do_icone, rotulo, valor in linhas:
        icone(tela_jogo, nome_do_icone, 88, y)
        v.escrever(tela_jogo, rotulo, 104, y + 3)
        v.escrever(tela_jogo, valor, 228 - v.largura(valor), y + 3, v.AZUL)
        y = y + 13

    # a última parte do mostrar_status: como está a partida
    if estado["partida_ativa"] and estado["indice_rival"] < len(estado["rivais"]):
        rival = estado["rivais"][estado["indice_rival"]]
        texto = [FFI.nome_da_rota(estado["rota"]) + ": " + rival["nome"],
                 "Resistência do rival: " + str(rival["resistencia"])]
    elif len(estado["rivais"]) > 0 and jogador["gols"] == len(estado["rivais"]):
        texto = ["Resultado: Copa conquistada!"]
    else:
        texto = ["Resultado: nenhuma partida ativa."]
    fala = v.criar_fala(texto)
    fala["letras"] = 999
    v.desenhar_fala(tela_jogo, fala, 0)


# ------------------------------------------------------------------ pontuação (mesmos dados do consultar_pontuacao)

def tela_pontuacao():
    return {"nome": "pontuacao"}


def desenhar_pontuacao(tela_jogo, jogo, tela):
    estado = jogo["estado"]
    jogador = estado["jogador"]
    tela_jogo.fill(FUNDO)
    v.centralizar(tela_jogo, "PONTUAÇÃO DE " + jogador["nome"].upper(), 120, 6, v.AZUL)
    cartoes = [("gols", "Gols", jogador["gols"]), ("pontos", "Pontos", jogador["pontuacao"]),
               ("nivel", "Nível", jogador["nivel"]), ("copa", "Copas", estado["progresso"]["copas"])]
    for i, (nome_do_icone, rotulo, valor) in enumerate(cartoes):
        x = 8 + (i % 2) * 116
        y = 20 + (i // 2) * 52
        v.caixa(tela_jogo, x, y, 108, 46)
        if nome_do_icone == "copa":
            tela_jogo.blit(v.imagem("sprites/objetos/copa_mundial.png"), (x + 10, y + 15))
        else:
            icone(tela_jogo, nome_do_icone, x + 12, y + 17)
        v.escrever(tela_jogo, rotulo, x + 34, y + 10)
        v.escrever(tela_jogo, str(valor), x + 34, y + 26, v.AZUL)
    v.centralizar(tela_jogo, "Enter para voltar", 120, 124, v.CINZA)


# ------------------------------------------------------------------ sala de troféus

### - A sala tem 10 lugares: 3 copas na estante (uma por rota) e 7 medalhas no quadro (uma por conquista).
### - As setas andam pelos lugares e a caixa de baixo explica o que está selecionado.
def tela_trofeus(comecar_nas_medalhas=False):
    return {"nome": "trofeus", "indice": 3 if comecar_nas_medalhas else 0}


def lugares():
    return [("copa", rota) for rota in ROTAS] + [("medalha", id_conquista) for id_conquista in FFI.CONQUISTAS]


def tecla_trofeus(jogo, tela, tecla):
    total = len(lugares())
    antes = tela["indice"]
    if tecla == "direita":
        tela["indice"] = (tela["indice"] + 1) % total
    elif tecla == "esquerda":
        tela["indice"] = (tela["indice"] - 1) % total
    elif tecla == "baixo" and tela["indice"] < 3:
        tela["indice"] = 3 + tela["indice"] * 3
    elif tecla == "cima" and tela["indice"] >= 3:
        tela["indice"] = min(2, (tela["indice"] - 3) // 3)
    elif tecla == "confirmar" or tecla == "voltar":
        return voltar_ao_menu()
    if tela["indice"] != antes:
        v.tocar("mover")


def desenhar_trofeus(tela_jogo, jogo, tela):
    progresso = jogo["estado"]["progresso"]
    tela_jogo.fill(PAREDE)
    v.centralizar(tela_jogo, "SALA DE TROFÉUS", 120, 4, v.BRANCO)
    pisca = int(jogo["tempo"] * 3) % 2 == 0

    # estante das copas
    pygame.draw.rect(tela_jogo, MADEIRA, (16, 52, 208, 5))
    pygame.draw.rect(tela_jogo, v.PRETO, (16, 57, 208, 1))
    for i, rota in enumerate(ROTAS):
        x = 32 + i * 72
        arquivo = COPAS[rota] if rota in progresso["rotas_vencidas"] else "copa_vazia"
        tela_jogo.blit(pygame.transform.scale_by(v.imagem("sprites/objetos/" + arquivo + ".png"), 2), (x, 20))
        if tela["indice"] == i and pisca:
            pygame.draw.rect(tela_jogo, v.BRANCO, (x - 3, 17, 38, 38), 1)

    # quadro das medalhas
    pygame.draw.rect(tela_jogo, MADEIRA, (12, 64, 216, 24))
    pygame.draw.rect(tela_jogo, v.PRETO, (12, 64, 216, 24), 1)
    for i, id_conquista in enumerate(FFI.CONQUISTAS):
        x = 22 + i * 30
        icone(tela_jogo, "medalha" if id_conquista in progresso["conquistas"] else "cadeado", x, 70)
        if tela["indice"] == 3 + i and pisca:
            pygame.draw.rect(tela_jogo, v.BRANCO, (x - 3, 67, 18, 18), 1)

    # caixa de baixo: o que está selecionado
    tipo, chave = lugares()[tela["indice"]]
    if tipo == "copa":
        situacao = "Conquistada!" if chave in progresso["rotas_vencidas"] else "Ainda não conquistada."
        texto = [FFI.nome_da_rota(chave) + ": " + situacao]
    else:
        nome, descricao = FFI.CONQUISTAS[chave]
        situacao = "" if chave in progresso["conquistas"] else " (bloqueada)"
        texto = [nome + situacao + ": " + descricao]
    fala = v.criar_fala(texto)
    fala["letras"] = 999
    v.desenhar_fala(tela_jogo, fala, 0)
    contagem = str(len(progresso["conquistas"])) + "/" + str(len(FFI.CONQUISTAS))
    v.escrever(tela_jogo, contagem, 228 - v.largura(contagem), 4, v.BRANCO)


# ------------------------------------------------------------------ créditos em páginas curtas

def tela_creditos():
    return {"nome": "creditos", "pagina": 0}


def tecla_creditos(jogo, tela, tecla):
    if tecla == "direita" or tecla == "confirmar":
        if tela["pagina"] + 1 == len(CREDITOS):
            return voltar_ao_menu()
        tela["pagina"] = tela["pagina"] + 1
        v.tocar("mover")
    elif tecla == "esquerda" and tela["pagina"] > 0:
        tela["pagina"] = tela["pagina"] - 1
        v.tocar("mover")
    elif tecla == "voltar":
        return voltar_ao_menu()


def desenhar_creditos(tela_jogo, jogo, tela):
    titulo, itens = CREDITOS[tela["pagina"]]
    tela_jogo.fill(FUNDO)
    v.caixa(tela_jogo, 4, 4, 232, 127)
    v.escrever(tela_jogo, "CRÉDITOS: " + titulo, 12, 11, v.AZUL)
    pagina = str(tela["pagina"] + 1) + "/" + str(len(CREDITOS))
    v.escrever(tela_jogo, pagina, 228 - v.largura(pagina), 11, v.CINZA)
    y = 30
    for nome_do_icone, nome, detalhe in itens:
        icone(tela_jogo, nome_do_icone, 14, y + 4)
        v.escrever(tela_jogo, nome, 32, y)
        v.escrever(tela_jogo, detalhe, 32, y + 11, v.AZUL)
        y = y + 30
    if int(jogo["tempo"] * 2.5) % 2 == 0:
        pygame.draw.polygon(tela_jogo, v.VERMELHO, [(222, 120), (228, 123), (222, 126)])
