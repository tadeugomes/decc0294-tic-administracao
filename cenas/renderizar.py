"""Renderiza ícones, capas e animações.

Uso: python cenas/renderizar.py [nomes...]      (sem nomes, gera o que estiver faltando)
     python cenas/renderizar.py --tudo          (refaz tudo)

Cada script desta pasta é uma cena: `capa_x.py` vira midia/capas/x.jpg e os demais viram
midia/<nome-com-hifens>.mp4 e .jpg. O Blender é procurado em BLENDER, no PATH e na pasta de programas.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BIBLIOTECA = {"comum", "objetos", "icones", "renderizar"}
FPS = 24


def blender():
    base = os.environ.get("LOCALAPPDATA", "")
    achados = sorted(glob.glob(os.path.join(base, "Programs", "Blender", "*", "blender.exe")))
    caminho = os.environ.get("BLENDER") or shutil.which("blender") or (achados[-1] if achados else None)
    if not caminho:
        sys.exit("Blender não encontrado. Defina a variável BLENDER com o caminho do executável.")
    return caminho


def rodar(script, saida, extras=()):
    subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(script),
                    *(["--", *extras] if extras else [])],
                   env={**os.environ, "SAIDA": saida}, check=True, stdout=subprocess.DEVNULL)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def destino(nome):
    if nome == "icones":
        return RAIZ / "midia" / "icones" / "modelo.png"
    if nome.startswith("capa_"):
        return RAIZ / "midia" / "capas" / f"{nome[5:].replace('_', '-')}.jpg"
    return RAIZ / "midia" / f"{nome.replace('_', '-')}.mp4"


def gerar(nome):
    script = RAIZ / "cenas" / f"{nome}.py"
    saida = destino(nome)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as quadros:
        if nome == "icones":
            rodar(script, str(saida.parent))
        elif nome.startswith("capa_"):
            rodar(script, quadros)
            ffmpeg("-i", f"{quadros}/q0001.png", "-q:v", "3", str(saida))
        else:
            rodar(script, quadros)
            ffmpeg("-framerate", str(FPS), "-i", f"{quadros}/q%04d.png", "-c:v", "libx264", "-crf", "24",
                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(saida))
            total = len(list(Path(quadros).glob("q*.png")))
            ffmpeg("-i", f"{quadros}/q{max(1, total - 12):04d}.png", "-q:v", "3", str(saida.with_suffix(".jpg")))
    print(f"{saida.relative_to(RAIZ)}: ok", flush=True)


def main():
    todos = ["icones"] + sorted(p.stem for p in (RAIZ / "cenas").glob("*.py") if p.stem not in BIBLIOTECA)
    args = sys.argv[1:]
    if args == ["--tudo"]:
        nomes = todos
    else:
        nomes = args or [n for n in todos if not destino(n).exists()]
    falhas = []
    for nome in nomes:
        try:
            gerar(nome)
        except subprocess.CalledProcessError as erro:
            falhas.append(nome)
            print(f"{nome}: falhou ({erro.returncode})", flush=True)
    sys.exit(f"Falharam: {', '.join(falhas)}" if falhas else 0)


if __name__ == "__main__":
    main()
