"""Gera o livro e a apresentação em docs/, na ordem certa.

Uso: python renderizar.py
"""
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


# porta de entrada do site; o Quarto apaga o index.html da raiz a cada geração
ENTRADA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=docs/index.html">
<title>Tecnologia, dados e IA na gestão</title>
</head>
<body><p><a href="docs/index.html">Abrir o livro</a></p></body>
</html>
"""


def compactar(pasta):
    """Zip reproduzível: datas fixas, para o arquivo só mudar quando o conteúdo mudar."""
    destino = pasta.with_suffix(".zip")
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for arquivo in sorted(pasta.iterdir()):
            if arquivo.is_file() and arquivo.name != "comparativo.csv":
                info = zipfile.ZipInfo(f"{pasta.name}/{arquivo.name}", (2000, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, arquivo.read_bytes())


def main():
    subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "verificar.py")], check=True)
    for desafio in sorted((RAIZ / "desafios").iterdir()):
        if desafio.is_dir():
            compactar(desafio)
    # o livro vem primeiro: ele limpa docs/ antes de a apresentação entrar em docs/apresentacao
    for perfil in ("livro", "slides"):
        subprocess.run(["quarto", "render", "--profile", perfil], cwd=RAIZ, check=True)
    (RAIZ / "index.html").write_text(ENTRADA, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
