import pygame
import math  # para desenhar a coroa

import sys

# Initialize pygame
pygame.init()

# M odos dificuldade
dificuldade = 'easy'  # Opções: Fácil, médio, difícil

# Tabuleiro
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
laranja = (255, 140, 0)  # Para sublinhar a peça selecionada
light = (8, 243, 243)
rei_beje = (181, 107, 69)  # Para coroa do rei_beje
rei_castanho = (204, 181, 163)  # Para coroa do rei_castanho

# Create tela
interface = pygame.display.set_mode((largura, altura))  # Cria a tela
pygame.display.set_caption("Jogo Dameo")


# Classe para guardar o estado do jogo e sequências de capturas
class EstadoJogo:
    def __init__(self):
        self.capture_chain = []  # Guarda [(captura1), (captura2)]
        self.pieces_to_remove = []  # Peças para remover após sequência
        self.in_capture_sequence = False


# tipos de peças
NORMAL = 0
REI = 1

dicionario_pecas = {}  # Formato: (linha, coluna): (cor, tipo)
turno = beje_peca
selecionada = None
game_state = EstadoJogo()


def inicializar_pecas():
    # Colocar peças no dicionário com as suas posições, cor e tipo
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if linha == 0:
                dicionario_pecas[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 1 and 1 <= coluna < 7:
                dicionario_pecas[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 2 and 2 <= coluna < 6:
                dicionario_pecas[(linha, coluna)] = (beje_peca, NORMAL)
            elif linha == 7:
                dicionario_pecas[(linha, coluna)] = (castanho_peca, NORMAL)
            elif linha == 6 and 1 <= coluna < 7:
                dicionario_pecas[(linha, coluna)] = (castanho_peca, NORMAL)
            elif linha == 5 and 2 <= coluna < 6:
                dicionario_pecas[(linha, coluna)] = (castanho_peca, NORMAL)


# Desenhar tabuleiro
def desenhar_tabuleiro():
    interface.fill(castanho)  # preencher fundo com castanho
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            # Alternar pelas cores
            if (linha + coluna) % 2 == 1:  # beje nos quadrados ímpares
                pygame.draw.rect(interface, beje, (coluna * tamanho_quadrados, linha * tamanho_quadrados, tamanho_quadrados, tamanho_quadrados))


# desenhar peças
def desenhar_pecas():
    raio_pecas = tamanho_quadrados // 3
    for (linha, coluna), (cor, tipo_peca) in dicionario_pecas.items():
        x = coluna * tamanho_quadrados + tamanho_quadrados // 2
        y = linha * tamanho_quadrados + tamanho_quadrados // 2

        if selecionada == (linha, coluna):  # sublinhar a peça selecionada
            pygame.draw.circle(interface, laranja, (x, y), raio_pecas + 5)

        pygame.draw.circle(interface, cor, (x, y), raio_pecas)

        # Desenhar coroa para reis
        if tipo_peca == REI:
            pontos = []
            raio_grande = raio_pecas - 5  # Pontas externas
            raio_pequeno = raio_pecas - 15  # Pontas internas (aumentei a diferença)
            
            for i in range(5):
                # Ângulo para a ponta externa
                angulo = math.pi/2 + i * 2*math.pi/5
                px = x + int(raio_grande * math.cos(angulo))
                py = y - int(raio_grande * math.sin(angulo))
                pontos.append((px, py))
                
                # Ângulo para a ponta interna (meio entre duas pontas externas)
                angulo += math.pi/5  # 36 graus
                px = x + int(raio_pequeno * math.cos(angulo))
                py = y - int(raio_pequeno * math.sin(angulo))
                pontos.append((px, py))
            if (cor == beje_peca):
                pygame.draw.polygon(interface, rei_beje, pontos)
            else:
                pygame.draw.polygon(interface, rei_castanho, pontos)

def verificar_vitoria_tabuleiro(tabuleiro):
    # Verifica se algum jogador não tem peças
    pecas_bege = any(cor == beje_peca for (cor, _) in tabuleiro.values())
    pecas_castanhas = any(cor == castanho_peca for (cor, _) in tabuleiro.values())
    
    if not pecas_bege:
        return castanho_peca
    if not pecas_castanhas:
        return beje_peca
    
    # Verificar movimentos possíveis para cada jogador
    tem_movimentos_bege = False
    tem_movimentos_castanhas = False
    
    for posicao, (cor, tipo_peca) in dicionario_pecas.items():
        # Verificar capturas primeiro (são obrigatórias)
        if capturas_possiveis(posicao, cor, tipo_peca):
            if cor == beje_peca:
                tem_movimentos_bege = True
            else:
                tem_movimentos_castanhas = True
            continue
        
        # Se não houver capturas, verificar movimentos normais
        direcoes = []
        if tipo_peca == REI:
            direcoes = [(1, 1), (1, -1), (-1, 1), (-1, -1)]  # Todas diagonais
        else:
            direcoes = [(1, 1), (1, -1)] if cor == beje_peca else [(-1, 1), (-1, -1)]
        
        for dl, dc in direcoes:
            destino = (posicao[0] + dl, posicao[1] + dc)
            if 0 <= destino[0] < num_linhas and 0 <= destino[1] < num_colunas:
                if destino not in dicionario_pecas:
                    if cor == beje_peca:
                        tem_movimentos_bege = True
                    else:
                        tem_movimentos_castanhas = True
                    break
    
    if not tem_movimentos_bege:
        return castanho_peca
    if not tem_movimentos_castanhas:
        return beje_peca
    
    return None

# promover peça a rei
def promover_a_rei(posicao):
    cor, _ = dicionario_pecas[posicao]
    dicionario_pecas[posicao] = (cor, REI)


# Ver se o movimento é válido
def movimento_valido(origem, destino, cor, tipo_peca):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    if destino in dicionario_pecas:  # Ver se o quadrado de destino está ocupado
        return False

    # Se for um rei usa as regras de movimento do rei
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino)

    linha_dif = linha_d - linha_o
    coluna_dif = abs(coluna_d - coluna_o)

    # Movimento diagonal(1 quadrado)
    if coluna_dif == 1:
        if cor == beje_peca:
            return linha_dif == 1  # Beje desce
        elif cor == castanho_peca:
            return linha_dif == -1  # Castanho sobe

    return False


# Vê se o movimento do rei é válido
def movimentos_validos_rei(origem, destino):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    if destino in dicionario_pecas:  # Ver se o quadrado de destino está ocupado
        return False

    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o

    # Analisa movimento diagonal e ortogonal
    ortogonal = linha_dif == 0 or coluna_dif == 0
    diagonal = abs(linha_dif) == abs(coluna_dif)

    if not (ortogonal or diagonal):
        return False

    # Verfifica se o caminho está livre
    return caminho_livre(origem, destino)


# Ver se o caminho entre origem e destino está livre
def caminho_livre(origem, destino):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o

    # Determinar direção
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)

    # Ver todos os quadrados nessa direção
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return False  # Caminho bloqueado
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def movimento_linear_valido(origem, destino, cor, tipo_peca):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    # Ver se o destino está livre
    if destino in dicionario_pecas:
        return False

    # Reis usam as regras deles
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino)

    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o

    # Vê se o movimento é linear (mesma linha, coluna ou diagonal)
    if not (linha_dif == 0 or coluna_dif == 0 or abs(linha_dif) == abs(coluna_dif)):
        return False

    # Verificar direção correta por cor
    if (cor == beje_peca and linha_dif <= 0) or (cor == castanho_peca and linha_dif >= 0):
        return False

    # Determinar direção
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)

    # Ver se os caminhos estão todos livres
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) not in dicionario_pecas:
            return False  # CAminho não totalmente ocupado
        if dicionario_pecas[(linha_atual, coluna_atual)][0] != cor:
            return False  # Peça do oponente non caminho
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def captura_valida(origem, destino, cor, tipo_peca):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if destino in dicionario_pecas:
        return False

    # se for rei usa a regra dele
    if tipo_peca == REI:
        return captura_valida_rei(origem, destino, cor)

    linha_dif = abs(linha_d - linha_o)
    coluna_dif = abs(coluna_d - coluna_o)
    if linha_dif == 2 and coluna_dif == 0:
        meio = (linha_o + (linha_d - linha_o) // 2, coluna_o)
    elif coluna_dif == 2 and linha_dif == 0:
        meio = (linha_o, coluna_o + (coluna_d - coluna_o) // 2)
    else:
        return False
    if meio in dicionario_pecas and dicionario_pecas[meio][0] != cor:
        return True
    return False


# Verificar se captura do rei é válida (apenas ortogonal, salto longo)
def captura_valida_rei(origem, destino, cor):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    # Reis só podem capturar ortogonalmente (sem capturas diagonais)
    if not (linha_o == linha_d or coluna_o == coluna_d):
        return False

    # Encontrar a peça saltada
    peca_saltada = encontrar_peca_saltado(origem, destino)

    # Vê se há uma peça saltada e se é do adversário
    if peca_saltada and peca_saltada in dicionario_pecas and dicionario_pecas[peca_saltada][0] != cor:
        # Vê se o local de destino está livre
        return caminho_aterragem_livre(peca_saltada, destino)

    return False


# Find the first piece in the path from origem to destino
def encontrar_peca_saltado(origem, destino):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino

    linha_dif = linha_d - linha_o
    coluna_dif = coluna_d - coluna_o

    # Determinar direção
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)

    # Vê todos os quadrados no caminho
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while 0 <= linha_atual < num_linhas and 0 <= coluna_atual < num_colunas:
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return (linha_atual, coluna_atual)  # Encontrou uma peça
        if (linha_atual, coluna_atual) == destino:
            break  # Chegou ao destino sem encontrar uma peça
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return None


# ve se o local de aterragem está livre depois de saltar uma peça
def caminho_aterragem_livre(peca_saltada, destino):
    linha_j, coluna_j = peca_saltada
    linha_d, coluna_d = destino

    linha_dif = linha_d - linha_j
    coluna_dif = coluna_d - coluna_j

    # Determinar direção
    dir_linhas = 0 if linha_dif == 0 else (1 if linha_dif > 0 else -1)
    dir_colunas = 0 if coluna_dif == 0 else (1 if coluna_dif > 0 else -1)

    # Vê todos os quadrados no caminho
    linha_atual, coluna_atual = linha_j + dir_linhas, coluna_j + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return False  # CAminho bloqueado
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def capturas_possiveis(posicao, cor, tipo_peca):
    linha, coluna = posicao
    capturas = []

    if tipo_peca == NORMAL:
        # peças normais capturam ortogonalmente
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        for dr, dc in directions:
            dest = (linha + dr, coluna + dc)
            if 0 <= dest[0] < num_linhas and 0 <= dest[1] < num_colunas:
                if captura_valida(posicao, dest, cor, tipo_peca):
                    capturas.append(dest)
    else:  # REI
        # reis capturam ortogonalmente, mas com saltos grandes
        for direcao in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            dr, dc = direcao
            #Encontra todos os locais de aterragem possíveis
            for distancia in range(2, max(num_linhas, num_colunas)):
                linha_destino = linha + dr * distancia
                coluna_destino = coluna + dc * distancia
                dest = (linha_destino, coluna_destino)
                if 0 <= linha_destino < num_linhas and 0 <= coluna_destino < num_colunas:
                    if captura_valida(posicao, dest, cor, tipo_peca):
                        capturas.append(dest)
                else:
                    break 

    return capturas


def capturas_obrigatorias(cor):
    for posicao, (cor_peca, tipo_peca) in dicionario_pecas.items():
        if cor_peca == cor and capturas_possiveis(posicao, cor, tipo_peca):
            return True
    return False


# maximo de sequencias de capturas
def obter_max_capturas(posicao, cor, tipo_peca, visitado=None, profundidade=0):
    if visitado is None:
        visitado = set()

    # faz uma copia para evitar mudar o original
    visitado = visitado.copy()
    visitado.add(posicao)

    # Estuda todas as capturas possíveis
    capturas = capturas_possiveis(posicao, cor, tipo_peca)

    # Se não houverem capturas possíveis
    if not capturas:
        return []

    sequencia_max = []

    # TEnta todas e encontra a combinação mais longa
    for captura in capturas:
        # ignoramos se já tivermos passado por ali
        if captura in visitado:
            continue

        # encontra a peça capturada
        if tipo_peca == REI:
            capturada = encontrar_peca_saltado(posicao, captura)
        else:
            capturada = ((posicao[0] + captura[0]) // 2, (posicao[1] + captura[1]) // 2)

        # Remove temporariamente a peça
        temp_capturada = None
        if capturada in dicionario_pecas:
            temp_capturada = dicionario_pecas.pop(capturada)
        temp_position = dicionario_pecas.pop(posicao)
        dicionario_pecas[captura] = temp_position

        # recursivamente enconra a melhor sequencia
        proxima_sequencia = obter_max_capturas(captura, cor, tipo_peca, visitado, profundidade + 1)

        # volta a meter o tabuleiro
        dicionario_pecas[posicao] = dicionario_pecas.pop(captura)
        if temp_capturada:
            dicionario_pecas[capturada] = temp_capturada

        # se a sequência for maior, atualizamos
        if len(proxima_sequencia) + 1 > len(sequencia_max):
            sequencia_max = [captura] + proxima_sequencia

    return sequencia_max


def realizar_captura(origem, destino):
    # cor e tipo da peça que foi capturada
    cor, tipo_peca = dicionario_pecas[origem]

    # Encontrar a peça capturada
    if tipo_peca == REI:
        meio = encontrar_peca_saltado(origem, destino)
    else:
        meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)

    # verificar se temos uma captura valida
    if meio and meio in dicionario_pecas and dicionario_pecas[meio][0] != cor:
        # remover a peça de imediato
        del dicionario_pecas[meio]

    # Mover a peça
    dicionario_pecas[destino] = dicionario_pecas.pop(origem)

    # vê se a peça foi promovida
    linha, coluna = destino
    cor, tipo_peca = dicionario_pecas[destino]
    if tipo_peca == NORMAL and ((linha == 7 and cor == beje_peca) or (linha == 0 and cor == castanho_peca)):
        promover_a_rei(destino)


def posicao_rato():
    x, y = pygame.mouse.get_pos()
    linha = y // tamanho_quadrados
    coluna = x // tamanho_quadrados
    return linha, coluna

def mostrar_mensagem_vitoria(vencedor):
    interface.fill((201, 173, 149))  # Limpa a tela
    
    # Texto da vitória
    fonte = pygame.font.SysFont('Arial', 50)
    texto = fonte.render(f"Jogador {'Bege' if vencedor == beje_peca else 'Castanho'} venceu!", True, castanho)
    retangulo = texto.get_rect(center=(largura//2, altura//2 - 50))
    interface.blit(texto, retangulo)
    
    
    pygame.display.flip()  # Atualiza a tela
    
    
    pygame.time.delay(3000)
    from menu_principal_final import menu  
    menu()


def movimentos_ordenados(tabuleiro):
    # Gerar e priorizar movimentos com base no estado atual do tabuleiro
    movimentos = []
    for posicao, (cor, tipo_peca) in tabuleiro.items():
        if cor == turno:
            # Verificar primeiro capturas (são obrigatórias)
            capturas = capturas_possiveis(posicao, cor, tipo_peca)
            if capturas:
                movimentos.extend([(posicao, dest) for dest in capturas])
            else:
                # Adicionar movimentos NORMAIS
                for linha in range(num_linhas):
                    for coluna in range(num_colunas):
                        if movimento_valido(posicao, (linha, coluna), cor, tipo_peca) or movimento_linear_valido(posicao, (linha, coluna), cor, tipo_peca):
                            movimentos.append((posicao, (linha, coluna)))

    # Priorizar movimentos de captura
    movimentos.sort(key=lambda x: 0 if capturas_possiveis(x[0], turno, tabuleiro[x[0]][1]) else 1)
    return movimentos


def realizar_movimento(movimento, dicionario_tabuleiro):
    origem, destino = movimento
    cor, tipo_peca = dicionario_tabuleiro[origem]

    if captura_valida(origem, destino, cor, tipo_peca):
        # Lidar com captura
        if tipo_peca == REI:
            meio = encontrar_peca_saltado(origem, destino)
        else:
            meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)

        # Remover peça capturada
        if meio in dicionario_tabuleiro:
            del dicionario_tabuleiro[meio]

        # Mover peça
        dicionario_tabuleiro[destino] = dicionario_tabuleiro.pop(origem)

        # Verificar promoção
        linha, coluna = destino
        if tipo_peca == NORMAL and ((linha == 7 and cor == beje_peca) or (linha == 0 and cor == castanho_peca)):
            dicionario_tabuleiro[destino] = (cor, REI)
    else:
        # Movimento NORMAL
        dicionario_tabuleiro[destino] = dicionario_tabuleiro.pop(origem)

        # Verificar promoção
        linha, coluna = destino
        if tipo_peca == NORMAL and ((linha == 7 and cor == beje_peca) or (linha == 0 and cor == castanho_peca)):
            dicionario_tabuleiro[destino] = (cor, REI)


def esta_protegida_dict(tabuleiro, linha, coluna, cor_jogador):
    #Verifica se a peça na posição (linha, coluna) está protegida por pelo menos 4 peças aliadas.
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
    return protegida >= 2  # Considera protegida se houver pelo menos 4 peças aliadas adjacentes


def avaliar_tabuleiro_dict(tabuleiro, cor_jogador):
    valor = 0
    
    for posicao, (cor, tipo) in tabuleiro.items():
        linha,coluna = posicao
        bonus = 5 if tipo == REI else 1  # Rei tem valor maior
        if cor == cor_jogador:
            valor += bonus
        else:
            valor -= bonus

            # Heurística adicional: peças protegidas no centro
            if 2 <= linha <= 5 and 2 <= coluna <= 5:
                if cor == cor_jogador:
                    if esta_protegida_dict(tabuleiro, linha, coluna, cor_jogador):
                        valor += 2  # bônus por proteção
                else:
                    if esta_protegida_dict(tabuleiro, linha, coluna, cor):
                        valor -= 2  # penaliza peças protegidas do inimigo
    return valor



def minimax(tabuleiro, profundidade, alpha, beta, jogador_maximizador, cor_jogador):
    vencedor = verificar_vitoria_tabuleiro(tabuleiro)  # Função que deve operar sobre o dicionário
    if profundidade == 0 or vencedor is not None:
        return avaliar_tabuleiro_dict(tabuleiro, cor_jogador)
    
    if jogador_maximizador:
        valor = float('-inf')
        movimentos = movimentos_ordenados(tabuleiro)
        for movimento in movimentos:
            copia_tabuleiro = tabuleiro.copy()
            realizar_movimento(movimento, copia_tabuleiro)
            valor = max(valor, minimax(copia_tabuleiro, profundidade - 1, alpha, beta, False, cor_jogador))
            alpha = max(alpha, valor)
            if alpha >= beta:
                break
        return valor
    else:
        valor = float('inf')
        movimentos = movimentos_ordenados(tabuleiro)
        for movimento in movimentos:
            copia_tabuleiro = tabuleiro.copy()
            realizar_movimento(movimento, copia_tabuleiro)
            valor = min(valor, minimax(copia_tabuleiro, profundidade - 1, alpha, beta, True, cor_jogador))
            beta = min(beta, valor)
            if beta <= alpha:
                break
        return valor



def obter_melhor_movimento(tabuleiro, profundidade, cor_jogador):
    melhor_movimento = None
    melhor_valor = float('-inf')
    alpha = float('-inf')
    beta = float('inf')
    
    movimentos = movimentos_ordenados(tabuleiro)
    if not movimentos:
        return None
    
    for movimento in movimentos:
        copia_tabuleiro = tabuleiro.copy()
        realizar_movimento(movimento, copia_tabuleiro)
        valor = minimax(copia_tabuleiro, profundidade - 1, alpha, beta, False, cor_jogador)
        if valor > melhor_valor:
            melhor_valor = valor
            melhor_movimento = movimento
        alpha = max(alpha, melhor_valor)
    
    return melhor_movimento


# Inicializar peças
inicializar_pecas()

def inicializar_jogo():
    global selecionada, turno, dicionario_pecas, game_state, executador
    
    # Reiniciar variáveis
    executador = True
    selecionada = None
    turno = beje_peca
    dicionario_pecas = {}
    game_state = EstadoJogo()
    
    # Inicializar peças
    inicializar_pecas()

    # Ciclo principal
    while executador:
        # Verifica se há um vencedor a cada iteração
        vencedor = verificar_vitoria_tabuleiro(dicionario_pecas)
        if vencedor is not None:
            mostrar_mensagem_vitoria(vencedor)
            break  # Encerra o loop se houver vencedor

        # Resto da lógica (turno da IA, turno do jogador, etc.)
        if turno == castanho_peca and dificuldade != 'none':
            if dificuldade == 'easy':
                profundidade = 3

            melhor_movimento = obter_melhor_movimento(dicionario_pecas, profundidade, castanho_peca)
            if melhor_movimento:
                origem, destino = melhor_movimento
                realizar_movimento(melhor_movimento, dicionario_pecas)
                linha, coluna = destino
                cor, tipo_peca = dicionario_pecas[destino]
                if tipo_peca == NORMAL and ((linha == 7 and cor == beje_peca) or (linha == 0 and cor == castanho_peca)):
                    dicionario_pecas[destino] = (cor, REI)
                turno = beje_peca
            else:
                mostrar_mensagem_vitoria(vencedor)
                break
            continue

        # Processamento dos eventos do jogador
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                executador = False
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                linha, coluna = posicao_rato()
                if (linha, coluna) in dicionario_pecas and dicionario_pecas[(linha, coluna)][0] == turno:
                    if game_state.in_capture_sequence and (linha, coluna) != selecionada:
                        continue
                    selecionada = (linha, coluna)
                    if not game_state.in_capture_sequence:
                        game_state.capture_chain = []
                        game_state.pieces_to_remove = []
                elif selecionada:
                    destino = (linha, coluna)
                    cor, tipo_peca = dicionario_pecas[selecionada]
                    if capturas_obrigatorias(turno):
                        max_captures = obter_max_capturas(selecionada, cor, tipo_peca)
                        if captura_valida(selecionada, destino, cor, tipo_peca):
                            if not game_state.in_capture_sequence:
                                game_state.in_capture_sequence = True
                                game_state.capture_chain = [selecionada]
                            realizar_captura(selecionada, destino)
                            if capturas_possiveis(destino, cor, tipo_peca):
                                selecionada = destino
                            else:
                                for peca_pos in game_state.pieces_to_remove:
                                    if peca_pos in dicionario_pecas:
                                        del dicionario_pecas[peca_pos]
                                game_state.in_capture_sequence = False
                                game_state.capture_chain = []
                                game_state.pieces_to_remove = []
                                selecionada = None
                                turno = castanho_peca if turno == beje_peca else beje_peca
                    else:
                        if movimento_valido(selecionada, destino, cor, tipo_peca) or movimento_linear_valido(selecionada, destino, cor, tipo_peca):
                            dicionario_pecas[destino] = dicionario_pecas.pop(selecionada)
                            linha_destino, coluna_destino = destino
                            cor, tipo_peca = dicionario_pecas[destino]
                            if tipo_peca == NORMAL and ((linha_destino == 7 and cor == beje_peca) or (linha_destino == 0 and cor == castanho_peca)):
                                promover_a_rei(destino)
                            turno = castanho_peca if turno == beje_peca else beje_peca
                            selecionada = None

        desenhar_tabuleiro()
        desenhar_pecas()
        pygame.display.flip()

    pygame.quit()



