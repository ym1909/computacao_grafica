# ==========================================================
# ObjLoaderSimple.py
# ==========================================================
#
# Loader simples de arquivos .OBJ
#
# O formato OBJ e um formato de modelos 3D
# muito utilizado em computacao grafica.
#
# Ele armazena:
#
# - vertices (v)
# - coordenadas de textura (vt)
# - normais (vn)
# - faces (f)
#
# Neste loader iremos utilizar apenas:
#
# - v  = posicao dos vertices
# - vt = coordenadas UV da textura
# - f  = faces do objeto
#
# O objetivo deste codigo e:
#
# 1) Ler arquivo .OBJ
# 2) Extrair vertices e UVs
# 3) Converter faces em triangulos
# 4) Montar buffer final para OpenGL
#
# CORRECAO: agora suporta os 3 formatos de face:
#
#   f v/vt/vn  (padrao, com UV)
#   f v//vn    (sem UV)
#   f v        (so vertice)
#
# Quando nao ha UV, usa (0.0, 0.0) como fallback.
#
# ==========================================================

import numpy as np


class ObjLoaderSimple:


    # ======================================================
    # METODO ESTATICO
    # ======================================================

    @staticmethod
    def load_obj(filename):


        # ==================================================
        # LISTAS PRINCIPAIS
        # ==================================================

        vertices = []

        textures = []

        faces = []


        # ==================================================
        # ABRE ARQUIVO OBJ
        # ==================================================

        with open(filename, "r") as file:


            for line in file:


                values = line.split()


                # ==================================================
                # IGNORA LINHAS VAZIAS
                # ==================================================

                if len(values) == 0:

                    continue


                # ======================================================
                # VERTICES
                # ======================================================

                if values[0] == "v":

                    vertex = [
                        float(values[1]),
                        float(values[2]),
                        float(values[3])
                    ]

                    vertices.append(vertex)


                # ======================================================
                # UV (TEXTURA)
                # ======================================================

                elif values[0] == "vt":

                    texcoord = [
                        float(values[1]),
                        float(values[2])
                    ]

                    textures.append(texcoord)


                # ======================================================
                # FACES
                # ======================================================
                #
                # Suporta tres formatos:
                #
                # f v/vt/vn  -> vals = ["v", "vt", "vn"]
                # f v//vn    -> vals = ["v", "",   "vn"]
                # f v        -> vals = ["v"]
                #
                # Quando vt esta ausente ou vazio,
                # usa UV (0.0, 0.0) como fallback.
                #
                # ======================================================

                elif values[0] == "f":

                    face = []

                    for v in values[1:]:

                        vals = v.split('/')

                        # indice do vertice (OBJ comeca em 1)
                        v_idx = int(vals[0]) - 1

                        # ==================================================
                        # INDICE UV - CORRIGIDO
                        # ==================================================
                        #
                        # Antes:
                        #   vt_idx = int(vals[1]) - 1
                        #   -> quebrava com vals[1] == ""
                        #
                        # Agora:
                        #   verifica se vals[1] existe e nao e vazio
                        #   se nao houver UV, usa None como marcador
                        # ==================================================

                        if len(vals) >= 2 and vals[1] != "":

                            vt_idx = int(vals[1]) - 1

                        else:

                            # sem UV no OBJ: marca como None
                            vt_idx = None

                        face.append((v_idx, vt_idx))


                    # ==================================================
                    # TRIANGULIZACAO (fan triangulation)
                    # ==================================================

                    for i in range(1, len(face) - 1):

                        faces.append(face[0])
                        faces.append(face[i])
                        faces.append(face[i + 1])


        # ==================================================
        # BUFFER FINAL OPENGL
        # ==================================================
        #
        # Monta buffer:  x y z u v
        #
        # Se nao houver UV no OBJ, usa (0.0, 0.0)
        # ==================================================

        buffer = []

        for face in faces:

            v_idx, vt_idx = face

            vertex = vertices[v_idx]

            # ==================================================
            # USA UV SE EXISTIR, SENAO FALLBACK (0, 0)
            # ==================================================

            if vt_idx is not None and vt_idx < len(textures):

                texcoord = textures[vt_idx]

            else:

                texcoord = [0.0, 0.0]

            buffer.extend(vertex)
            buffer.extend(texcoord)


        # ==================================================
        # CONVERTE PARA NUMPY float32
        # ==================================================

        buffer = np.array(buffer, dtype=np.float32)


        # ==================================================
        # QUANTIDADE DE VERTICES
        # ==================================================
        #
        # cada vertice = x y z u v = 5 floats
        # ==================================================

        num_vertices = len(buffer) // 5


        return buffer, num_vertices