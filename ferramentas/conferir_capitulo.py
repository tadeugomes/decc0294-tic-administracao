"""Gera um capítulo sozinho numa pasta temporária e confere telas, imagens e links.

Uso: python ferramentas/conferir_capitulo.py <slug> <pasta-de-trabalho>
Não toca em docs/ nem no restante do projeto, então vários capítulos podem ser conferidos ao mesmo tempo.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from renderizar import compactar  # noqa: E402


def _criar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def folhas(telas):
    """Junta as telas em folhas de contato de seis."""
    arquivos = sorted(glob.glob(str(telas / "s*.png")))
    for k in range(0, len(arquivos), 6):
        grupo = arquivos[k:k + 6]
        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for f in grupo:
            args += ["-i", f]
        posicoes = ["0_0", "w0_0", "0_h0", "w0_h0", "0_h0+h0", "w0_h0+h0"][:len(grupo)]
        filtro = (f"xstack=inputs={len(grupo)}:layout={'|'.join(posicoes)}:fill=black,scale=1600:-1"
                  if len(grupo) > 1 else "scale=800:-1")
        destino = telas / f"folha{k // 6 + 1}.png"
        subprocess.run(args + ["-filter_complex", filtro, "-frames:v", "1", str(destino)], check=True)
        print("folha:", destino)


def main():
    slug, trabalho = sys.argv[1], Path(sys.argv[2]).resolve()
    copia, telas = Path(tempfile.mkdtemp(prefix="cap-", dir=_criar(trabalho))), trabalho / "telas"
    shutil.rmtree(telas, ignore_errors=True)
    telas.mkdir(parents=True, exist_ok=True)
    for pasta in ("tema", "midia", "dados", "desafios", "capitulos"):
        if (RAIZ / pasta).exists():
            shutil.copytree(RAIZ / pasta, copia / pasta, ignore=shutil.ignore_patterns("*.qmd", "__pycache__"))
    for arquivo in ["_quarto.yml", "index.qmd"]:
        shutil.copy(RAIZ / arquivo, copia / arquivo)
    for arquivo in (RAIZ / "capitulos").glob("*.qmd"):
        if arquivo.stem == slug or arquivo.stem.startswith(f"_{slug}") or arquivo.name == "_simulador.qmd":
            shutil.copy(arquivo, copia / "capitulos" / arquivo.name)

    livro = (RAIZ / "_quarto-livro.yml").read_text(encoding="utf-8")
    livro = re.sub(r"(?s)  chapters:\n.*?\n  search:", f"  chapters:\n    - index.qmd\n    - capitulos/{slug}.qmd\n  search:", livro)
    (copia / "_quarto-livro.yml").write_text(livro, encoding="utf-8")
    shutil.copy(RAIZ / "_quarto-slides.yml", copia / "_quarto-slides.yml")

    texto = "".join(f.read_text(encoding="utf-8") for f in (copia / "capitulos").glob("*.qmd"))
    for desafio in (copia / "desafios").iterdir():
        if desafio.is_dir():
            compactar(desafio)
    faltando = sorted({c for c in re.findall(r'(?:\]\(|src="|poster="|image: )(\.\./[^)"\s#]+)', texto)
                       if not c.startswith("../apresentacao") and not (copia / "capitulos" / c).exists()})
    print("arquivos citados que faltam:", faltando or "nenhum")

    for perfil in ("livro", "slides"):
        r = subprocess.run(["quarto", "render", "--profile", perfil], cwd=copia, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"quarto ({perfil}) falhou:\n{r.stderr[-3000:]}")
        if "SCSSParsing" in r.stderr or "WARN" in r.stderr:
            print(r.stderr[-800:])

    raiz_npm = os.path.join(os.environ.get("APPDATA", ""), "npm", "node_modules")
    modulos = os.environ.get("NODE_PATH") or os.path.join(raiz_npm, "@executeautomation", "playwright-mcp-server", "node_modules")
    subprocess.run(["node", str(RAIZ / "ferramentas" / "telas.js"), copia.as_posix(), slug, telas.as_posix()],
                   env={**os.environ, "NODE_PATH": modulos}, check=True)
    folhas(telas)
    print("livro:", telas / "livro.png")
    subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "verificar.py")])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    main()
