import pygame
import sys
import random
from copy import deepcopy
import math
from IA_dificil import escolher_movimento_dificil_wrapper as escolher_movimento_dificil



# Cores e constantes
tamanho_quadrados = 105
num_linhas = 8
num_colunas = 8
largura = altura = tamanho_quadrados * num_colunas
castanho = (151, 101, 67)
beje = (201, 173, 149)
beje_peca = (253, 232, 218)
castanho_peca = (74, 40, 18)
laranja = (255, 140, 0)
verde = (0, 255, 0)
rei_beje = (181, 107, 69)
rei_castanho = (204, 181, 163)
NORMAL = 0
REI = 1

# Inicia pygame
pygame.init()
interface = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("Dameo Puzzle Mode")
fonte = pygame.font.SysFont('Arial', 40)

# Funções visuais reutilizáveis
def desenhar_tabuleiro():
    interface.fill(castanho)
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if (linha + coluna) % 2 == 1:
                pygame.draw.rect(interface, beje, (coluna * tamanho_quadrados, linha * tamanho_quadrados, tamanho_quadrados, tamanho_quadrados))

def desenhar_pecas(tabuleiro, selecionada, destaque=None):
    raio = tamanho_quadrados // 3
    for (linha, coluna), (cor, tipo) in tabuleiro.items():
        x = coluna * tamanho_quadrados + tamanho_quadrados // 2
        y = linha * tamanho_quadrados + tamanho_quadrados // 2

        if selecionada == (linha, coluna):
            pygame.draw.circle(interface, laranja, (x, y), raio + 5)
        if destaque and (linha, coluna) in destaque:
            pygame.draw.circle(interface, verde, (x, y), raio + 8, 3)

        pygame.draw.circle(interface, cor, (x, y), raio)

        if tipo == REI:
            pontos = []
            r1, r2 = raio - 5, raio - 15
            for i in range(5):
                ang = math.pi/2 + i * 2 * math.pi / 5
                px = x + int(r1 * math.cos(ang))
                py = y - int(r1 * math.sin(ang))
                pontos.append((px, py))
                ang += math.pi / 5
                px = x + int(r2 * math.cos(ang))
                py = y - int(r2 * math.sin(ang))
                pontos.append((px, py))
            pygame.draw.polygon(interface, rei_castanho if cor == castanho_peca else rei_beje, pontos)

    if destaque:
        for pos in destaque:
            if pos not in tabuleiro:
                linha, coluna = pos
                x = coluna * tamanho_quadrados + tamanho_quadrados // 2
                y = linha * tamanho_quadrados + tamanho_quadrados // 2
                pygame.draw.circle(interface, verde, (x, y), raio + 8, 3)

def desenhar_botao_tentar_novamente():
    texto = fonte.render("Tentar Outro Puzzle", True, (0, 0, 0))
    rect = texto.get_rect(center=(largura // 2, altura - 50))
    pygame.draw.rect(interface, (200, 200, 200), rect.inflate(20, 10))
    interface.blit(texto, rect)
    return rect

def desenhar_botao_inicio():
    texto = fonte.render("Início", True, (0, 0, 0))
    rect = texto.get_rect(center=(largura // 2, altura - 110))
    pygame.draw.rect(interface, (220, 220, 220), rect.inflate(20, 10))
    interface.blit(texto, rect)
    return rect


def desenhar_mensagem_resultado(mensagem):
    texto = fonte.render(mensagem, True, (255, 255, 255))
    rect = texto.get_rect(center=(largura // 2, 30))
    pygame.draw.rect(interface, (0, 0, 0), rect.inflate(20, 10))
    interface.blit(texto, rect)

# Gerar puzzle aleatório
def gerar_tabuleiro_puzzle():
    tabuleiro = {}
    total_pecas = random.randint(5, 10)
    pecas_colocadas = 0
    while pecas_colocadas < total_pecas:
        linha = random.randint(0, 7)
        coluna = random.randint(0, 7)
        if (linha + coluna) % 2 == 1 and (linha, coluna) not in tabuleiro:
            cor = random.choice([castanho_peca, beje_peca])
            tipo = REI if random.random() < 0.2 else NORMAL
            tabuleiro[(linha, coluna)] = (cor, tipo)
            pecas_colocadas += 1
    return tabuleiro

def posicao_rato():
    x, y = pygame.mouse.get_pos()
    return y // tamanho_quadrados, x // tamanho_quadrados

def jogadas_iguais(j1, j2):
    if isinstance(j2, list) and isinstance(j1, tuple):
        return j1[0] == j2[0][0] and j1[1] == j2[-1][2]
    if isinstance(j1, list) and isinstance(j2, list):
        return j1 == j2
    return j1 == j2

def puzzle_mode():
    from menu_principal_final import menu

    tabuleiro = gerar_tabuleiro_puzzle()
    selecionada = None
    movimento_jogador = None
    movimento_ia = escolher_movimento_dificil(deepcopy(tabuleiro), castanho_peca)
    turno = castanho_peca
    estado = "jogando"
    botao_rect = None
    mensagem = ""

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if estado != "jogando":
                    if botao_rect and botao_rect.collidepoint(evento.pos):
                        return puzzle_mode()
                    if botao_inicio_rect and botao_inicio_rect.collidepoint(evento.pos):
                        return menu()

                elif turno == castanho_peca and estado == "jogando":
                    linha, coluna = posicao_rato()
                    pos = (linha, coluna)
                    if selecionada is None:
                        if pos in tabuleiro and tabuleiro[pos][0] == castanho_peca:
                            selecionada = pos
                    else:
                        destino = pos
                        movimento_jogador = (selecionada, destino)
                        if jogadas_iguais(movimento_jogador, movimento_ia):
                            mensagem = " Acertaste! Jogaste como a IA difícil!"
                        else:
                            mensagem = " Jogada diferente. A IA faria outra jogada."
                        estado = "terminado"

        desenhar_tabuleiro()
        destaque = None
        if estado == "terminado":
            if isinstance(movimento_ia, list):
                destaque = [passo[0] for passo in movimento_ia] + [movimento_ia[-1][2]]
            else:
                destaque = [movimento_ia[0], movimento_ia[1]]
        desenhar_pecas(tabuleiro, selecionada, destaque)

        if estado == "terminado":
            botao_rect = desenhar_botao_tentar_novamente()
            desenhar_mensagem_resultado(mensagem)
            botao_inicio_rect = desenhar_botao_inicio()


        pygame.display.update()


