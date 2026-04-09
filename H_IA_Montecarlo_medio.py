import pygame
import math
import random
import sys

# Inicializar pygame
pygame.init()

# Configurações do tabuleiro e da tela
tamanho_quadrados = 105
num_linhas = 8
num_colunas = 8
largura = altura = tamanho_quadrados * num_colunas

# Cores
branco = (255, 255, 255)
castanho = (151, 101, 67)
beje_peca = (253, 232, 218)
castanho_peca = (74, 40, 18)
beje = (201, 173, 149)
laranja = (255, 140, 0)  # Para destacar a peça selecionada
light = (8, 243, 243)
rei_beje = (181, 107, 69)    # Coroa do rei bege
rei_castanho = (204, 181, 163)  # Coroa do rei castanho

# Criar janela do jogo
interface = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("Jogo Dameo")

# Classe para manter o estado de captura
class EstadoJogo:
    def __init__(self):
        self.capture_chain = []      # sequência de capturas
        self.pieces_to_remove = []   # peças para remover após sequência
        self.in_capture_sequence = False

# Tipos de peças
NORMAL = 0
REI = 1

# Estado inicial do jogo (variáveis locais)
tabuleiro = {}   # dicionário com as peças: {(linha, coluna): (cor, tipo)}
turno = beje_peca
selecionada = None
game_state = EstadoJogo()

# INICIALIZAÇÃO DO TABULEIRO
def inicializar_pecas(tabuleiro):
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

# FUNÇÕES DE DESENHO
def desenhar_tabuleiro():
    interface.fill(castanho)
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if (linha + coluna) % 2 == 1:
                pygame.draw.rect(interface, beje, (coluna * tamanho_quadrados, linha * tamanho_quadrados, tamanho_quadrados, tamanho_quadrados))

def desenhar_pecas(tabuleiro):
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

# FUNÇÕES DE REGRAS E VALIDAÇÃO (todas recebem tabuleiro como parâmetro)
def caminho_livre(origem, destino, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) in tabuleiro:
            return False
        linha_atual += dir_linhas
        coluna_atual += dir_colunas
    return True

def movimentos_validos_rei(origem, destino, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if destino in tabuleiro:
        return False
    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o
    ortogonal = (linha_dif == 0 or coluna_dif == 0)
    diagonal = (abs(linha_dif) == abs(coluna_dif))
    if not (ortogonal or diagonal):
        return False
    return caminho_livre(origem, destino, tabuleiro)

def movimento_valido(origem, destino, cor, tipo_peca, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if destino in tabuleiro:
        return False
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino, tabuleiro)
    linha_dif = linha_d - linha_o
    coluna_dif = abs(coluna_d - coluna_o)
    if coluna_dif == 1:
        if cor == beje_peca:
            return linha_dif == 1
        elif cor == castanho_peca:
            return linha_dif == -1
    return False

def movimento_linear_valido(origem, destino, cor, tipo_peca, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if destino in tabuleiro:
        return False
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino, tabuleiro)
    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o
    if not (linha_dif == 0 or coluna_dif == 0 or abs(linha_dif) == abs(coluna_dif)):
        return False
    if (cor == beje_peca and linha_dif <= 0) or (cor == castanho_peca and linha_dif >= 0):
        return False
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) not in tabuleiro:
            return False
        if tabuleiro[(linha_atual, coluna_atual)][0] != cor:
            return False
        linha_atual += dir_linhas
        coluna_atual += dir_colunas
    return True

def encontrar_peca_saltado(origem, destino, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while 0 <= linha_atual < num_linhas and 0 <= coluna_atual < num_colunas:
        if (linha_atual, coluna_atual) in tabuleiro:
            return (linha_atual, coluna_atual)
        if (linha_atual, coluna_atual) == destino:
            break
        linha_atual += dir_linhas
        coluna_atual += dir_colunas
    return None

def caminho_aterragem_livre(peca_saltada, destino, tabuleiro):
    linha_j, coluna_j = peca_saltada
    linha_d, coluna_d = destino
    linha_dif = linha_d - linha_j
    coluna_dif = coluna_d - coluna_j
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)
    linha_atual, coluna_atual = linha_j + dir_linhas, coluna_j + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) in tabuleiro:
            return False
        linha_atual += dir_linhas
        coluna_atual += dir_colunas
    return True

def captura_valida(origem, destino, cor, tipo_peca, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if destino in tabuleiro:
        return False
    if tipo_peca == REI:
        return captura_valida_rei(origem, destino, cor, tabuleiro)
    linha_dif = abs(linha_d - linha_o)
    coluna_dif = abs(coluna_d - coluna_o)
    if linha_dif == 2 and coluna_dif == 0:
        meio = (linha_o + (linha_d - linha_o) // 2, coluna_o)
    elif coluna_dif == 2 and linha_dif == 0:
        meio = (linha_o, coluna_o + (coluna_d - coluna_o) // 2)
    else:
        return False
    if meio in tabuleiro and tabuleiro[meio][0] != cor:
        return True
    return False

def captura_valida_rei(origem, destino, cor, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if not (linha_o == linha_d or coluna_o == coluna_d):
        return False
    peca_saltada = encontrar_peca_saltado(origem, destino, tabuleiro)
    if peca_saltada and peca_saltada in tabuleiro and tabuleiro[peca_saltada][0] != cor:
        return caminho_aterragem_livre(peca_saltada, destino, tabuleiro)
    return False

def capturas_possiveis(posicao, cor, tipo_peca, tabuleiro):
    linha, coluna = posicao
    capturas = []
    if tipo_peca == NORMAL:
        direcoes = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        for dr, dc in direcoes:
            dest = (linha + dr, coluna + dc)
            if 0 <= dest[0] < num_linhas and 0 <= dest[1] < num_colunas:
                if captura_valida(posicao, dest, cor, tipo_peca, tabuleiro):
                    capturas.append(dest)
    else:
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            for dist in range(2, max(num_linhas, num_colunas)):
                linha_dest = linha + dr * dist
                coluna_dest = coluna + dc * dist
                dest = (linha_dest, coluna_dest)
                if 0 <= linha_dest < num_linhas and 0 <= coluna_dest < num_colunas:
                    if captura_valida(posicao, dest, cor, tipo_peca, tabuleiro):
                        capturas.append(dest)
                else:
                    break
    return capturas

def capturas_obrigatorias(cor, tabuleiro):
    for posicao, (cor_peca, tipo_peca) in tabuleiro.items():
        if cor_peca == cor and capturas_possiveis(posicao, cor_peca, tipo_peca, tabuleiro):
            return True
    return False

def obter_max_capturas(posicao, cor, tipo_peca, tabuleiro, visitado=None, profundidade=0):
    if visitado is None:
        visitado = set()
    visitado = visitado.copy()
    visitado.add(posicao)
    sequencia_max = []
    capturas = capturas_possiveis(posicao, cor, tipo_peca, tabuleiro)
    for captura in capturas:
        if captura in visitado:
            continue
        # Salva o estado atual
        tabuleiro_backup = tabuleiro.copy()
        temp_capturada = None
        if tipo_peca == REI:
            meio = encontrar_peca_saltado(posicao, captura, tabuleiro)
        else:
            meio = ((posicao[0] + captura[0]) // 2, (posicao[1] + captura[1]) // 2)
        if meio in tabuleiro:
            temp_capturada = tabuleiro[meio]
            del tabuleiro[meio]
        tabuleiro[captura] = tabuleiro.pop(posicao)
        nova_cor, nova_tipo = tabuleiro[captura]
        proxima_sequencia = obter_max_capturas(captura, nova_cor, nova_tipo, tabuleiro, visitado, profundidade+1)
        tabuleiro.clear()
        tabuleiro.update(tabuleiro_backup)
        if len(proxima_sequencia) + 1 > len(sequencia_max):
            sequencia_max = [captura] + proxima_sequencia
    return sequencia_max

# FUNÇÃO MODIFICADA: REALIZAR MOVIMENTO (agora encadeia automaticamente capturas)
def realizar_movimento(movimento, tabuleiro):
    origem, destino = movimento
    cor, tipo_peca = tabuleiro[origem]

    
    if captura_valida(origem, destino, cor, tipo_peca, tabuleiro):
        if tipo_peca == REI:
            meio = encontrar_peca_saltado(origem, destino, tabuleiro)
        else:
            meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)
        if meio in tabuleiro:
            del tabuleiro[meio]

        
        tabuleiro[destino] = tabuleiro.pop(origem)
        linha, coluna = destino
        nova_cor, nova_tipo = tabuleiro[destino]
        if nova_tipo == NORMAL and ((linha == 7 and nova_cor == beje_peca) or (linha == 0 and nova_cor == castanho_peca)):
            tabuleiro[destino] = (nova_cor, REI)
        # Encadeia automaticamente se houver mais capturas disponíveis
        if capturas_possiveis(destino, cor, nova_tipo, tabuleiro):
            cadeia = obter_max_capturas(destino, cor, nova_tipo, tabuleiro)
            if cadeia:
                next_dest = cadeia[0]
                realizar_movimento((destino, next_dest), tabuleiro)
    else:
        tabuleiro[destino] = tabuleiro.pop(origem)
        linha, coluna = destino
        if tipo_peca == NORMAL and ((linha == 7 and cor == beje_peca) or (linha == 0 and cor == castanho_peca)):
            tabuleiro[destino] = (cor, REI)

# FUNÇÃO DE CAPTURA (mantida para o turno do jogador)
def realizar_captura(origem, destino, tabuleiro):
    cor, tipo_peca = tabuleiro[origem]
    if tipo_peca == REI:
        meio = encontrar_peca_saltado(origem, destino, tabuleiro)
    else:
        meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)
    if meio and meio in tabuleiro and tabuleiro[meio][0] != cor:
        del tabuleiro[meio]
    tabuleiro[destino] = tabuleiro.pop(origem)
    linha, coluna = destino
    cor_dest, tipo_dest = tabuleiro[destino]
    if tipo_dest == NORMAL and ((linha == 7 and cor_dest == beje_peca) or (linha == 0 and cor_dest == castanho_peca)):
        promover_a_rei(destino, tabuleiro)

def promover_a_rei(posicao, tabuleiro):
    cor, _ = tabuleiro[posicao]
    tabuleiro[posicao] = (cor, REI)

def posicao_rato():
    x, y = pygame.mouse.get_pos()
    return y // tamanho_quadrados, x // tamanho_quadrados

def mostrar_mensagem_vitoria(vencedor):
    interface.fill((201, 173, 149))
    fonte = pygame.font.SysFont('Arial', 50)
    texto = fonte.render(f"Jogador {'Bege' if vencedor == beje_peca else 'Castanho'} venceu!", True, castanho)
    texto_rect = texto.get_rect(center=(largura // 2, altura // 2 - 50))
    interface.blit(texto, texto_rect)
    
    pygame.display.flip()
    pygame.time.delay(3000)
    from menu_principal_final import menu  
    menu()

def verificar_vitoria_tabuleiro(tabuleiro):
    pecas_bege = any(cor == beje_peca for (cor, _) in tabuleiro.values())
    pecas_castanhas = any(cor == castanho_peca for (cor, _) in tabuleiro.values())
    if not pecas_bege:
        return castanho_peca
    if not pecas_castanhas:
        return beje_peca
    tem_movimentos_bege = False
    tem_movimentos_castanhas = False
    for posicao, (cor, tipo_peca) in tabuleiro.items():
        if capturas_possiveis(posicao, cor, tipo_peca, tabuleiro):
            if cor == beje_peca:
                tem_movimentos_bege = True
            else:
                tem_movimentos_castanhas = True
        else:
            direcoes = []
            if tipo_peca == REI:
                direcoes = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
            else:
                direcoes = [(1, 1), (1, -1)] if cor == beje_peca else [(-1, 1), (-1, -1)]
            for dl, dc in direcoes:
                destino = (posicao[0] + dl, posicao[1] + dc)
                if 0 <= destino[0] < num_linhas and 0 <= destino[1] < num_colunas:
                    if destino not in tabuleiro:
                        if cor == beje_peca:
                            tem_movimentos_bege = True
                        else:
                            tem_movimentos_castanhas = True
        if tem_movimentos_bege and tem_movimentos_castanhas:
            break
    if not tem_movimentos_bege:
        return castanho_peca
    if not tem_movimentos_castanhas:
        return beje_peca
    return None

def esta_protegida_dict(tabuleiro, linha, coluna, cor_jogador):
    direcoes = [(-1, -1), (-1, 0), (-1, 1),
                (0, -1),          (0, 1),
                (1, -1),  (1, 0),  (1, 1)]
    protegida = 0
    for d_l, d_c in direcoes:
        l = linha + d_l
        c = coluna + d_c
        if (l, c) in tabuleiro:
            vizinho_cor, _ = tabuleiro[(l, c)]
            if vizinho_cor == cor_jogador:
                protegida += 1
    return protegida >= 2

def avaliar_tabuleiro_dict(tabuleiro, cor_jogador):
    valor = 0
    for posicao, (cor, tipo) in tabuleiro.items():
        linha, coluna = posicao
        bonus = 5 if tipo == REI else 1
        if cor == cor_jogador:
            valor += bonus
        else:
            valor -= bonus
        if 2 <= linha <= 5 and 2 <= coluna <= 5:
            if cor == cor_jogador:
                if esta_protegida_dict(tabuleiro, linha, coluna, cor_jogador):
                    valor += 2
            else:
                if esta_protegida_dict(tabuleiro, linha, coluna, cor):
                    valor -= 2
    return valor

# FUNÇÕES MONTE CARLO
def obter_movimentos_monte_carlo(tabuleiro, cor):
    movimentos = []
    # Se houver movimentos de captura, apenas estes serão permitidos.
    if any(cor_peca == cor and capturas_possiveis(pos, cor_peca, tipo, tabuleiro) 
           for pos, (cor_peca, tipo) in tabuleiro.items()):
        movimentos_capture = []
        global_max = 0
        for posicao, (cor_peca, tipo_peca) in tabuleiro.items():
            if cor_peca == cor:
                cap_moves = capturas_possiveis(posicao, cor_peca, tipo_peca, tabuleiro)
                if cap_moves:
                    cadeia = obter_max_capturas(posicao, cor_peca, tipo_peca, tabuleiro)
                    chain_length = len(cadeia)
                    if chain_length > 0:
                        move = (posicao, cadeia[0])
                        movimentos_capture.append((move, chain_length))
                        if chain_length > global_max:
                            global_max = chain_length
        for move, length in movimentos_capture:
            if length == global_max:
                movimentos.append(move)
    else:
        for posicao, (cor_peca, tipo_peca) in tabuleiro.items():
            if cor_peca == cor:
                for linha in range(num_linhas):
                    for coluna in range(num_colunas):
                        destino = (linha, coluna)
                        if movimento_valido(posicao, destino, cor_peca, tipo_peca, tabuleiro) or movimento_linear_valido(posicao, destino, cor_peca, tipo_peca, tabuleiro):
                            movimentos.append((posicao, destino))
    return movimentos

def simular_jogo_aleatorio(tabuleiro, cor_atual, profundidade):
    vencedor = verificar_vitoria_tabuleiro(tabuleiro)
    if profundidade == 0 or vencedor is not None:
        if vencedor is not None:
            if vencedor == castanho_peca:
                return 100
            elif vencedor == beje_peca:
                return -100
        return avaliar_tabuleiro_dict(tabuleiro, castanho_peca)
    movimentos = obter_movimentos_monte_carlo(tabuleiro, cor_atual)
    if not movimentos:
        return 100 if cor_atual == beje_peca else -100
    movimento_escolhido = random.choice(movimentos)
    realizar_movimento(movimento_escolhido, tabuleiro)
    proxima_cor = beje_peca if cor_atual == castanho_peca else castanho_peca
    return simular_jogo_aleatorio(tabuleiro, proxima_cor, profundidade - 1)

def escolher_movimento_monte_carlo(tabuleiro, cor_jogador, simulacoes=80, profundidade_max=7):
    melhor_movimento = None
    melhor_pontuacao = float('-inf')
    movimentos = obter_movimentos_monte_carlo(tabuleiro, cor_jogador)
    if not movimentos:
        return None
    for movimento in movimentos:
        tabuleiro_copia = tabuleiro.copy()
        realizar_movimento(movimento, tabuleiro_copia)
        pontuacao_total = 0
        proxima_cor = beje_peca if cor_jogador == castanho_peca else castanho_peca
        for _ in range(simulacoes):
            sim_board = tabuleiro_copia.copy()
            pontuacao = simular_jogo_aleatorio(sim_board, proxima_cor, profundidade_max - 1)
            pontuacao_total += pontuacao
        pontuacao_media = pontuacao_total / simulacoes
        if pontuacao_media > melhor_pontuacao:
            melhor_pontuacao = pontuacao_media
            melhor_movimento = movimento
    return melhor_movimento

# INICIALIZAÇÃO
inicializar_pecas(tabuleiro)

# LOOP PRINCIPAL DO JOGO
executando = True
while executando:
    vencedor = verificar_vitoria_tabuleiro(tabuleiro)
    if vencedor is not None:
        mostrar_mensagem_vitoria(vencedor)
        break
    # Turno da IA (peças castanhas)
    if turno == castanho_peca:
        melhor_movimento = escolher_movimento_monte_carlo(tabuleiro, castanho_peca, simulacoes=80, profundidade_max=7)
        if melhor_movimento:
            realizar_movimento(melhor_movimento, tabuleiro)
            origem, destino = melhor_movimento
            linha, coluna = destino
            
            
            turno = beje_peca
        else:
            mostrar_mensagem_vitoria(vencedor)
            break
        continue
    # Turno do jogador (peças beje)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            linha, coluna = posicao_rato()
            if (linha, coluna) in tabuleiro and tabuleiro[(linha, coluna)][0] == turno:
                if game_state.in_capture_sequence and (linha, coluna) != selecionada:
                    continue
                selecionada = (linha, coluna)
                if not game_state.in_capture_sequence:
                    game_state.capture_chain = []
                    game_state.pieces_to_remove = []
            elif selecionada:
                destino = (linha, coluna)
                cor_sel, tipo_sel = tabuleiro[selecionada]
                if capturas_obrigatorias(turno, tabuleiro):
                    max_capturas = obter_max_capturas(selecionada, cor_sel, tipo_sel, tabuleiro)
                    if captura_valida(selecionada, destino, cor_sel, tipo_sel, tabuleiro):
                        if not game_state.in_capture_sequence:
                            game_state.in_capture_sequence = True
                            game_state.capture_chain = [selecionada]
                        realizar_captura(selecionada, destino, tabuleiro)
                        if capturas_possiveis(destino, cor_sel, tipo_sel, tabuleiro):
                            selecionada = destino
                        else:
                            for pos in game_state.pieces_to_remove:
                                if pos in tabuleiro:
                                    del tabuleiro[pos]
                            game_state.in_capture_sequence = False
                            game_state.capture_chain = []
                            game_state.pieces_to_remove = []
                            selecionada = None
                            turno = castanho_peca if turno == beje_peca else beje_peca
                else:
                    if movimento_valido(selecionada, destino, cor_sel, tipo_sel, tabuleiro) or movimento_linear_valido(selecionada, destino, cor_sel, tipo_sel, tabuleiro):
                        tabuleiro[destino] = tabuleiro.pop(selecionada)
                        linha_dest, coluna_dest = destino
                        cor_movida, tipo_movida = tabuleiro[destino]
                        if tipo_movida == NORMAL and ((linha_dest == 7 and cor_movida == beje_peca) or (linha_dest == 0 and cor_movida == castanho_peca)):
                            promover_a_rei(destino, tabuleiro)
                        turno = castanho_peca if turno == beje_peca else beje_peca
                        selecionada = None
    desenhar_tabuleiro()
    desenhar_pecas(tabuleiro)
    pygame.display.flip()

pygame.quit()
