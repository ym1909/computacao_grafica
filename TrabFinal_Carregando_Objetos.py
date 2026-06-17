#Produto de Aprendizagem 03 - Yasmin Machado
#
# Com base no exemplo de aula utilizando:
#
# - GLFW
# - Shader
# - OBJ
# - Textura
# - Camera FPS

# Simulacao de Fazendinha
# Objetos:
# Cavalo
# Cerca
# Celeiro
# Trator
# Arvore
# Pato
# Passaro

#comandos de instalacao das bibliotecas:
#pip install numpy
#pip install pyrr
#pip install glfw
#pip install PyOpenGL
#pip install PyOpenGL_accelerate
#pip install pygame
#pip install pillow
#pip install pywavefront

import glfw
from OpenGL.GL import *
import OpenGL.GL.shaders
import numpy as np
import pyrr
from pyrr import Vector3
import ctypes

from TextureLoader import load_texture
from Camera import Camera
from ObjLoaderSimple import ObjLoaderSimple

# CAMINHOS DOS ARQUIVOS

# Celeiro
PASTA_CELEIRO = "objetos/celeiro/"
ARQUIVO_OBJ_CELEIRO = PASTA_CELEIRO + "celeiro.obj"
ARQUIVO_TEX_CELEIRO = PASTA_CELEIRO + "textura_celeiro.jpg"

# Cavalo
PASTA_CAVALO = "objetos/cavalo/"
ARQUIVO_OBJ_CAVALO = PASTA_CAVALO + "cavalo.obj"
ARQUIVO_TEX_CAVALO = PASTA_CAVALO + "cavalodifusa.jpg"

# Cerca
PASTA_CERCA = "objetos/cerca/"
ARQUIVO_OBJ_CERCA = PASTA_CERCA + "cerca.obj"
ARQUIVO_TEX_CERCA = PASTA_CERCA + "cercadifusa.jpg"

# Arvore
PASTA_ARVORE = "objetos/arvore/"
ARQUIVO_OBJ_ARVORE = PASTA_ARVORE + "arvore.obj"
ARQUIVO_TEX_ARVORE = PASTA_ARVORE + "arvoredifusa.png"

# Trator
PASTA_TRATOR = "objetos/trator/"
ARQUIVO_OBJ_TRATOR = PASTA_TRATOR + "trator.obj"
ARQUIVO_TEX_TRATOR = PASTA_TRATOR + "tratordifuso.jpg"

# Passaro
PASTA_PASSARO = "objetos/passaro/"
ARQUIVO_OBJ_PASSARO = PASTA_PASSARO + "passaro.obj"
ARQUIVO_TEX_PASSARO = PASTA_PASSARO + "passarodifusa.jpg"

# Pato
PASTA_PATO = "objetos/pato/"
ARQUIVO_OBJ_PATO = PASTA_PATO+ "pato.obj"
ARQUIVO_TEX_PATO = PASTA_PATO + "pato.jpg"

# Chao
ARQUIVO_TEX_CHAO = "textura_chao.jpg"

# CONFIGURACOES DA JANELA 
WIDTH = 1000
HEIGHT = 800

# VARIAVEIS GLOBAIS (objetos + perifericos)
Window = None
Shader_programm = None

# Celeiro
vao_celeiro = None
num_vertices_celeiro = 0
textura_celeiro = None

# Cavalo
vao_cavalo = None
num_vertices_cavalo = 0
textura_cavalo = None

# Cerca
vao_cerca = None
num_vertices_cerca = 0
textura_cerca = None

# Trator
vao_trator = None
num_vertices_trator = 0
textura_trator = None

# Arvore
vao_arvore = None
num_vertices_arvore = 0
textura_arvore = None

# Passaro
vao_passaro = None
num_vertices_passaro = 0
textura_passaro = None

# Pato
vao_pato = None
num_vertices_pato = 0
textura_pato = None

# Chao
vao_chao = None
textura_chao = None

# Camera
cam = Camera()

# Mouse
first_mouse = True
lastX = WIDTH / 2
lastY = HEIGHT / 2

# CALLBACKS

def redimensiona_callback(window, w, h):

    global WIDTH
    global HEIGHT

    WIDTH = w
    HEIGHT = h

    glViewport(0, 0, WIDTH, HEIGHT)


def teclado_callback(window, key, scancode, action, mods):

    if key == glfw.KEY_ESCAPE and action == glfw.PRESS:

        glfw.set_window_should_close(window, True)


def mouse_callback(window, xpos, ypos):

    global first_mouse
    global lastX
    global lastY

    if first_mouse:

        lastX = xpos
        lastY = ypos
        first_mouse = False

    xoffset = xpos - lastX
    yoffset = lastY - ypos

    lastX = xpos
    lastY = ypos

    cam.process_mouse_movement(xoffset, yoffset)

# INICIALIZA bib OPENGL

def inicializa_opengl():

    global Window

    if not glfw.init():

        raise RuntimeError("Erro GLFW")

    Window = glfw.create_window(
        WIDTH,
        HEIGHT,
        "OpenGL Moderno",
        None,
        None
    )

    if not Window:

        glfw.terminate()

        raise RuntimeError("Erro Janela")

    glfw.make_context_current(Window)

    glfw.set_window_size_callback(Window, redimensiona_callback)
    glfw.set_key_callback(Window, teclado_callback)
    glfw.set_cursor_pos_callback(Window, mouse_callback)

    glfw.set_input_mode(Window, glfw.CURSOR, glfw.CURSOR_DISABLED)

    glEnable(GL_DEPTH_TEST)
    glDisable(GL_CULL_FACE)

    print(glGetString(GL_VERSION).decode())

# CARREGA OBJETO (OBJ + textura)

def carregar_objeto(arquivo_obj, arquivo_tex):

    buffer, num_vertices = ObjLoaderSimple.load_obj(arquivo_obj)

    buffer = buffer.astype(np.float32)

    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    vbo = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)

    glBufferData(
        GL_ARRAY_BUFFER,
        buffer.nbytes,
        buffer,
        GL_STATIC_DRAW
    )

    stride = buffer.itemsize * 5

    # posicao x y z
    glEnableVertexAttribArray(0)
    glVertexAttribPointer(
        0,
        3,
        GL_FLOAT,
        GL_FALSE,
        stride,
        ctypes.c_void_p(0)
    )

    # uv
    glEnableVertexAttribArray(1)
    glVertexAttribPointer(
        1,
        2,
        GL_FLOAT,
        GL_FALSE,
        stride,
        ctypes.c_void_p(buffer.itemsize * 3)
    )

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)

    textura = glGenTextures(1)
    load_texture(arquivo_tex, textura)

    return vao, num_vertices, textura

# CRIAR CHAO (geometria manual, sem OBJ)

def criar_chao():

    vertices = np.array([

        -50.0, 0.0, -50.0,   0.0,  0.0,
         50.0, 0.0, -50.0,  10.0,  0.0,
         50.0, 0.0,  50.0,  10.0, 10.0,

        -50.0, 0.0, -50.0,   0.0,  0.0,
         50.0, 0.0,  50.0,  10.0, 10.0,
        -50.0, 0.0,  50.0,   0.0, 10.0

    ], dtype=np.float32)

    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    vbo = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)

    glBufferData(
        GL_ARRAY_BUFFER,
        vertices.nbytes,
        vertices,
        GL_STATIC_DRAW
    )

    stride = 5 * 4

    glEnableVertexAttribArray(0)
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))

    glEnableVertexAttribArray(1)
    glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))

    glBindVertexArray(0)

    textura = glGenTextures(1)
    load_texture(ARQUIVO_TEX_CHAO, textura)

    return vao, textura

# SHADERS

def inicializa_shaders():

    global Shader_programm

    vertex_src = """

        #version 400

        layout(location = 0) in vec3 in_pos;
        layout(location = 1) in vec2 in_uv;

        uniform mat4 model;
        uniform mat4 view;
        uniform mat4 projection;

        out vec2 frag_uv;

        void main()
        {
            frag_uv = in_uv;

            gl_Position =
                projection *
                view *
                model *
                vec4(in_pos, 1.0);
        }

    """

    fragment_src = """

        #version 400

        in vec2 frag_uv;

        uniform sampler2D texture1;

        out vec4 FragColor;

        void main()
        {
            FragColor = texture(texture1, frag_uv);
        }

    """

    vertex_shader = OpenGL.GL.shaders.compileShader(
        vertex_src,
        GL_VERTEX_SHADER
    )

    fragment_shader = OpenGL.GL.shaders.compileShader(
        fragment_src,
        GL_FRAGMENT_SHADER
    )

    Shader_programm = OpenGL.GL.shaders.compileProgram(
        vertex_shader,
        fragment_shader
    )

# RENDER LOOP

def render_loop():

    # MATRIZ MODEL - CAVALO
    escala_cavalo = pyrr.matrix44.create_from_scale(
        Vector3([0.0025, 0.0025, 0.0025])
    )

    rotacao_cavalo_x = pyrr.matrix44.create_from_x_rotation(
        np.radians(90)
    )

    rotacao_cavalo_y = pyrr.matrix44.create_from_y_rotation(
        np.radians(360)
    )

    translacao_cavalo = pyrr.matrix44.create_from_translation(
        Vector3([-2000.0, -6300.0, -500])
    )

    model_cavalo = pyrr.matrix44.multiply(rotacao_cavalo_x, escala_cavalo)
    model_cavalo = pyrr.matrix44.multiply(rotacao_cavalo_y, model_cavalo)
    model_cavalo = pyrr.matrix44.multiply(translacao_cavalo, model_cavalo)


    # MATRIZES BASE CERCA
    # model_cerca_base         -> frente e fundo
    # model_cerca_base_lateral -> esquerda e direita

    escala_cerca = pyrr.matrix44.create_from_scale(
        Vector3([0.035, 0.035, 0.035])
    )

    rotacao_cerca_x = pyrr.matrix44.create_from_x_rotation(
        np.radians(90)
    )

    model_cerca_base = pyrr.matrix44.multiply(
        rotacao_cerca_x,
        escala_cerca
    )

    rotacao_cerca_y = pyrr.matrix44.create_from_y_rotation(
        np.radians(360)
    )

    model_cerca_base_lateral = pyrr.matrix44.multiply(
        rotacao_cerca_y,
        model_cerca_base
    )


    posicoes_cerca = [
        (Vector3([-300,  -8.0, -44]), model_cerca_base),          # frente
        (Vector3([600,  -8.0,  -44]), model_cerca_base),          # fundo
        (Vector3([-600, -8.0,  -44]), model_cerca_base_lateral),  # esquerda
        (Vector3([300,  -8.0,  -44]), model_cerca_base_lateral),  # direita
    ]

    # MATRIZ MODEL - CELEIRO

    escala_celeiro = pyrr.matrix44.create_from_scale(
        Vector3([2.5, 2.5, 2.5])
    )

    translacao_celeiro = pyrr.matrix44.create_from_translation(
        Vector3([-8.4, -0.5, 5.0])
    )

    model_celeiro = pyrr.matrix44.multiply(
        translacao_celeiro,
        escala_celeiro
    )

    # MATRIZ MODEL - TRATOR

    escala_trator = pyrr.matrix44.create_from_scale(
        Vector3([0.057, 0.057, 0.057])
    )

    translacao_trator = pyrr.matrix44.create_from_translation(
        Vector3([220.0, 10.0, 35.0])
    )

    model_trator = pyrr.matrix44.multiply(
        translacao_trator,
        escala_trator
    )
    
    # MATRIZ MODEL - PASSARO


    escala_passaro = pyrr.matrix44.create_from_scale(
        Vector3([0.10, 0.12, 0.12])
    )

    rotacao_passaro_x = pyrr.matrix44.create_from_x_rotation(
        np.radians(90)
    )

    rotacao_passaro_y = pyrr.matrix44.create_from_y_rotation(
        np.radians(0)
    )

    translacao_passaro = pyrr.matrix44.create_from_translation(
        Vector3([-130, -90, -13])
    )

    model_passaro = pyrr.matrix44.multiply(
        rotacao_passaro_x,
        escala_passaro
    )

    model_passaro = pyrr.matrix44.multiply(
        rotacao_passaro_y,
        model_passaro
    )

    model_passaro = pyrr.matrix44.multiply(
        translacao_passaro,
        model_passaro
    )
    
    # MATRIZ MODEL - PATO

    escala_pato = pyrr.matrix44.create_from_scale(
        Vector3([0.04, 0.04, 0.04])
    )

    rotacao_pato_x = pyrr.matrix44.create_from_x_rotation(
        np.radians(90)
    )

    rotacao_pato_y = pyrr.matrix44.create_from_y_rotation(
        np.radians(0)
    )

    translacao_pato = pyrr.matrix44.create_from_translation(
        Vector3([-615, -500, -35.3])
    )

    model_pato = pyrr.matrix44.multiply(
        rotacao_pato_x,
        escala_pato
    )

    model_pato = pyrr.matrix44.multiply(
        rotacao_pato_y,
        model_pato
    )

    model_pato = pyrr.matrix44.multiply(
        translacao_pato,
        model_pato
    )
        
    # MATRIZ MODEL - CHAO

    model_chao = pyrr.matrix44.create_from_translation(
        Vector3([0.0, -1.5, 0.0])
    )

    # MATRIZ MODEL - arvore

    escala_arvore = pyrr.matrix44.create_from_scale(
        Vector3([0.8, 0.8, 0.8])
    )
 
    rotacao_arvore_x = pyrr.matrix44.create_from_x_rotation(
        np.radians(-360)
    )
 
    model_arvore_base = pyrr.matrix44.multiply(
        rotacao_arvore_x,
        escala_arvore
    )
 
    posicoes_arvore = [
        Vector3([20.0, -1.8,  22.0]),   # canto frente esquerda
        Vector3([ -18.0, -1.8,  -22.0]),   # canto frente direita
        Vector3([-18.0, -1.8, 8.0]),   # canto fundo esquerda
        Vector3([ 18.0, -1.8, -12.0]),   # canto fundo direita
    ]
    
    # CONTROLE TEMPO

    last_time = glfw.get_time()

    base_speed = 10.0

    # LOOP PRINCIPAL

    while not glfw.window_should_close(Window):

        current_time = glfw.get_time()
        delta = current_time - last_time
        last_time = current_time
        vel = base_speed * delta

        if glfw.get_key(Window, glfw.KEY_W) == glfw.PRESS:
            cam.process_keyboard("FORWARD", vel)

        if glfw.get_key(Window, glfw.KEY_S) == glfw.PRESS:
            cam.process_keyboard("BACKWARD", vel)

        if glfw.get_key(Window, glfw.KEY_A) == glfw.PRESS:
            cam.process_keyboard("LEFT", vel)

        if glfw.get_key(Window, glfw.KEY_D) == glfw.PRESS:
            cam.process_keyboard("RIGHT", vel)

        glClearColor(0.53, 0.81, 0.92, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glUseProgram(Shader_programm)

        view = cam.get_view_matrix()

        projection = pyrr.matrix44.create_perspective_projection_matrix(
            45.0,
            WIDTH / HEIGHT,
            0.1,
            100.0
        )

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "view"),
            1, GL_FALSE, view
        )

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "projection"),
            1, GL_FALSE, projection
        )

        # ==================================================
        # DESENHA CHAO
        # ==================================================

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_chao
        )

        glBindVertexArray(vao_chao)
        glBindTexture(GL_TEXTURE_2D, textura_chao)
        glDrawArrays(GL_TRIANGLES, 0, 6)
        
        # DESENHA CELEIRO

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_celeiro
        )

        glBindVertexArray(vao_celeiro)
        glBindTexture(GL_TEXTURE_2D, textura_celeiro)
        glDrawArrays(GL_TRIANGLES, 0, num_vertices_celeiro)

        # DESENHA CAVALO

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_cavalo
        )

        glBindVertexArray(vao_cavalo)
        glBindTexture(GL_TEXTURE_2D, textura_cavalo)
        glDrawArrays(GL_TRIANGLES, 0, num_vertices_cavalo)

        # DESENHA TRATOR
    
        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_trator
        )

        glBindVertexArray(vao_trator)
        glBindTexture(GL_TEXTURE_2D, textura_trator)
        glDrawArrays(GL_TRIANGLES, 0, num_vertices_trator)

        # DESENHA PASSARO

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_passaro
        )
        
        glBindVertexArray(vao_passaro)
        glBindTexture(GL_TEXTURE_2D, textura_passaro)
        glDrawArrays(GL_TRIANGLES, 0, num_vertices_passaro)

        # DESENHA PATO

        glUniformMatrix4fv(
            glGetUniformLocation(Shader_programm, "model"),
            1, GL_FALSE, model_pato
        )
        
        glBindVertexArray(vao_pato)
        glBindTexture(GL_TEXTURE_2D, textura_pato)
        glDrawArrays(GL_TRIANGLES, 0, num_vertices_pato)

        # DESENHA 4 CERCAS AO REDOR DO CELEIRO

        for pos, base in posicoes_cerca:

            translacao = pyrr.matrix44.create_from_translation(pos)

            model_cerca_pos = pyrr.matrix44.multiply(
                translacao,
                base
            )

            glUniformMatrix4fv(
                glGetUniformLocation(Shader_programm, "model"),
                1, GL_FALSE, model_cerca_pos
            )

            glBindVertexArray(vao_cerca)
            glBindTexture(GL_TEXTURE_2D, textura_cerca)
            glDrawArrays(GL_TRIANGLES, 0, num_vertices_cerca)

        for pos in posicoes_arvore:
 
            translacao = pyrr.matrix44.create_from_translation(pos)
 
            model_arvore_pos = pyrr.matrix44.multiply(
                translacao,
                model_arvore_base
            )
 
            glUniformMatrix4fv(
                glGetUniformLocation(Shader_programm, "model"),
                1, GL_FALSE, model_arvore_pos
            )
 
            glBindVertexArray(vao_arvore)
            glBindTexture(GL_TEXTURE_2D, textura_arvore)
            glDrawArrays(GL_TRIANGLES, 0, num_vertices_arvore)
         
        # ATUALIZA JANELA

        glfw.swap_buffers(Window)
        glfw.poll_events()

    glfw.terminate()

# MAIN

def main():

    global vao_celeiro, num_vertices_celeiro, textura_celeiro
    global vao_cavalo,  num_vertices_cavalo,  textura_cavalo
    global vao_cerca,   num_vertices_cerca,   textura_cerca
    global vao_trator,  num_vertices_trator,  textura_trator
    global vao_arvore,  num_vertices_arvore,  textura_arvore
    global vao_passaro,  num_vertices_passaro,  textura_passaro
    global vao_pato,  num_vertices_pato,  textura_pato
    global vao_chao,    textura_chao

    inicializa_opengl()

    # CARREGA OBJETOS

    vao_celeiro, num_vertices_celeiro, textura_celeiro = carregar_objeto(
        ARQUIVO_OBJ_CELEIRO,
        ARQUIVO_TEX_CELEIRO
    )

    vao_cavalo, num_vertices_cavalo, textura_cavalo = carregar_objeto(
        ARQUIVO_OBJ_CAVALO,
        ARQUIVO_TEX_CAVALO
    )

    vao_cerca, num_vertices_cerca, textura_cerca = carregar_objeto(
        ARQUIVO_OBJ_CERCA,
        ARQUIVO_TEX_CERCA
    )

    vao_trator, num_vertices_trator, textura_trator = carregar_objeto(
        ARQUIVO_OBJ_TRATOR,
        ARQUIVO_TEX_TRATOR
    )
    
    vao_arvore, num_vertices_arvore, textura_arvore = carregar_objeto(
        ARQUIVO_OBJ_ARVORE,
        ARQUIVO_TEX_ARVORE
    )
    
    vao_passaro,  num_vertices_passaro,  textura_passaro = carregar_objeto(
        ARQUIVO_OBJ_PASSARO,
        ARQUIVO_TEX_PASSARO
    )
    
    vao_pato,  num_vertices_pato, textura_pato = carregar_objeto(
        ARQUIVO_OBJ_PATO,
        ARQUIVO_TEX_PATO
    )

    # CRIA CHAO (geometria manual)
    vao_chao, textura_chao = criar_chao()

    # SHADERS
    inicializa_shaders()

    # LOOP RENDERIZACAO
    render_loop()


if __name__ == "__main__":

    main()


# ==========================================================
# FLUXO GERAL DA APLICACAO
# ==========================================================
#
# main()
#   1) inicializa_opengl()     - GLFW, janela, callbacks
#   2) carregar_objeto(x4)     - celeiro, cavalo, cerca, trator, passaroo, pato, arvore
#   3) criar_chao()            - geometria manual, sem OBJ
#   4) inicializa_shaders()    - vertex + fragment
#   5) render_loop()
#
# render_loop():
#   enquanto janela aberta:
#     - WASD move camera
#     - limpa tela
#     - envia view + projection
#     - desenha chao
#     - desenha objs
#     - swap_buffers + poll_events
#
# ==========================================================