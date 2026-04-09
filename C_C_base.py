import pygame
import sys
import time
import math

# === Configurações Gerais ===
tamanho_quadrados = 105
num_linhas = 8
num_colunas = 8
largura = altura = tamanho_quadrados * num_colunas

# === Cores ===
castanho = (151, 101, 67)
beje = (201, 173, 149)
beje_peca = (253, 232, 218)
castanho_peca = (74, 40, 18)
laranja = (255, 140, 0)
rei_beje = (181, 107, 69)
rei_castanho = (204, 181, 163)

# === Tipos de peça ===
NORMAL = 0
REI = 1

# === Estado do tabuleiro ===
tabuleiro = {}
turno = beje_peca
selecionada = None

# === Funções utilitárias ===
def inicializar_pecas():
    global tabuleiro
    tabuleiro.clear()
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if linha == 0:
                tabuleiro[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 1 and 1 <= coluna < 7:
                tabuleiro[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 2 and 2 <= coluna < 6:
                tabuleiro[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 7:
                tabuleiro[(linha, coluna)] = (castanho_peca, NORMAL)
            elif linha == 6 and 1 <= coluna < 7:
                tabuleiro[(linha, coluna)] = (castanho_peca, NORMAL)
            elif linha == 5 and 2 <= coluna < 6:
                tabuleiro[(linha, coluna)] = (castanho_peca, NORMAL)

def desenhar_tabuleiro(interface):
    interface.fill(castanho)
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if (linha + coluna) % 2 == 1:
                pygame.draw.rect(interface, beje, (coluna * tamanho_quadrados, linha * tamanho_quadrados, tamanho_quadrados, tamanho_quadrados))

def desenhar_pecas(tabuleiro, interface):
    raio_pecas = tamanho_quadrados // 3
    for (linha, coluna), (cor, tipo_peca) in tabuleiro.items():
        x = coluna * tamanho_quadrados + tamanho_quadrados // 2
        y = linha * tamanho_quadrados + tamanho_quadrados // 2

        if selecionada == (linha, coluna):
            pygame.draw.circle(interface, laranja, (x, y), raio_pecas + 5)

        pygame.draw.circle(interface, cor, (x, y), raio_pecas)

        if tipo_peca == REI:
            pontos = []
            raio_grande = raio_pecas - 5
            raio_pequeno = raio_pecas - 15
            for i in range(5):
                angulo = math.pi/2 + i * 2*math.pi/5
                px = x + int(raio_grande * math.cos(angulo))
                py = y - int(raio_grande * math.sin(angulo))
                pontos.append((px, py))
                angulo += math.pi/5
                px = x + int(raio_pequeno * math.cos(angulo))
                py = y - int(raio_pequeno * math.sin(angulo))
                pontos.append((px, py))
            if cor == beje_peca:
                pygame.draw.polygon(interface, rei_beje, pontos)
            else:
                pygame.draw.polygon(interface, rei_castanho, pontos)

def promover_a_rei(posicao, tabuleiro):
    cor, _ = tabuleiro[posicao]
    tabuleiro[posicao] = (cor, REI)

def verificar_vitoria_tabuleiro(tabuleiro):
    pecas_bege = any(cor == beje_peca for (cor, _) in tabuleiro.values())
    pecas_castanhas = any(cor == castanho_peca for (cor, _) in tabuleiro.values())
    if not pecas_bege:
        return castanho_peca
    if not pecas_castanhas:
        return beje_peca
    return None

def obter_jogada(ia, tabuleiro, cor, nivel):
    print(f"IA ({'Bege' if cor == beje_peca else 'Castanho'}) - Nível: {nivel}")
    if nivel == "fácil":
        return ia(tabuleiro.copy(), 2, cor)
    elif nivel == "médio":
        return ia(tabuleiro.copy(), cor)
    elif nivel == "difícil":
        return ia(tabuleiro.copy(), cor)


def loop_ia_vs_ia(nivel_beje, nivel_castanho):
    tempo_total_bege = 0
    tempo_total_castanho = 0
    num_jogadas_bege = 0
    num_jogadas_castanho = 0

    import pygame
    pygame.init()
    interface = pygame.display.set_mode((840, 840))
    pygame.display.set_caption("IA vs IA")

    from IA_facil import escolher_movimento_facil
    from IA_medio import escolher_movimento_medio_wrapper as escolher_movimento_medio
    from IA_dificil import escolher_movimento_dificil_wrapper as escolher_movimento_dificil



    ia_beje = (
        escolher_movimento_facil if nivel_beje == "fácil"
        else escolher_movimento_medio if nivel_beje == "médio"
        else escolher_movimento_dificil
    )

    ia_castanho = (
        escolher_movimento_facil if nivel_castanho == "fácil"
        else escolher_movimento_medio if nivel_castanho == "médio"
        else escolher_movimento_dificil
        )


    inicializar_pecas()
    clock = pygame.time.Clock()

    global turno
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        desenhar_tabuleiro(interface)
        desenhar_pecas(tabuleiro, interface)
        pygame.display.update()

        vencedor = verificar_vitoria_tabuleiro(tabuleiro)
        if vencedor:
            if vencedor == beje_peca:
                vencedor_nivel = nivel_beje
            else:
                vencedor_nivel = nivel_castanho

            

            print("\n===== ESTATÍSTICAS =====")
            if num_jogadas_bege > 0:
                media_bege = tempo_total_bege / num_jogadas_bege
            else:
                media_bege = 0.0

            if num_jogadas_castanho > 0:
                media_castanho = tempo_total_castanho / num_jogadas_castanho
            else:
                media_castanho = 0.0
            print(f"Modo: {nivel_beje.capitalize()} (Bege) vs {nivel_castanho.capitalize()} (Castanho)")
            print(f"Vencedor: {vencedor_nivel.capitalize()} ({'Bege' if vencedor == beje_peca else 'Castanho'})")
            print(f"Jogadas Bege: {num_jogadas_bege}, Tempo total: {tempo_total_bege:.2f}s, Média: {media_bege:.2f}s")
            print(f"Jogadas Castanho: {num_jogadas_castanho}, Tempo total: {tempo_total_castanho:.2f}s, Média: {media_castanho:.2f}s")

            pygame.time.delay(3000)
            break

        if turno == beje_peca:
            inicio = time.time()
            movimento = obter_jogada(ia_beje, tabuleiro, beje_peca, nivel_beje)
            fim = time.time()
            tempo_total_bege += fim - inicio
            num_jogadas_bege += 1
        else:
            inicio = time.time()
            movimento = obter_jogada(ia_castanho, tabuleiro, castanho_peca, nivel_castanho)
            fim = time.time()
            tempo_total_castanho += fim - inicio
            num_jogadas_castanho += 1


        if movimento and movimento != ((-1, -1), (-1, -1)):

            if isinstance(movimento[0], tuple) and len(movimento[0]) == 3:
                for origem, meio, destino in movimento:
                    tabuleiro[destino] = tabuleiro.pop(origem)
                    if meio in tabuleiro:
                        del tabuleiro[meio]
                    origem = destino

                    
            else:
                origem, destino = movimento
                cor, tipo = tabuleiro[origem]
                if tipo == REI:
                    meio = encontrar_peca_saltada(origem, destino, tabuleiro)
                    if meio and meio in tabuleiro and tabuleiro[meio][0] != cor:
                        del tabuleiro[meio]
                elif abs(origem[0] - destino[0]) == 2 or abs(origem[1] - destino[1]) == 2:
                    meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)
                    if meio in tabuleiro and tabuleiro[meio][0] != cor:
                        del tabuleiro[meio]
                tabuleiro[destino] = tabuleiro.pop(origem)

            linha_dest, _ = destino
            cor, tipo = tabuleiro[destino]
            if tipo == NORMAL:
                if (linha_dest == 7 and cor == beje_peca) or (linha_dest == 0 and cor == castanho_peca):
                    promover_a_rei(destino, tabuleiro)

        turno = castanho_peca if turno == beje_peca else beje_peca
        clock.tick(1)

def encontrar_peca_saltada(origem, destino, tabuleiro):
    l1, c1 = origem
    l2, c2 = destino
    dl = 0 if l1 == l2 else (1 if l2 > l1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    l, c = l1 + dl, c1 + dc
    while (l, c) != (l2, c2):
        if (l, c) in tabuleiro:
            return (l, c)
        l += dl
        c += dc
    return None
