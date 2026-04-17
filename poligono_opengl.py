"""
=============================================================
  ATIVIDADE PRÁTICA - Polígonos em OpenGL
  Linguagem : Python 3
  Biblioteca: PyOpenGL (inclui GLUT e GLU)
  Instalação: pip install PyOpenGL PyOpenGL_accelerate
=============================================================

CONTROLES:
  N          → aumenta número de vértices
  M          → diminui número de vértices (mínimo 3)
  C          → muda cor de preenchimento
  V          → muda cor da borda
  B          → aumenta espessura da borda
  Shift+B    → diminui espessura da borda
  P          → alterna preenchido ↔ contorno
  Setas      → move o polígono na tela
  ESC        → sair
=============================================================
"""

# ============================================================
# IMPORTAÇÕES
# ============================================================
#
# math  : funções trigonométricas (cos, sin, pi) para calcular
#         as coordenadas dos vértices do polígono regular.
#
# sys   : usada apenas para passar os argumentos ao glutInit()
#         e para sair do programa com sys.exit().
#
# OpenGL.GL   : funções core do OpenGL (glBegin, glVertex, etc.)
# OpenGL.GLUT : gerenciador de janela e loop principal
# OpenGL.GLU  : utilitários como gluOrtho2D (câmera 2D)
# ============================================================
import math
import sys
from OpenGL.GL   import *
from OpenGL.GLUT import *
from OpenGL.GLU  import *


# ============================================================
# VARIÁVEIS GLOBAIS DE ESTADO
# ============================================================
# Em OpenGL com GLUT o estado do programa vive em variáveis
# globais, pois os callbacks (funções de teclado, desenho...)
# são chamados pelo GLUT e não retornam valores entre si.
# ============================================================

num_vertices = 5      # Quantidade de lados/vértices do polígono
pos_x        = 0.0    # Posição X do centro do polígono
pos_y        = 0.0    # Posição Y do centro do polígono
raio         = 0.35   # Raio do círculo onde os vértices são inscritos

# Lista de cores disponíveis para o preenchimento [R, G, B]
# Cada componente vai de 0.0 (ausente) a 1.0 (máximo).
cores_preenchimento = [
    [0.2, 0.6, 1.0],   # azul claro
    [1.0, 0.3, 0.3],   # vermelho
    [0.3, 0.9, 0.3],   # verde
    [1.0, 0.9, 0.2],   # amarelo
    [0.9, 0.3, 0.9],   # roxo
    [0.2, 0.9, 0.9],   # ciano
]
cor_preenchi_idx = 0   # Índice da cor atual de preenchimento

# Lista de cores disponíveis para a borda
cores_borda = [
    [0.0, 0.0, 0.0],   # preto
    [1.0, 1.0, 1.0],   # branco
    [1.0, 0.5, 0.0],   # laranja
    [1.0, 0.0, 0.5],   # rosa
]
cor_borda_idx = 0      # Índice da cor atual da borda

espessura      = 2.0   # Espessura da linha de contorno em pixels
modo_preenchido = True # True = polígono preenchido; False = só contorno

# Passo de deslocamento ao pressionar setas
PASSO_MOVIMENTO = 0.05


# ============================================================
# FUNÇÃO: calcular_vertices()
# ============================================================
# Calcula e retorna a lista de (x, y) dos vértices do polígono
# regular. A fórmula distribui N pontos igualmente ao redor de
# um círculo de raio `raio` centrado em (pos_x, pos_y).
#
# Por que subtraímos math.pi/2 do ângulo?
#   Sem isso, o primeiro vértice estaria à direita (ângulo 0°).
#   Subtraindo 90°, o primeiro vértice fica no topo — mais
#   natural visualmente para polígonos como triângulo/pentágono.
# ============================================================
def calcular_vertices():
    vertices = []
    for i in range(num_vertices):
        angulo = 2 * math.pi * i / num_vertices - math.pi / 2
        x = pos_x + raio * math.cos(angulo)
        y = pos_y + raio * math.sin(angulo)
        vertices.append((x, y))
    return vertices


# ============================================================
# FUNÇÃO: desenhar()  ← CALLBACK de exibição
# ============================================================
# O GLUT chama essa função toda vez que a janela precisa ser
# redesenhada: ao iniciar, após um glutPostRedisplay(), ao
# redimensionar a janela, etc.
#
# Fluxo de um frame:
#   1. Limpa a tela (glClear)
#   2. Calcula onde estão os vértices
#   3. Desenha o preenchimento (GL_POLYGON)
#   4. Desenha o contorno (GL_LINE_LOOP)
#   5. Destaca os vértices (GL_POINTS)
#   6. Envia o frame para a tela (glutSwapBuffers)
# ============================================================
def desenhar():
    # glClear apaga o conteúdo anterior do buffer de cor.
    # Sem isso, os frames anteriores apareceriam sobrepostos.
    glClear(GL_COLOR_BUFFER_BIT)

    vertices = calcular_vertices()
    cor_p = cores_preenchimento[cor_preenchi_idx]
    cor_b = cores_borda[cor_borda_idx]

    # glLineWidth define a espessura de todas as linhas desenhadas
    # a seguir. Afeta GL_LINE_LOOP, GL_LINES, etc.
    glLineWidth(espessura)

    # ── Polígono preenchido ─────────────────────────────────
    # GL_POLYGON preenche a área interna formada pelos vértices.
    # A cor definida por glColor3f vale até a próxima chamada
    # de glColor (OpenGL é uma máquina de estados).
    if modo_preenchido:
        glColor3f(cor_p[0], cor_p[1], cor_p[2])
        glBegin(GL_POLYGON)
        for (x, y) in vertices:
            glVertex2f(x, y)   # adiciona um vértice ao polígono
        glEnd()

    # ── Contorno (borda) ────────────────────────────────────
    # GL_LINE_LOOP: desenha segmentos de linha entre os vértices
    # e fecha automaticamente o último com o primeiro.
    # É desenhado por cima do preenchimento, sempre visível.
    glColor3f(cor_b[0], cor_b[1], cor_b[2])
    glBegin(GL_LINE_LOOP)
    for (x, y) in vertices:
        glVertex2f(x, y)
    glEnd()

    # ── Vértices destacados ─────────────────────────────────
    # GL_POINTS desenha um ponto em cada coordenada fornecida.
    # glPointSize define o tamanho do ponto em pixels.
    glPointSize(8.0)
    glColor3f(1.0, 1.0, 0.0)   # amarelo
    glBegin(GL_POINTS)
    for (x, y) in vertices:
        glVertex2f(x, y)
    glEnd()

    # glutSwapBuffers troca o buffer de desenho (back buffer)
    # com o buffer exibido na tela (front buffer).
    # Isso evita flickering — a troca é instantânea.
    glutSwapBuffers()


# ============================================================
# FUNÇÃO: teclado(key, x, y)  ← CALLBACK de teclado
# ============================================================
# O GLUT chama essa função toda vez que uma tecla comum é
# pressionada. Parâmetros:
#   key : byte da tecla pressionada
#   x,y : posição do mouse no momento (não usamos aqui)
#
# No final, glutPostRedisplay() avisa o GLUT que a tela precisa
# ser redesenhada — ele agendará uma chamada a desenhar().
# ============================================================
def teclado(key, x, y):
    global num_vertices, espessura, modo_preenchido
    global cor_preenchi_idx, cor_borda_idx

    # No Python 3, `key` chega como bytes — decodificamos para str
    key = key.decode('utf-8') if isinstance(key, bytes) else key

    if key == 'n':          # Aumenta número de vértices
        num_vertices += 1

    elif key == 'm':        # Diminui vértices (mínimo 3 — triângulo)
        if num_vertices > 3:
            num_vertices -= 1

    elif key == 'c':        # Cicla pelas cores de preenchimento
        cor_preenchi_idx = (cor_preenchi_idx + 1) % len(cores_preenchimento)

    elif key == 'v':        # Cicla pelas cores da borda
        cor_borda_idx = (cor_borda_idx + 1) % len(cores_borda)

    elif key == 'b':        # Aumenta espessura da borda
        espessura += 1.0

    elif key == 'B':        # Diminui espessura (Shift+B)
        if espessura > 1.0:
            espessura -= 1.0

    elif key == 'p':        # Alterna preenchido ↔ contorno
        modo_preenchido = not modo_preenchido

    elif key == '\x1b':     # ESC — sai do programa
        sys.exit(0)

    # Solicita ao GLUT que chame desenhar() no próximo frame
    glutPostRedisplay()


# ============================================================
# FUNÇÃO: teclas_especiais(key, x, y)  ← CALLBACK teclas especiais
# ============================================================
# O GLUT usa um callback separado para teclas que não geram
# caractere ASCII: setas, F1-F12, Home, End, etc.
# As constantes GLUT_KEY_UP/DOWN/LEFT/RIGHT identificam as setas.
# ============================================================
def teclas_especiais(key, x, y):
    global pos_x, pos_y

    if key == GLUT_KEY_UP:
        pos_y += PASSO_MOVIMENTO
    elif key == GLUT_KEY_DOWN:
        pos_y -= PASSO_MOVIMENTO
    elif key == GLUT_KEY_LEFT:
        pos_x -= PASSO_MOVIMENTO
    elif key == GLUT_KEY_RIGHT:
        pos_x += PASSO_MOVIMENTO

    glutPostRedisplay()


# ============================================================
# FUNÇÃO: inicializar()
# ============================================================
# Configurações de estado do OpenGL feitas uma única vez.
# ============================================================
def inicializar():
    # Define a cor usada por glClear para limpar a tela.
    # Parâmetros: R, G, B, Alpha (0.0 = transparente, 1.0 = opaco)
    glClearColor(0.12, 0.12, 0.15, 1.0)   # cinza escuro quase preto

    # Configura a câmera/projeção ortográfica 2D.
    # GL_PROJECTION: modo que afeta a "câmera"
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    # gluOrtho2D(left, right, bottom, top):
    #   Define o volume de visão 2D. Coordenadas fora desse range
    #   ficam fora da tela. Aqui usamos -1 a +1 nos dois eixos.
    gluOrtho2D(-1.0, 1.0, -1.0, 1.0)

    # Volta para o modo de transformação de objetos (padrão)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================
# Aqui configuramos e iniciamos o sistema GLUT.
# ============================================================

# Inicializa o GLUT passando os argumentos da linha de comando
glutInit(sys.argv)

# Define o modo de display:
#   GLUT_DOUBLE : usa dois buffers (back + front) — sem flickering
#   GLUT_RGB    : cores em RGB (sem canal alpha separado)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)

# Tamanho inicial da janela em pixels
glutInitWindowSize(650, 650)

# Posição inicial da janela no monitor (x, y a partir do canto superior esquerdo)
glutInitWindowPosition(200, 100)

# Cria a janela com o título especificado
glutCreateWindow(b"Poligonos em OpenGL - Atividade Pratica")

# Executa nossas configurações iniciais de OpenGL
inicializar()

# Registra os callbacks — avisa o GLUT qual função chamar para cada evento
glutDisplayFunc(desenhar)         # chamada quando a tela precisa ser redesenhada
glutKeyboardFunc(teclado)         # chamada ao pressionar tecla comum (ASCII)
glutSpecialFunc(teclas_especiais) # chamada ao pressionar setas/teclas especiais

# Imprime instruções no terminal
print("=" * 50)
print("  POLÍGONOS EM OPENGL — Controles:")
print("=" * 50)
print("  N         → mais vértices")
print("  M         → menos vértices")
print("  C         → mudar cor de preenchimento")
print("  V         → mudar cor da borda")
print("  B         → aumentar espessura da borda")
print("  Shift+B   → diminuir espessura da borda")
print("  P         → alternar preenchido / contorno")
print("  Setas     → mover o polígono")
print("  ESC       → sair")
print("=" * 50)

# Inicia o loop principal do GLUT.
# A partir daqui o GLUT assume o controle e fica chamando
# os callbacks conforme os eventos ocorrem. Essa linha
# só retorna quando o programa é encerrado.
glutMainLoop()
