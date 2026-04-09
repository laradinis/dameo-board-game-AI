from copy import deepcopy
import random
import math

REI = 1
NORMAL = 0
beje_peca = (253, 232, 218)
castanho_peca = (74, 40, 18)

def avaliar_tabuleiro_dict(tabuleiro, cor_jogador):
    valor = 0
    adversario = castanho_peca if cor_jogador == beje_peca else beje_peca
    
    for posicao, (cor, tipo) in tabuleiro.items():
        linha, coluna = posicao
        
        # Pontuação base
        if tipo == REI:
            bonus = 20  # Aumenta significativamente valor dos Reis
        else:
            bonus = 5  # Valor superior para peças normais (antes era muito baixo)
        
        # Incentivo extra para o centro (controlo estratégico)
        if 2 <= linha <= 5 and 2 <= coluna <= 5:
            bonus += 3
            
        # Adicionar pontos por peças protegidas
        if esta_protegida_dict(tabuleiro, linha, coluna, cor):
            bonus += 4  # Mais proteção = mais difícil perder a peça
        
        # Penalidade por peças isoladas e vulneráveis
        if peca_vulneravel(tabuleiro, linha, coluna, cor):
            bonus -= 6  # Peças isoladas ficam vulneráveis e são penalizadas
        
        if cor == cor_jogador:
            valor += bonus
        else:
            valor -= bonus

    # Avaliação adicional das capturas máximas disponíveis
    capturas_jogador = contar_capturas_disponiveis(tabuleiro, cor_jogador)
    capturas_adversario = contar_capturas_disponiveis(tabuleiro, adversario)
    
    valor += 10 * capturas_jogador  # grande incentivo para capturas futuras
    valor -= 8 * capturas_adversario  # penalizar se adversário puder capturar muito
    
    # Avaliação vantagem numérica final
    num_jogador = sum(1 for peca in tabuleiro.values() if peca[0] == cor_jogador)
    num_adversario = sum(1 for peca in tabuleiro.values() if peca[0] == adversario)
    valor += (num_jogador - num_adversario) * 3  
    
    return valor

def peca_vulneravel(tabuleiro, linha, coluna, cor):
    direcoes = [(-1,0), (1,0), (0,-1), (0,1)]
    aliados = 0
    inimigos = 0
    
    for dl, dc in direcoes:
        pos = (linha + dl, coluna + dc)
        if pos in tabuleiro:
            if tabuleiro[pos][0] == cor:
                aliados += 1
            else:
                inimigos += 1
    
    # Vulnerável se tiver menos aliados e mais inimigos perto
    return inimigos > aliados


def contar_capturas_disponiveis(tabuleiro, cor):
    total_capturas = 0
    for pos, (cor_peca, tipo) in tabuleiro.items():
        if cor_peca == cor:
            capturas = obter_max_capturas(tabuleiro, pos, cor_peca, tipo)
            total_capturas += len(capturas)
    return total_capturas



def esta_protegida_dict(tabuleiro, linha, coluna, cor):
    direcoes = [(-1,0), (1,0), (0,-1), (0,1)]
    for dl, dc in direcoes:
        vizinho = (linha + dl, coluna + dc)
        if vizinho in tabuleiro and tabuleiro[vizinho][0] == cor:
            return True
    return False

def caminho_livre(origem, destino, tabuleiro):
    l1, c1 = origem
    l2, c2 = destino
    dl = 0 if l1 == l2 else (1 if l2 > l1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    l, c = l1 + dl, c1 + dc
    while (l, c) != (l2, c2):
        if (l, c) in tabuleiro:
            return False
        l += dl
        c += dc
    return True

def movimentos_validos_rei(origem, destino, tabuleiro):
    if destino in tabuleiro:
        return False
    l1, c1 = origem
    l2, c2 = destino
    if l1 != l2 and c1 != c2:
        return False
    return caminho_livre(origem, destino, tabuleiro)

def movimento_valido(origem, destino, cor, tipo, tabuleiro):
    if destino in tabuleiro:
        return False
    if tipo == REI:
        return movimentos_validos_rei(origem, destino, tabuleiro)
    l1, c1 = origem
    l2, c2 = destino
    if abs(c2 - c1) == 1:
        return (l2 - l1 == 1) if cor == beje_peca else (l2 - l1 == -1)
    return False

def encontrar_peca_saltada(origem, destino, tabuleiro):
    l1, c1 = origem
    l2, c2 = destino
    dl = 0 if l1 == l2 else (1 if l2 > l1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    l, c = l1 + dl, c1 + dc
    encontrou = None
    while (l, c) != (l2, c2):
        if (l, c) in tabuleiro:
            if encontrou is None:
                encontrou = (l, c)
            else:
                return None
        l += dl
        c += dc
    return encontrou

def caminho_aterragem_livre(meio, destino, tabuleiro):
    l1, c1 = meio
    l2, c2 = destino
    dl = 0 if l1 == l2 else (1 if l2 > l1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    l, c = l1 + dl, c1 + dc
    while (l, c) != (l2, c2):
        if (l, c) in tabuleiro:
            return False
        l += dl
        c += dc
    return True

def captura_valida(origem, destino, cor, tipo, tabuleiro):
    if destino in tabuleiro:
        return False
    if tipo == REI:
        if not (origem[0] == destino[0] or origem[1] == destino[1]):
            return False
        meio = encontrar_peca_saltada(origem, destino, tabuleiro)
        return meio and tabuleiro[meio][0] != cor and caminho_aterragem_livre(meio, destino, tabuleiro)
    l1, c1 = origem
    l2, c2 = destino
    if abs(l2 - l1) == 2 and c1 == c2:
        meio = (l1 + (l2 - l1) // 2, c1)
    elif abs(c2 - c1) == 2 and l1 == l2:
        meio = (l1, c1 + (c2 - c1) // 2)
    else:
        return False
    return meio in tabuleiro and tabuleiro[meio][0] != cor

def capturas_possiveis(tabuleiro, origem, cor, tipo):
    l, c = origem
    capturas = []
    if tipo == NORMAL:
        for dl, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            destino = (l + dl, c + dc)
            if 0 <= destino[0] < 8 and 0 <= destino[1] < 8:
                if captura_valida(origem, destino, cor, tipo, tabuleiro):
                    capturas.append(destino)
    else:
        for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
            for dist in range(2, 8):
                destino = (l + dr*dist, c + dc*dist)
                if 0 <= destino[0] < 8 and 0 <= destino[1] < 8:
                    if captura_valida(origem, destino, cor, tipo, tabuleiro):
                        capturas.append(destino)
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
    for destino in capturas:
        if (origem, destino) in visitadas:
            continue
        novo_tab = deepcopy(tabuleiro)
        meio = encontrar_peca_saltada(origem, destino, novo_tab) if tipo == REI else ((origem[0]+destino[0])//2, (origem[1]+destino[1])//2)
        if meio in novo_tab:
            del novo_tab[meio]
        novo_tab[destino] = novo_tab.pop(origem)
        nova_visitadas = visitadas.copy()
        nova_visitadas.add((origem, destino))
        _, novo_tipo = novo_tab[destino]
        subseq = obter_max_capturas(novo_tab, destino, cor, novo_tipo, nova_visitadas)
        seq = [(origem, meio, destino)] + subseq
        if len(seq) > len(melhor_seq):
            melhor_seq = seq
    return melhor_seq

def obter_movimentos_monte_carlo(tabuleiro, cor):
    movimentos = []
    capturas = any(cor_peca == cor and capturas_possiveis(tabuleiro, pos, cor_peca, tipo)
                   for pos, (cor_peca, tipo) in tabuleiro.items())
    if capturas:
        movimentos_capture = []
        max_len = 0
        for pos, (cor_peca, tipo) in tabuleiro.items():
            if cor_peca == cor:
                cadeia = obter_max_capturas(tabuleiro, pos, cor_peca, tipo)
                if cadeia:
                    movimentos_capture.append((cadeia, len(cadeia)))
                    max_len = max(max_len, len(cadeia))
        movimentos = [cadeia for cadeia, l in movimentos_capture if l == max_len]
    else:
        for pos, (cor_peca, tipo) in tabuleiro.items():
            if cor_peca == cor:
                for l in range(8):
                    for c in range(8):
                        dest = (l, c)
                        if movimento_valido(pos, dest, cor_peca, tipo, tabuleiro):
                            movimentos.append([(pos, None, dest)])
    return movimentos

def aplicar_movimento(tabuleiro, cadeia):
    novo_tab = deepcopy(tabuleiro)
    for origem, meio, destino in cadeia:
        novo_tab[destino] = novo_tab.pop(origem)
        if meio and meio in novo_tab:
            del novo_tab[meio]
    return novo_tab

def simular_jogo_heuristica(tabuleiro, cor, profundidade):
    if profundidade == 0:
        return avaliar_tabuleiro_dict(tabuleiro, castanho_peca)

    movimentos = obter_movimentos_monte_carlo(tabuleiro, cor)
    if not movimentos:
        return -100 if cor == beje_peca else 100

    melhor_val = float('-inf') if cor == castanho_peca else float('inf')
    melhor_movimento = None

    # Avaliação dos movimentos com heurística
    for cadeia in movimentos:
        novo_tabuleiro = aplicar_movimento(tabuleiro, cadeia)
        valor = avaliar_tabuleiro_dict(novo_tabuleiro, cor)

        if cor == castanho_peca and valor > melhor_val:
            melhor_val = valor
            melhor_movimento = cadeia
        elif cor == beje_peca and valor < melhor_val:
            melhor_val = valor
            melhor_movimento = cadeia

    # Aplica o melhor movimento e continua a simulação
    tabuleiro_apos_movimento = aplicar_movimento(tabuleiro, melhor_movimento)
    proxima_cor = beje_peca if cor == castanho_peca else castanho_peca

    return simular_jogo_heuristica(tabuleiro_apos_movimento, proxima_cor, profundidade - 1)


    


def escolher_movimento_dificil(tabuleiro, cor_jogador, simulacoes, profundidade_max):
    melhor_mov = None
    melhor_val = float('-inf')
    movimentos = obter_movimentos_monte_carlo(tabuleiro, cor_jogador)
    if not movimentos:
        return ((-1, -1), (-1, -1))
    for cadeia in movimentos:
        tab_copy = aplicar_movimento(tabuleiro, cadeia)
        soma = 0
        proxima = beje_peca if cor_jogador == castanho_peca else castanho_peca
        for _ in range(simulacoes):
            sim_tab = deepcopy(tab_copy)
            soma += simular_jogo_heuristica(sim_tab, proxima, profundidade_max - 1)
        media = soma / simulacoes
        if media > melhor_val:
            melhor_val = media
            melhor_mov = cadeia
    return melhor_mov

def escolher_movimento_dificil_wrapper(tabuleiro, cor_jogador):
    return escolher_movimento_dificil(tabuleiro, cor_jogador, simulacoes=200, profundidade_max=4)
