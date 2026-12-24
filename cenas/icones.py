"""Gera midia/icones/<nome>.png, com fundo transparente, para cada objeto do vocabulário."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from comum import nova_cena
from objetos import ICONES

cena = nova_cena(0, largura=420, altura=420, transparente=True, amostras=32)
cam = cena.camera
cam.rotation_euler = (math.radians(68), 0, math.radians(24))
rot = cam.rotation_euler.to_matrix()
grupos = {nome: f((0, 0, 0)) for nome, f in ICONES.items()}


def partes(o):
    yield o
    for filho in o.children:
        yield from partes(filho)


def mostrar(nome):
    for n, g in grupos.items():
        for o in partes(g):
            o.hide_render = o.hide_viewport = n != nome


destino = os.environ["SAIDA"]
escolhidos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(ICONES)
for nome in escolhidos:
    mostrar(nome)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in partes(grupos[nome]):
        if o.type in ("MESH", "CURVE", "FONT"):
            # o bound_box de curvas não considera a espessura; a malha gerada, sim
            e = o.evaluated_get(dg)
            malha = e.to_mesh()
            pts += [rot.transposed() @ (e.matrix_world @ v.co) for v in malha.vertices]
            e.to_mesh_clear()
    minimo = [min(p[i] for p in pts) for i in range(3)]
    maximo = [max(p[i] for p in pts) for i in range(3)]
    centro = Vector(((minimo[0] + maximo[0]) / 2, (minimo[1] + maximo[1]) / 2, maximo[2] + 20))
    cam.location = rot @ centro
    cam.data.ortho_scale = max(maximo[0] - minimo[0], maximo[1] - minimo[1]) * 1.08
    cena.render.image_settings.file_format = "PNG"
    cena.render.image_settings.color_mode = "RGBA"
    cena.render.filepath = f"{destino}/{nome}.png"
    bpy.ops.render.render(write_still=True)
