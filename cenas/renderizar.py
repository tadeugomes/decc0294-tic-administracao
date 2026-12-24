"""Renderiza as cenas com o Blender e monta os vídeos com o ffmpeg.

Uso: python cenas/renderizar.py [nome-da-cena]
O Blender é procurado na variável BLENDER, no PATH e na pasta de programas do usuário.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# nome do vídeo: (script, segundo usado como imagem fixa)
CENAS = {"conversa-e-agente": ("conversa_e_agente.py", 13.5),
         "ciclo-do-agente": ("ciclo_do_agente.py", 14.0)}
FPS = 24


def blender():
    base = os.environ.get("LOCALAPPDATA", "")
    achados = sorted(glob.glob(os.path.join(base, "Programs", "Blender", "*", "blender.exe")))
    caminho = os.environ.get("BLENDER") or shutil.which("blender") or (achados[-1] if achados else None)
    if not caminho:
        sys.exit("Blender não encontrado. Defina a variável BLENDER com o caminho do executável.")
    return caminho


def main():
    for nome in sys.argv[1:] or CENAS:
        script, fixo = CENAS[nome]
        with tempfile.TemporaryDirectory() as quadros:
            subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1",
                            "-P", str(RAIZ / "cenas" / script)],
                           env={**os.environ, "SAIDA": quadros}, check=True, stdout=subprocess.DEVNULL)
            video = RAIZ / "midia" / f"{nome}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                            "-i", f"{quadros}/q%04d.png", "-c:v", "libx264", "-crf", "24",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{quadros}/q{int(fixo * FPS):04d}.png",
                            "-q:v", "3", str(RAIZ / "midia" / f"{nome}.jpg")], check=True)
            print(f"{video.name}: {video.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
