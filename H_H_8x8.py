import pygame  # importar pygame
import math  # para desenhar a coroa
import sys   #para funcionalidades do sistema

# Inicializar pygame
pygame.init()

# Tabuleiro
tamanho_quadrados = 105
num_linhas = 8
num_colunas = 8
largura = altura = tamanho_quadrados * num_colunas

# Cores
branco = (255, 255, 255)
castanho = (151, 101, 67)
peca_bege = (253, 232, 218)
peca_castanha = (74, 40, 18)
bege = (201, 173, 149)
laranja = (255, 140, 0)  # Para destacar peça selecionada
azul_claro = (8, 243, 243)
rei_beje = (181, 107, 69)  # Para coroa do rei_beje
rei_castanho = (204, 181, 163)  # Para coroa do rei_castanho

# Criar janela
interface = pygame.display.set_mode((largura, altura))  # Cria a janela
pygame.display.set_caption("Jogo Dameo")

# Classe para guardar o estado do jogo e sequências de capturas
class EstadoJogo:
    def __init__(self):
        self.sequencia_capturas = []  # Guarda [(captura1), (captura2)]
        self.pecas_a_remover = []  # Peças para remover após sequência
        self.em_sequencia_captura = False


# Tipos de peças
NORMAL = 0
REI = 1

dicionario_pecas = {}  # Formato: (linha, coluna): (cor, tipo)
turno = peca_bege
selecionada = None
estado_jogo = EstadoJogo()


def inicializar_pecas():
    # Colocar peças no dicionário com as suas posições, cor e tipo
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            if linha == 0:
                dicionario_pecas[(linha, coluna)] = (peca_bege, NORMAL)
            elif linha == 1 and 1 <= coluna < 7:
                dicionario_pecas[(linha, coluna)] = (peca_bege, NORMAL)
            elif linha == 2 and 2 <= coluna < 6:
                dicionario_pecas[(linha, coluna)] = (peca_bege, NORMAL)
            elif linha == 7:
                dicionario_pecas[(linha, coluna)] = (peca_castanha, NORMAL)
            elif linha == 6 and 1 <= coluna < 7:
                dicionario_pecas[(linha, coluna)] = (peca_castanha, NORMAL)
            elif linha == 5 and 2 <= coluna < 6:
                dicionario_pecas[(linha, coluna)] = (peca_castanha, NORMAL)


# Desenhar tabuleiro
def desenhar_tabuleiro():
    interface.fill(castanho)  # Preencher fundo com castanho
    for linha in range(num_linhas):
        for coluna in range(num_colunas):
            # Quadrados alternados entre cores
            if (linha + coluna) % 2 == 1:  # Bege nos quadrados ímpares
                pygame.draw.rect(interface, bege, (coluna * tamanho_quadrados, linha * tamanho_quadrados, tamanho_quadrados, tamanho_quadrados))


# Desenhar peças
def desenhar_pecas():
    raio_pecas = tamanho_quadrados // 3
    for (linha, coluna), (cor, tipo_peca) in dicionario_pecas.items():
        x = coluna * tamanho_quadrados + tamanho_quadrados // 2
        y = linha * tamanho_quadrados + tamanho_quadrados // 2

        if selecionada == (linha, coluna):  # Destacar peça selecionada
            pygame.draw.circle(interface, laranja, (x, y), raio_pecas + 5)

        pygame.draw.circle(interface, cor, (x, y), raio_pecas)

        # Desenhar coroa para reis (estrela 5 pontas)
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
            if (cor == peca_bege):
                pygame.draw.polygon(interface, rei_beje, pontos)
            else:
                pygame.draw.polygon(interface, rei_castanho, pontos)

def verificar_vitoria():
    # Verificar se algum jogador não tem peças
    pecas_bege = any(cor == peca_bege for (cor, _) in dicionario_pecas.values())
    pecas_castanhas = any(cor == peca_castanha for (cor, _) in dicionario_pecas.values())
    
    if not pecas_bege:
        return peca_castanha
    if not pecas_castanhas:
        return peca_bege
    
    # Verificar movimentos possíveis para cada jogador
    tem_movimentos_bege = False
    tem_movimentos_castanhas = False
    
    for posicao, (cor, tipo_peca) in dicionario_pecas.items():
        # Verificar capturas primeiro (são obrigatórias)
        if capturas_possiveis(posicao, cor, tipo_peca):
            if cor == peca_bege:
                tem_movimentos_bege = True
            else:
                tem_movimentos_castanhas = True
            continue
        
        # Se não houver capturas, verificar movimentos normais
        direcoes = []
        if tipo_peca == REI:
            direcoes = [(1, 1), (1, -1), (-1, 1), (-1, -1)]  # Todas diagonais
        else:
            direcoes = [(1, 1), (1, -1)] if cor == peca_bege else [(-1, 1), (-1, -1)]
        
        for dl, dc in direcoes:
            destino = (posicao[0] + dl, posicao[1] + dc)
            if 0 <= destino[0] < num_linhas and 0 <= destino[1] < num_colunas:
                if destino not in dicionario_pecas:
                    if cor == peca_bege:
                        tem_movimentos_bege = True
                    else:
                        tem_movimentos_castanhas = True
                    break
    
    if not tem_movimentos_bege:
        return peca_castanha
    if not tem_movimentos_castanhas:
        return peca_bege
    
    return None


# Promover peça a rei
def promover_a_rei(posicao):
    cor, _ = dicionario_pecas[posicao]
    dicionario_pecas[posicao] = (cor, REI)


# Verificar se movimento é válido
def movimento_valido(origem, destino, cor, tipo_peca):
    # Peças normais movem-se 1 casa na diagonal ou para frente
    # Reis movem-se múltiplas casas em qualquer direção
    
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    if destino in dicionario_pecas:  # Verificar se destino está ocupado
        return False

    # Se for rei, usar regras de movimento do rei
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino)

    diferenca_linha = linha_dest - linha_origem
    diferenca_coluna = abs(coluna_dest - coluna_origem)

    # Movimento diagonal (apenas 1 quadrado)
    if diferenca_coluna == 1:
        if cor == peca_bege:
            return diferenca_linha == 1  # Peças bege movem-se para baixo
        elif cor == peca_castanha:
            return diferenca_linha == -1  # Peças castanhas movem-se para cima

    return False


# Verificar se movimento do rei é válido
def movimentos_validos_rei(origem, destino):
    # Reis movem-se múltiplas casas em qualquer direção
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    if destino in dicionario_pecas:  # Verificar se destino está ocupado
        return False

    diferenca_linhas = linha_dest - linha_origem
    diferenca_colunas = coluna_dest - coluna_origem

    # Verificar se movimento é ortogonal ou diagonal
    ortogonal = diferenca_linhas == 0 or diferenca_colunas == 0
    diagonal = abs(diferenca_linhas) == abs(diferenca_colunas)

    if not (ortogonal or diagonal):
        return False

    # Verificar se caminho está livre
    return caminho_livre(origem, destino)


# Verificar se caminho está livre entre origem e destino
def caminho_livre(origem, destino):
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    diferenca_linhas = linha_dest - linha_origem
    diferenca_colunas = coluna_dest - coluna_origem

    # Determinar direção do movimento
    dir_linhas = 0 if diferenca_linhas == 0 else (1 if diferenca_linhas > 0 else -1)
    dir_colunas = 0 if diferenca_colunas == 0 else (1 if diferenca_colunas > 0 else -1)

    # Verificar todos os quadrados no caminho
    linha_atual, coluna_atual = linha_origem + dir_linhas, coluna_origem + dir_colunas
    while (linha_atual, coluna_atual) != (linha_dest, coluna_dest):
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return False  # Caminho está bloqueado
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def movimento_linear_valido(origem, destino, cor, tipo_peca):
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    # Verificar se destino está vazio
    if destino in dicionario_pecas:
        return False

    # Reis usam regras de movimento diferentes
    if tipo_peca == REI:
        return movimentos_validos_rei(origem, destino)

    diferenca_linhas = linha_dest - linha_origem
    diferenca_colunas = coluna_dest - coluna_origem

    # Verificar se movimento é linear (mesma linha, coluna ou diagonal)
    if not (diferenca_linhas == 0 or diferenca_colunas == 0 or abs(diferenca_linhas) == abs(diferenca_colunas)):
        return False

    # Verificar direção correta por cor
    if (cor == peca_bege and diferenca_linhas <= 0) or (cor == peca_castanha and diferenca_linhas >= 0):
        return False

    # Determinar direção
    dir_linhas = 0 if diferenca_linhas == 0 else (1 if diferenca_linhas > 0 else -1)
    dir_colunas = 0 if diferenca_colunas == 0 else (1 if diferenca_colunas > 0 else -1)

    # Verificar todos os quadrados no caminho
    linha_atual, coluna_atual = linha_origem + dir_linhas, coluna_origem + dir_colunas
    while (linha_atual, coluna_atual) != (linha_dest, coluna_dest):
        if (linha_atual, coluna_atual) not in dicionario_pecas:
            return False  # Caminho não está totalmente ocupado
        if dicionario_pecas[(linha_atual, coluna_atual)][0] != cor:
            return False  # Peça do adversário no caminho
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def captura_valida(origem, destino, cor, tipo_peca):
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino
    if destino in dicionario_pecas:
        return False

    # Se for rei, usar regras de captura do rei
    if tipo_peca == REI:
        return captura_rei_valida(origem, destino, cor)

    diferenca_linhas = abs(linha_dest - linha_origem)
    diferenca_colunas = abs(coluna_dest - coluna_origem)
    if diferenca_linhas == 2 and diferenca_colunas == 0:
        meio = (linha_origem + (linha_dest - linha_origem) // 2, coluna_origem)
    elif diferenca_colunas == 2 and diferenca_linhas == 0:
        meio = (linha_origem, coluna_origem + (coluna_dest - coluna_origem) // 2)
    else:
        return False
    if meio in dicionario_pecas and dicionario_pecas[meio][0] != cor:
        return True
    return False


# Verificar se captura do rei é válida (apenas ortogonal, salto longo)
def captura_rei_valida(origem, destino, cor):
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    # Reis só podem capturar ortogonalmente (sem capturas diagonais)
    if not (linha_origem == linha_dest or coluna_origem == coluna_dest):
        return False

    # Encontrar peça saltada
    peca_saltada = encontrar_peca_saltada(origem, destino)

    # Verificar se há peça saltada e é do adversário
    if peca_saltada and peca_saltada in dicionario_pecas and dicionario_pecas[peca_saltada][0] != cor:
        # Verificar se caminho de aterragem está livre
        return caminho_aterragem_livre(peca_saltada, destino)

    return False


# Encontrar primeira peça no caminho da origem ao destino
def encontrar_peca_saltada(origem, destino):
    linha_origem, coluna_origem = origem
    linha_dest, coluna_dest = destino

    diferenca_linhas = linha_dest - linha_origem
    diferenca_colunas = coluna_dest - coluna_origem

    # Determinar direção
    dir_linhas = 0 if diferenca_linhas == 0 else (1 if diferenca_linhas > 0 else -1)
    dir_colunas = 0 if diferenca_colunas == 0 else (1 if diferenca_colunas > 0 else -1)

    # Verificar todos os quadrados no caminho
    linha_atual, coluna_atual = linha_origem + dir_linhas, coluna_origem + dir_colunas
    while 0 <= linha_atual < num_linhas and 0 <= coluna_atual < num_colunas:
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return (linha_atual, coluna_atual)  # Encontrou uma peça
        if (linha_atual, coluna_atual) == destino:
            break  # Chegou ao destino sem encontrar peça
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return None


# Verificar se caminho de aterragem está livre após peça saltada
def caminho_aterragem_livre(peca_saltada, destino):
    linha_saltada, coluna_saltada = peca_saltada
    linha_dest, coluna_dest = destino

    diferenca_linhas = linha_dest - linha_saltada
    diferenca_colunas = coluna_dest - coluna_saltada

    # Determinar direção
    dir_linhas = 0 if diferenca_linhas == 0 else (1 if diferenca_linhas > 0 else -1)
    dir_colunas = 0 if diferenca_colunas == 0 else (1 if diferenca_colunas > 0 else -1)

    # Verificar todos os quadrados no caminho
    linha_atual, coluna_atual = linha_saltada + dir_linhas, coluna_saltada + dir_colunas
    while (linha_atual, coluna_atual) != (linha_dest, coluna_dest):
        if (linha_atual, coluna_atual) in dicionario_pecas:
            return False  # Caminho está bloqueado
        linha_atual += dir_linhas
        coluna_atual += dir_colunas

    return True


def capturas_possiveis(posicao, cor, tipo_peca):
    linha, coluna = posicao
    capturas = []

    if tipo_peca == NORMAL:
        # Peças normais só podem capturar ortogonalmente saltando
        direcoes = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        for dl, dc in direcoes:
            destino = (linha + dl, coluna + dc)
            if 0 <= destino[0] < num_linhas and 0 <= destino[1] < num_colunas:
                if captura_valida(posicao, destino, cor, tipo_peca):
                    capturas.append(destino)
    else:  # REI
        # Reis podem capturar ortogonalmente com saltos longos
        for direcao in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            dl, dc = direcao
            # Verificar todos os possíveis destinos nesta direção
            for distancia in range(2, max(num_linhas, num_colunas)):
                linha_destino = linha + dl * distancia
                coluna_destino = coluna + dc * distancia
                destino = (linha_destino, coluna_destino)
                if 0 <= linha_destino < num_linhas and 0 <= coluna_destino < num_colunas:
                    if captura_valida(posicao, destino, cor, tipo_peca):
                        capturas.append(destino)
                else:
                    break  # Fora dos limites

    return capturas


def capturas_obrigatorias(cor):
    for posicao, (cor_peca, tipo_peca) in dicionario_pecas.items():
        if cor_peca == cor and capturas_possiveis(posicao, cor, tipo_peca):
            return True
    return False


# Obter sequência máxima de capturas para uma posição
def obter_max_capturas(posicao, cor, tipo_peca, visitadas=None, profundidade=0):
    if visitadas is None:
        visitadas = set()

    # Fazer cópia das posições visitadas para não modificar original
    visitadas = visitadas.copy()
    visitadas.add(posicao)

    # Obter todas capturas possíveis desta posição
    capturas = capturas_possiveis(posicao, cor, tipo_peca)

    # Se não houver capturas possíveis, retornar lista vazia
    if not capturas:
        return []

    sequencia_maxima = []

    # Tentar cada captura e encontrar a sequência mais longa
    for captura in capturas:
        # Saltar se já visitámos esta posição
        if captura in visitadas:
            continue

        # Encontrar peça capturada
        if tipo_peca == REI:
            capturada = encontrar_peca_saltada(posicao, captura)
        else:
            capturada = ((posicao[0] + captura[0]) // 2, (posicao[1] + captura[1]) // 2)

        # Remover temporariamente peça capturada e mover nossa peça
        temp_capturada = None
        if capturada in dicionario_pecas:
            temp_capturada = dicionario_pecas.pop(capturada)
        temp_posicao = dicionario_pecas.pop(posicao)
        dicionario_pecas[captura] = temp_posicao

        # Recursivamente encontrar melhor sequência da nova posição
        proxima_sequencia = obter_max_capturas(captura, cor, tipo_peca, visitadas, profundidade + 1)

        # Restaurar estado do tabuleiro
        dicionario_pecas[posicao] = dicionario_pecas.pop(captura)
        if temp_capturada:
            dicionario_pecas[capturada] = temp_capturada

        # Se esta sequência for mais longa que a atual, atualizar máximo
        if len(proxima_sequencia) + 1 > len(sequencia_maxima):
            sequencia_maxima = [captura] + proxima_sequencia

    return sequencia_maxima


def realizar_captura(origem, destino):
    # Obter cor e tipo da peça que captura
    cor, tipo_peca = dicionario_pecas[origem]

    # Encontrar peça capturada
    if tipo_peca == REI:
        meio = encontrar_peca_saltada(origem, destino)
    else:
        meio = ((origem[0] + destino[0]) // 2, (origem[1] + destino[1]) // 2)

    # Certificar que temos peça válida para capturar (deve ser do adversário)
    if meio and meio in dicionario_pecas and dicionario_pecas[meio][0] != cor:
        # Remover peça capturada imediatamente
        del dicionario_pecas[meio]

    # Mover peça
    dicionario_pecas[destino] = dicionario_pecas.pop(origem)

    # Verificar promoção
    linha, coluna = destino
    cor, tipo_peca = dicionario_pecas[destino]
    if tipo_peca == NORMAL and ((linha == 7 and cor == peca_bege) or (linha == 0 and cor == peca_castanha)):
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
    texto = fonte.render(f"Jogador {'Bege' if vencedor == peca_bege else 'Castanho'} venceu!", True, castanho)
    retangulo = texto.get_rect(center=(largura//2, altura//2 - 50))
    interface.blit(texto, retangulo)
    
    
    
    pygame.display.flip()  # Atualiza a tela
    
    # Espera o clique no botão "MENU"
    pygame.time.delay(3000)
    from menu_principal_final import menu  
    menu()


# Inicializar peças
inicializar_pecas()


def inicializar_jogo():
    
    global selecionada, turno, dicionario_pecas, estado_jogo
    executador = True
    selecionada = None
    turno = peca_bege
    dicionario_pecas = {}
    estado_jogo = EstadoJogo()  #reiniciar o estado

    inicializar_pecas()

    # Ciclo principal
    while executador:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                executador = False
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                vencedor = verificar_vitoria()
                if vencedor:
                    mostrar_mensagem_vitoria(vencedor)
                
                linha, coluna = posicao_rato()

                if (linha, coluna) in dicionario_pecas and dicionario_pecas[(linha, coluna)][0] == turno:
                    # Se estivermos em sequência de captura, só permitir selecionar peça que está a capturar
                    if estado_jogo.em_sequencia_captura and (linha, coluna) != selecionada:
                        continue
                    selecionada = (linha, coluna)
                    # Reiniciar sequência de captura se selecionar nova peça
                    if not estado_jogo.em_sequencia_captura:
                        estado_jogo.sequencia_capturas = []
                        estado_jogo.pecas_a_remover = []
                elif selecionada:
                    destino = linha, coluna
                    cor, tipo_peca = dicionario_pecas[selecionada]

                    if capturas_obrigatorias(turno):
                        # Obter sequência máxima de capturas
                        max_capturas = obter_max_capturas(selecionada, cor, tipo_peca)

                        if captura_valida(selecionada, destino, cor, tipo_peca):
                            # Começar sequência de captura se não estiver já numa
                            if not estado_jogo.em_sequencia_captura:
                                estado_jogo.em_sequencia_captura = True
                                estado_jogo.sequencia_capturas = [selecionada]

                            realizar_captura(selecionada, destino)

                            # Verificar se mais capturas são possíveis
                            if capturas_possiveis(destino, cor, tipo_peca):
                                selecionada = destino  # Continuar a capturar
                            else:
                                # Fim da sequência de captura
                                # Remover todas as peças capturadas
                                for posicao_peca in estado_jogo.pecas_a_remover:
                                    if posicao_peca in dicionario_pecas:
                                        del dicionario_pecas[posicao_peca]

                                estado_jogo.em_sequencia_captura = False
                                estado_jogo.sequencia_capturas = []
                                estado_jogo.pecas_a_remover = []
                                selecionada = None
                                turno = peca_castanha if turno == peca_bege else peca_bege
                    else:
                        if movimento_valido(selecionada, destino, cor, tipo_peca) or movimento_linear_valido(selecionada, destino, cor, tipo_peca):
                            dicionario_pecas[destino] = dicionario_pecas.pop(selecionada)

                            # Verificar promoção
                            linha_dest, coluna_dest = destino
                            cor, tipo_peca = dicionario_pecas[destino]
                            if tipo_peca == NORMAL and (
                                    (linha_dest == 7 and cor == peca_bege) or (linha_dest == 0 and cor == peca_castanha)):
                                promover_a_rei(destino)

                            turno = peca_castanha if turno == peca_bege else peca_bege
                            selecionada = None


        desenhar_tabuleiro()
        desenhar_pecas()
        pygame.display.flip()

    pygame.quit()