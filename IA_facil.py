from copy import deepcopy
import random
import math

REI = 1
NORMAL = 0
beje_peca = (253, 232, 218)
castanho_peca = (74, 40, 18)

# ============================ FUNÇÕES DE AVALIAÇÃO ============================
def avaliar_tabuleiro_dict(tabuleiro, cor_jogador):
    valor = 0
    for posicao, (cor, tipo) in tabuleiro.items():
        linha, coluna = posicao
        
        if 2 <= linha <= 5 and 2 <= coluna <= 5:
            if cor == cor_jogador:
                if esta_protegida_dict(tabuleiro, linha, coluna, cor_jogador):
                    valor += 2
            else:
                if esta_protegida_dict(tabuleiro, linha, coluna, cor):
                    valor -= 2
    return valor

def esta_protegida_dict(tabuleiro, linha, coluna, cor):
    direcoes = [(-1,0), (1,0), (0,-1), (0,1)]
    for dl, dc in direcoes:
        vizinho = (linha + dl, coluna + dc)
        if vizinho in tabuleiro and tabuleiro[vizinho][0] == cor:
            return True
    return False

# ============================ CAPTURAS ============================
def encontrar_peca_saltada(origem, destino, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    dir_linha = 0 if linha_d == linha_o else (1 if linha_d > linha_o else -1)
    dir_coluna = 0 if coluna_d == coluna_o else (1 if coluna_d > coluna_o else -1)
    linha, coluna = linha_o + dir_linha, coluna_o + dir_coluna
    encontrou = None
    while (linha, coluna) != destino:
        if (linha, coluna) in tabuleiro:
            if encontrou is None:
                encontrou = (linha, coluna)
            else:
                return None
        linha += dir_linha
        coluna += dir_coluna
    return encontrou

def caminho_aterragem_livre(peca_saltada, destino, tabuleiro):
    linha_s, coluna_s = peca_saltada
    linha_d, coluna_d = destino
    dir_linha = 0 if linha_d == linha_s else (1 if linha_d > linha_s else -1)
    dir_coluna = 0 if coluna_d == coluna_s else (1 if coluna_d > coluna_s else -1)
    linha, coluna = linha_s + dir_linha, coluna_s + dir_coluna
    while (linha, coluna) != (linha_d, coluna_d):
        if (linha, coluna) in tabuleiro:
            return False
        linha += dir_linha
        coluna += dir_coluna
    return True

def captura_valida(origem, destino, cor, tipo_peca, tabuleiro):
    if destino in tabuleiro:
        return False
    if tipo_peca == REI:
        if not (origem[0] == destino[0] or origem[1] == destino[1]):
            return False
        meio = encontrar_peca_saltada(origem, destino, tabuleiro)
        return meio and meio in tabuleiro and tabuleiro[meio][0] != cor and caminho_aterragem_livre(meio, destino, tabuleiro)
    else:
        linha_o, coluna_o = origem
        linha_d, coluna_d = destino
        if (abs(linha_o - linha_d) == 2 and coluna_o == coluna_d) or (abs(coluna_o - coluna_d) == 2 and linha_o == linha_d):
            meio = ((linha_o + linha_d) // 2, (coluna_o + coluna_d) // 2)
            return meio in tabuleiro and tabuleiro[meio][0] != cor
        return False

def capturas_possiveis(tabuleiro, origem, cor, tipo):
    linha, coluna = origem
    capturas = []
    if tipo == NORMAL:
        for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            destino = (linha + dr, coluna + dc)
            if 0 <= destino[0] < 8 and 0 <= destino[1] < 8:
                if captura_valida(origem, destino, cor, tipo, tabuleiro):
                    meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)
                    capturas.append((origem, meio, destino))
    else:
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            for dist in range(2, 8):
                destino = (linha + dr * dist, coluna + dc * dist)
                if 0 <= destino[0] < 8 and 0 <= destino[1] < 8:
                    if captura_valida(origem, destino, cor, tipo, tabuleiro):
                        meio = encontrar_peca_saltada(origem, destino, tabuleiro)
                        if meio:
                            capturas.append((origem, meio, destino))
                else:
                    break
    return capturas

def obter_max_capturas(tabuleiro, origem, cor, tipo, visitadas=None):
    if visitadas is None:
        visitadas = set()

    capturas = capturas_possiveis(tabuleiro, origem, cor, tipo)
    if not capturas:
        return []

    melhor_seq = []
    for origem, meio, destino in capturas:
        if (origem, destino) in visitadas:
            continue

        novo_tab = deepcopy(tabuleiro)
        novo_tab[destino] = novo_tab.pop(origem)
        if meio in novo_tab:
            del novo_tab[meio]

        nova_visitadas = visitadas.copy()
        nova_visitadas.add((origem, destino))
        _, tipo_atual = novo_tab[destino]
        restante = obter_max_capturas(novo_tab, destino, cor, tipo_atual, nova_visitadas)
        seq = [(origem, meio, destino)] + restante

        if len(seq) > len(melhor_seq):
            melhor_seq = seq

    return melhor_seq

def gerar_todas_capturas(tabuleiro, cor):
    todas = []
    for origem, (c, tipo) in tabuleiro.items():
        if c != cor:
            continue
        seq = obter_max_capturas(tabuleiro, origem, c, tipo)
        if seq:
            todas.append(seq)
    if todas:
        max_len = max(len(seq) for seq in todas)
        todas = [seq for seq in todas if len(seq) == max_len]
    return todas

# ============================ MOVIMENTOS ============================
def caminho_livre(origem, destino, tabuleiro):
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    dir_linhas = 0 if linha_d == linha_o else (1 if linha_d > linha_o else -1)
    dir_colunas = 0 if coluna_d == coluna_o else (1 if coluna_d > coluna_o else -1)
    linha_atual, coluna_atual = linha_o + dir_linhas, coluna_o + dir_colunas
    while (linha_atual, coluna_atual) != (linha_d, coluna_d):
        if (linha_atual, coluna_atual) in tabuleiro:
            return False
        linha_atual += dir_linhas
        coluna_atual += dir_colunas
    return True

def movimentos_validos_rei(origem, destino, tabuleiro):
    if destino in tabuleiro:
        return False
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    ortogonal = linha_d == linha_o or coluna_d == coluna_o
    if not ortogonal:
        return False
    return caminho_livre(origem, destino, tabuleiro)

def movimento_valido(origem, destino, cor, tipo, tabuleiro):
    if destino in tabuleiro:
        return False
    linha_o, coluna_o = origem
    linha_d, coluna_d = destino
    if tipo == REI:
        return movimentos_validos_rei(origem, destino, tabuleiro)
    linha_dif = linha_d - linha_o
    coluna_dif = abs(coluna_d - coluna_o)
    if coluna_dif == 1:
        if cor == beje_peca:
            return linha_dif == 1
        elif cor == castanho_peca:
            return linha_dif == -1
    return False

def gerar_movimentos(tabuleiro, cor):
    movimentos = []
    for origem, (c, tipo) in tabuleiro.items():
        if c != cor:
            continue
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                destino = (origem[0] + dr, origem[1] + dc)
                if 0 <= destino[0] < 8 and 0 <= destino[1] < 8:
                    if movimento_valido(origem, destino, c, tipo, tabuleiro):
                        movimentos.append((origem, destino))
    return movimentos

# ============================ MINIMAX ============================
def aplicar_captura(tabuleiro, cadeia):
    novo_tab = deepcopy(tabuleiro)
    for origem, meio, destino in cadeia:
        novo_tab[destino] = novo_tab.pop(origem)
        if meio in novo_tab:
            del novo_tab[meio]
        origem = destino
    return novo_tab

def minimax(tabuleiro, profundidade, maximizando, cor_jogador):
    if profundidade == 0:
        return avaliar_tabuleiro_dict(tabuleiro, cor_jogador), None

    cor_atual = cor_jogador if maximizando else (castanho_peca if cor_jogador == beje_peca else beje_peca)
    capturas = gerar_todas_capturas(tabuleiro, cor_atual)

    if capturas:
        melhor_valor = -math.inf if maximizando else math.inf
        melhor_seq = None
        for cadeia in capturas:
            novo_tab = aplicar_captura(tabuleiro, cadeia)
            val, _ = minimax(novo_tab, profundidade - 1, not maximizando, cor_jogador)
            if (maximizando and val > melhor_valor) or (not maximizando and val < melhor_valor):
                melhor_valor = val
                melhor_seq = cadeia
        return melhor_valor, melhor_seq
    else:
        movimentos = gerar_movimentos(tabuleiro, cor_atual)
        if not movimentos:
            return avaliar_tabuleiro_dict(tabuleiro, cor_jogador), None
        melhor_valor = -math.inf if maximizando else math.inf
        melhor_mov = None
        for mov in movimentos:
            novo_tab = deepcopy(tabuleiro)
            origem, destino = mov
            novo_tab[destino] = novo_tab.pop(origem)
            val, _ = minimax(novo_tab, profundidade - 1, not maximizando, cor_jogador)
            if (maximizando and val > melhor_valor) or (not maximizando and val < melhor_valor):
                melhor_valor = val
                melhor_mov = mov
        return melhor_valor, melhor_mov

# ============================ ESCOLHER MOVIMENTO ============================
def escolher_movimento_facil(tabuleiro, profundidade, cor):
    _, movimento = minimax(tabuleiro, 2, True, cor)
    if movimento is None:
        movimentos = gerar_movimentos(tabuleiro, cor)
        if movimentos:
            return random.choice(movimentos)
        else:
            # Sem movimentos possíveis
            return ((-1, -1), (-1, -1))  # Indicador inválido
    return movimento
