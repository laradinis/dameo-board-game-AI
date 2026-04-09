import pygame
import sys
from puzzle_mode import puzzle_mode

#from H_H import inicializar_jogo

SCREEN = pygame.display.set_mode((840, 850))
pygame.display.set_caption("Menu")

fundo = pygame.image.load("fundo.jpg")
fundo = pygame.transform.scale(fundo, (840, 850))


class Button():
    def __init__(self, image, pos, text_input, font, base_color, hovering_color):
        self.image = image
        self.x_pos = pos[0]
        self.y_pos = pos[1]
        self.font = font
        self.base_color, self.hovering_color = base_color, hovering_color
        self.text_input = text_input
        self.text = self.font.render(self.text_input, True, self.base_color)
        if self.image is None:
            self.image = self.text
        self.rect = self.image.get_rect(center=(self.x_pos, self.y_pos))
        self.text_rect = self.text.get_rect(center=(self.x_pos, self.y_pos))

    def update(self,screen):        #coloca a imagem e o texto na tela
        if self.image is not None:
            screen.blit(self.image,self.rect)
        screen.blit(self.image,self.text_rect)

    def checkforinput(self, position):      #vê se estamos a clicar no botão
        if position[0] in range(self.rect.left, self.rect.right) and position[1] in range(self.rect.top,self.rect.bottom):
            return True
        return False

    def changecolor(self, position):    #mudar a cor
        if position[0] in range(self.rect.left, self.rect.right) and position[1] in range(self.rect.top,self.rect.bottom):
           self.text = self.font.render(self.text_input, True, self.hovering_color)
        else:
            self.text = self.font.render(self.text_input, True, self.base_color)

pygame.init() 
def get_font(size):
    return pygame.font.SysFont('arial', size)
def get_font2(size):
    font_path = "Idealy.ttf"
    return pygame.font.Font(font_path, size)

#__________________________________________________________________________________________________________________________________________
def play():  # Play Screen
    pygame.display.set_caption("Play")
 
    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(fundo, (0,0))

        PLAY_TEXT = get_font2(135).render("GAME MODES", True, "#e8d1a5")
        PLAY_RECT = PLAY_TEXT.get_rect(center=(430, 105))
        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        PLAY_BACK = Button(image=None, pos=(65, 785), text_input="BACK", font=get_font(45), base_color="#e8d1a5", hovering_color="Green")

        PLAY_BACK.changecolor(PLAY_MOUSE_POS)
        PLAY_BACK.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BACK.checkforinput(PLAY_MOUSE_POS):
                    menu()

    #__________________________________________________________________________________________________________________________________#
        HumanoVsHumano_button = Button(image = None, pos=(430,312.5), text_input="HUMAN VS HUMAN", font=get_font(60), base_color="#e8d1a5", hovering_color='white')
        
        HumanoVsComputador_button = Button(image = None, pos=(430,475), text_input="HUMAN VS COMPUTER", font=get_font(60), base_color="#e8d1a5", hovering_color='white')

        ComputadorVsComputador_button = Button(image = None, pos=(430,625), text_input="COMPUTER VS COMPUTER", font=get_font(60), base_color="#e8d1a5", hovering_color='white')


        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        for button in [HumanoVsHumano_button, HumanoVsComputador_button , ComputadorVsComputador_button]:
            button.changecolor(PLAY_MOUSE_POS)
            button.update(SCREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if HumanoVsHumano_button.checkforinput(PLAY_MOUSE_POS):
                    modos_HvH()
                if HumanoVsComputador_button.checkforinput(PLAY_MOUSE_POS):
                    modos_HvC()
                if ComputadorVsComputador_button.checkforinput(PLAY_MOUSE_POS):
                    modos_CvC()

        pygame.display.update()

def puzzles():  # Puzzles Screen
    pygame.display.set_caption("Puzzles")

    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(fundo, (0,0))

        PLAY_TEXT = get_font2(150).render("Puzzle Time", True, "#e8d1a5")
        PLAY_RECT = PLAY_TEXT.get_rect(center=(430, 105))
        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        PLAY_BACK = Button(image=None, pos=(65, 785), text_input="BACK", font=get_font(45), base_color="#e8d1a5", hovering_color="Green")

        PLAY_BACK.changecolor(PLAY_MOUSE_POS)
        PLAY_BACK.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BACK.checkforinput(PLAY_MOUSE_POS):
                    menu()

        pygame.display.update()
               
def menu():  #função responsável por mostrar a tela inicial do jogo
    pygame.display.set_caption("Menu") #define o título da janela
    
    while True:
        SCREEN.blit(fundo, (0,0))

        Menu_rato_pos = pygame.mouse.get_pos()  #para saber a posição atual do rato
        MENU_TEXT = get_font2(200).render("DAMEO", True, "#e8d1a5") #texto com a frase dameo com suavisação ativada e cor das letras
        MENU_RECT = MENU_TEXT.get_rect(center=(430,212.5)) #retangulo para delimitar o texto selecionado

    #Opções no menu
        PLAY_BUTTON = Button(image = None, pos=(430,375), text_input="PLAY", font=get_font(75), base_color="#e8d1a5", hovering_color='white')
        
        PUZZLES_BUTTON = Button(image = None, pos=(430,525), text_input="PUZZLES", font=get_font(75), base_color="#e8d1a5", hovering_color='white')

        
        SCREEN.blit(MENU_TEXT, MENU_RECT)

        for button in [PLAY_BUTTON, PUZZLES_BUTTON]:
            button.changecolor(Menu_rato_pos)
            button.update(SCREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.checkforinput(Menu_rato_pos):
                    play()
                if PUZZLES_BUTTON.checkforinput(Menu_rato_pos):
                    puzzle_mode()
        pygame.display.update()

def modos_HvH():
    pygame.display.set_caption("Modo Humano Vs Humano")
 
    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(fundo, (0,0))

        PLAY_TEXT = get_font2(150).render("Dameo", True, "#e8d1a5")
        PLAY_RECT = PLAY_TEXT.get_rect(center=(430, 105))
        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        PLAY_BACK = Button(image=None, pos=(65, 785), text_input="BACK", font=get_font(45), base_color="#e8d1a5", hovering_color="Green")
        PLAY_BACK.changecolor(PLAY_MOUSE_POS)
        PLAY_BACK.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BACK.checkforinput(PLAY_MOUSE_POS):
                    play()
#__________________________________________________________________________________________________________________________________#
        oitoxoito_button = Button(image = None, pos=(430,312.5), text_input="8x8", font=get_font(60), base_color="#e8d1a5", hovering_color='white')
        
        siesxseis_button = Button(image = None, pos=(430,475), text_input="6x6", font=get_font(60), base_color="#e8d1a5", hovering_color='white')


        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        for button in [oitoxoito_button, siesxseis_button]:
            button.changecolor(PLAY_MOUSE_POS)
            button.update(SCREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if oitoxoito_button.checkforinput(PLAY_MOUSE_POS):
                    from H_H_8x8 import inicializar_jogo as inicializar_8x8
                    inicializar_8x8()
                if siesxseis_button.checkforinput(PLAY_MOUSE_POS):
                    from H_H_6x6 import inicializar_jogo as inicializar_6x6
                    inicializar_6x6()
                
        pygame.display.update()

def modos_HvC():
    pygame.display.set_caption("Difficulty Modes")
 
    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(fundo, (0,0))

        PLAY_TEXT = get_font2(90).render("DIFFICULTY MODES", True, "#e8d1a5")
        PLAY_RECT = PLAY_TEXT.get_rect(center=(430, 105))
        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        PLAY_BACK = Button(image=None, pos=(65, 785), text_input="BACK", font=get_font(45), base_color="#e8d1a5", hovering_color="Green")
        PLAY_BACK.changecolor(PLAY_MOUSE_POS)
        PLAY_BACK.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BACK.checkforinput(PLAY_MOUSE_POS):
                    play()      
#__________________________________________________________________________________________________________________________________#
        Fácil_button = Button(image = None, pos=(430,312.5), text_input="FÁCIL", font=get_font(60), base_color="#e8d1a5", hovering_color='white')
        
        Médio_button = Button(image = None, pos=(430,475), text_input="MÉDIO", font=get_font(60), base_color="#e8d1a5", hovering_color='white')

        Difícil_button = Button(image = None, pos=(430,625), text_input="DIFÍCIL", font=get_font(60), base_color="#e8d1a5", hovering_color='white')


        SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        for button in [Fácil_button, Médio_button, Difícil_button]:
            button.changecolor(PLAY_MOUSE_POS)
            button.update(SCREEN)
        
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if Fácil_button.checkforinput(PLAY_MOUSE_POS):
                    from H_IA_minimax_facil import inicializar_jogo
                    inicializar_jogo()
                if Médio_button.checkforinput(PLAY_MOUSE_POS):
                    from H_IA_Montecarlo_medio import inicializar_jogo
                    inicializar_jogo()
                if Difícil_button.checkforinput(PLAY_MOUSE_POS):
                    from H_IA_Montecarlo_dificil import inicializar_jogo
                    inicializar_jogo()

        pygame.display.update()

def modos_CvC():
    import pygame
import sys
from C_C_base import loop_ia_vs_ia

pygame.init()
SCREEN = pygame.display.set_mode((840, 850))
pygame.display.set_caption("Escolher Dificuldades")

fundo = pygame.image.load("fundo.jpg")
fundo = pygame.transform.scale(fundo, (840, 850))

def get_font(size):
    return pygame.font.SysFont('arial', size)

def get_font2(size):
    font_path = "Idealy.ttf"
    return pygame.font.Font(font_path, size)

class Button():
    def __init__(self, image, pos, text_input, font, base_color, hovering_color):
        self.image = image
        self.x_pos = pos[0]
        self.y_pos = pos[1]
        self.font = font
        self.base_color, self.hovering_color = base_color, hovering_color
        self.text_input = text_input
        self.text = self.font.render(self.text_input, True, self.base_color)
        if self.image is None:
            self.image = self.text
        self.rect = self.image.get_rect(center=(self.x_pos, self.y_pos))
        self.text_rect = self.text.get_rect(center=(self.x_pos, self.y_pos))

    def update(self,screen):
        screen.blit(self.image,self.rect)
        screen.blit(self.text,self.text_rect)

    def checkforinput(self, position):
        return self.rect.collidepoint(position)

    def changecolor(self, position):
        if self.checkforinput(position):
            self.text = self.font.render(self.text_input, True, self.hovering_color)
        else:
            self.text = self.font.render(self.text_input, True, self.base_color)

def modos_CvC():
    niveis = ["fácil", "médio", "difícil"]
    escolha_beje = 0
    escolha_castanho = 0

    while True:
        pos = pygame.mouse.get_pos()
        SCREEN.fill("black")
        SCREEN.blit(fundo, (0,0))

        titulo = get_font2(90).render("ESCOLHER DIFICULDADES", True, "#e8d1a5")
        SCREEN.blit(titulo, titulo.get_rect(center=(420, 100)))

        texto_beje = get_font(40).render(f"Beje: {niveis[escolha_beje].capitalize()}", True, "white")
        texto_castanho = get_font(40).render(f"Castanho: {niveis[escolha_castanho].capitalize()}", True, "white")
        SCREEN.blit(texto_beje, texto_beje.get_rect(center=(420, 250)))
        SCREEN.blit(texto_castanho, texto_castanho.get_rect(center=(420, 350)))

        esquerda_beje = Button(None, (300, 250), "<", get_font(60), "white", "green")
        direita_beje = Button(None, (540, 250), ">", get_font(60), "white", "green")

        esquerda_castanho = Button(None, (300, 350), "<", get_font(60), "white", "green")
        direita_castanho = Button(None, (540, 350), ">", get_font(60), "white", "green")

        iniciar_button = Button(None, (420, 500), "INICIAR", get_font(50), "#e8d1a5", "green")
        voltar_button = Button(None, (70, 780), "VOLTAR", get_font(35), "#e8d1a5", "red")

        for btn in [esquerda_beje, direita_beje, esquerda_castanho, direita_castanho, iniciar_button, voltar_button]:
            btn.changecolor(pos)
            btn.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if esquerda_beje.checkforinput(pos):
                    escolha_beje = (escolha_beje - 1) % len(niveis)
                if direita_beje.checkforinput(pos):
                    escolha_beje = (escolha_beje + 1) % len(niveis)
                if esquerda_castanho.checkforinput(pos):
                    escolha_castanho = (escolha_castanho - 1) % len(niveis)
                if direita_castanho.checkforinput(pos):
                    escolha_castanho = (escolha_castanho + 1) % len(niveis)
                if iniciar_button.checkforinput(pos):
                    pygame.display.quit()  # Fecha janela atual do menu
                    from C_C_base import loop_ia_vs_ia
                    loop_ia_vs_ia(niveis[escolha_beje], niveis[escolha_castanho])
                    return

                if voltar_button.checkforinput(pos):
                    return

        pygame.display.update()


menu()