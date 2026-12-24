"""Objetos, cores, câmera e animação comuns às cenas do livro.

A cor diz quem age: azul é a máquina, âmbar é a pessoa, coral é risco, verde é conferido.
"""
import bpy, math, sys
from mathutils import Vector

FPS = 24
CORES = {"fundo": "#eef1f4", "piso": "#dfe4ec", "tinta": "#14213d", "folha": "#ffffff",
         "maquina": "#2f5bea", "pessoa": "#e09a12", "risco": "#d9482b", "ok": "#0f8a74",
         "cinza": "#97a1b5"}
_materiais = {}


def linear(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def material(nome, brilho=0.0):
    chave = (nome, brilho)
    if chave not in _materiais:
        m = bpy.data.materials.new(f"{nome}-{brilho}")
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = linear(CORES[nome])
        p.inputs["Roughness"].default_value = 0.7
        p.inputs["Emission Color"].default_value = linear(CORES[nome])
        p.inputs["Emission Strength"].default_value = brilho
        _materiais[chave] = m
    return _materiais[chave]


def nova_cena(segundos):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _materiais.clear()
    cena = bpy.context.scene
    cena.render.engine = "BLENDER_EEVEE"
    cena.render.resolution_x, cena.render.resolution_y = 1280, 720
    cena.render.fps = FPS
    cena.frame_start, cena.frame_end = 1, int(segundos * FPS)
    cena.view_settings.view_transform = "Standard"
    cena.eevee.taa_render_samples = 12
    mundo = bpy.data.worlds.new("mundo")
    cena.world = mundo
    mundo.use_nodes = True
    fundo = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    fundo.inputs["Color"].default_value = linear(CORES["fundo"])
    fundo.inputs["Strength"].default_value = 1.0

    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy, sol.angle = 1.1, math.radians(12)
    o = bpy.data.objects.new("sol", sol)
    o.rotation_euler = (math.radians(38), math.radians(-18), 0)
    cena.collection.objects.link(o)

    cam = bpy.data.cameras.new("camera")
    cam.type, cam.ortho_scale = "ORTHO", 16.4
    c = bpy.data.objects.new("camera", cam)
    c.rotation_euler = (math.radians(58), 0, 0)
    d = Vector((0, -math.sin(math.radians(58)), math.cos(math.radians(58))))
    c.location = d * 30
    cena.collection.objects.link(c)
    cena.camera = c
    return cena


def _objeto(nome, malha, mat, pai=None):
    o = bpy.data.objects.new(nome, malha)
    if mat:
        o.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    if pai:
        o.parent = pai
    return o


def vazio(nome, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nome, None)
    o.location = pos
    bpy.context.scene.collection.objects.link(o)
    return o


def caixa(dim, pos=(0, 0, 0), cor="maquina", pai=None, raio=0.08, brilho=0.0):
    x, y, z = (d / 2 for d in dim)
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    malha = bpy.data.meshes.new("caixa")
    malha.from_pydata(v, [], f)
    o = _objeto("caixa", malha, material(cor, brilho), pai)
    o.location = pos
    if raio:
        m = o.modifiers.new("chanfro", "BEVEL")
        m.width, m.segments = min(raio, min(dim) / 2.2), 3
    return o


def cilindro(raio, altura, pos=(0, 0, 0), cor="maquina", pai=None, lados=48, brilho=0.0):
    pts = [(raio * math.cos(2 * math.pi * i / lados), raio * math.sin(2 * math.pi * i / lados)) for i in range(lados)]
    v = [(a, b, -altura / 2) for a, b in pts] + [(a, b, altura / 2) for a, b in pts]
    f = [tuple(reversed(range(lados))), tuple(range(lados, 2 * lados))]
    f += [(i, (i + 1) % lados, (i + 1) % lados + lados, i + lados) for i in range(lados)]
    malha = bpy.data.meshes.new("cilindro")
    malha.from_pydata(v, [], f)
    o = _objeto("cilindro", malha, material(cor, brilho), pai)
    o.location = pos
    return o


def esfera(raio, pos=(0, 0, 0), cor="pessoa", pai=None, brilho=0.0):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=raio)
    malha = bpy.data.meshes.new("esfera")
    bm.to_mesh(malha)
    bm.free()
    for p in malha.polygons:
        p.use_smooth = True
    o = _objeto("esfera", malha, material(cor, brilho), pai)
    o.location = pos
    return o


def texto(frase, pos, tamanho=0.6, cor="tinta", pai=None, negrito=True):
    """Texto voltado para a câmera."""
    c = bpy.data.curves.new("texto", "FONT")
    c.body, c.size = frase, tamanho
    c.align_x, c.align_y = "CENTER", "CENTER"
    if negrito:
        c.offset = tamanho * 0.012
    o = _objeto("texto", c, material(cor, 0.0), pai)
    o.location = pos
    o.rotation_euler = (math.radians(58), 0, 0)
    o.visible_shadow = False
    return o


def pessoa(pos):
    g = vazio("pessoa", pos)
    cilindro(0.42, 0.9, (0, 0, 0.45), "pessoa", g)
    esfera(0.42, (0, 0, 0.9), "pessoa", g)
    esfera(0.33, (0, 0, 1.62), "pessoa", g)
    return g


def modelo(pos):
    g = vazio("modelo", pos)
    caixa((1.4, 1.4, 1.2), (0, 0, 0.75), "maquina", g, raio=0.3)
    for dx in (-0.28, 0.28):
        esfera(0.12, (dx, -0.72, 0.9), "folha", g, brilho=0.4)
    return g


def folha(pos, cor="folha", risco_texto="cinza"):
    g = vazio("folha", pos)
    caixa((0.85, 1.05, 0.06), (0, 0, 0), cor, g, raio=0.02)
    for i, largura in enumerate((0.6, 0.6, 0.45, 0.6)):
        caixa((largura, 0.07, 0.02), (-(0.6 - largura) / 2, 0.3 - i * 0.2, 0.045), risco_texto, g, raio=0)
    return g


def pasta(pos):
    g = vazio("pasta", pos)
    caixa((2.6, 2.0, 0.12), (0, 0, 0.06), "cinza", g)
    caixa((2.6, 0.14, 0.75), (0, 0.95, 0.45), "cinza", g)
    caixa((0.9, 0.14, 0.22), (-0.8, 0.95, 0.9), "cinza", g)
    return g


def seg(s):
    return max(1, int(round(s * FPS)))


def mover(obj, quando, pos):
    obj.location = pos
    obj.keyframe_insert("location", frame=seg(quando))


def trajeto(obj, inicio, fim, a, b, altura=1.2):
    """Leva o objeto de a até b em arco."""
    meio = (Vector(a) + Vector(b)) / 2 + Vector((0, 0, altura))
    mover(obj, inicio, a)
    mover(obj, (inicio + fim) / 2, meio)
    mover(obj, fim, b)


def _todos(obj):
    yield obj
    for filho in obj.children:
        yield from _todos(filho)


def visivel(obj, de=0.0, ate=None):
    """Mostra o objeto (e filhos) apenas no intervalo dado, em segundos."""
    for o in _todos(obj):
        def chave(quadro, ver):
            o.hide_render = not ver
            o.hide_viewport = not ver
            o.keyframe_insert("hide_render", frame=quadro)
            o.keyframe_insert("hide_viewport", frame=quadro)
        if seg(de) > 1:
            chave(1, False)
        chave(seg(de), True)
        if ate is not None:
            chave(seg(ate), False)


def pulsar(obj, quando, fator=1.18, duracao=0.6):
    for t, e in ((quando, 1.0), (quando + duracao / 2, fator), (quando + duracao, 1.0)):
        obj.scale = (e, e, e)
        obj.keyframe_insert("scale", frame=seg(t))


def renderizar(destino):
    """Com --quadros 1,50 grava apenas esses quadros; sem, grava a sequência inteira."""
    cena = bpy.context.scene
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cena.render.image_settings.file_format = "PNG"
    if args and args[0] == "--quadros":
        for q in map(int, args[1].split(",")):
            cena.frame_set(q)
            cena.render.filepath = f"{destino}/q{q:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        cena.render.filepath = f"{destino}/q"
        bpy.ops.render.render(animation=True)
