"""Recusa, no texto do livro, o que prende o material a um semestre, a uma turma ou a uma versão."""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGRAS = {
    "marcação de tempo ou de turma": r"\b(encontros?|minutos?|semestre|aula passada|próxima aula|nesta aula|turma)\b",
    "nota para o professor": r"\b(professora?|docente)\b",
    "nome ou versão de modelo": r"\b(GPT|Gemini|Claude|Opus|Sonnet|Haiku|Llama)\b",
}


def main():
    falhas = []
    for arquivo in [RAIZ / "index.qmd", *sorted((RAIZ / "capitulos").glob("*.qmd"))]:
        # o apêndice de estado atual é o único lugar onde nomes e versões de modelos aparecem
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            for motivo, padrao in REGRAS.items():
                if arquivo.name == "estado-atual.qmd" and motivo == "nome ou versão de modelo":
                    continue
                achado = re.search(padrao, linha, re.I)
                if achado:
                    falhas.append(f"{arquivo.relative_to(RAIZ)}:{n}: {motivo}: {achado.group(0)!r}")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(falhas) or "Texto sem marcação de tempo, nota ao professor ou nome de modelo.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
