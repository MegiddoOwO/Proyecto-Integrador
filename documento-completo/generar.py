#!/usr/bin/env python3
"""Genera las partes del documento completo (documento-completo.tex).

Toma de otros archivos lo que no puede cargarse tal cual con \\input:

- El cuerpo del plan integral, del PERT con COCOMO y de la documentación del
  sistema, que son documentos con su propio preámbulo y portada.
- La propuesta de base de datos de 61 tablas (copia del Google Doc en
  fuentes/base-datos-propuesta.md), convertida de Markdown a LaTeX.
- El modelo de datos implementado, leído del servidor de escanea-y-entra.
- Las decisiones de arquitectura, el glosario y las reglas del TESCHA del
  repositorio del sistema.

Uso, desde la raíz del repositorio o desde esta carpeta:

    python3 documento-completo/generar.py [--sistema RUTA_A_ESCANEA_Y_ENTRA]

Sin el repositorio del sistema, conserva las partes que ya existen y avisa.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
PARTES = AQUI / "partes"

# --------------------------------------------------------------------------
# Cuerpos de los documentos aparte


def cuerpo(ruta: Path) -> str:
    """Texto entre el índice y las referencias de un documento independiente."""
    texto = ruta.read_text(encoding="utf-8")
    texto = texto[texto.index("\\begin{document}"):]
    inicio = texto.index("\\tableofcontents") + len("\\tableofcontents")
    texto = texto[inicio:]
    # Las referencias van juntas al final del documento completo.
    fin = min(texto.find(m) for m in ("\\printbibliography", "\\section{Referencias}", "\\pagina{Referencias}",
                                       "\\end{document}") if m in texto)
    texto = texto[:fin]
    return texto.lstrip().removeprefix("\\clearpage").lstrip()


def prefijar_etiquetas(texto: str, prefijo: str) -> str:
    """Evita etiquetas repetidas entre documentos que se escribieron por separado."""
    texto = re.sub(r"\\(label|ref|pageref)\{(?!" + prefijo + r")", lambda m: f"\\{m.group(1)}{{{prefijo}", texto)
    # Segundo argumento de \titulotabla{título}{etiqueta} (PERT).
    texto = re.sub(r"(\\titulotabla\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})\{(?!" + prefijo + r")", r"\1{" + prefijo, texto)
    return texto


def rutas(texto: str, carpeta: str) -> str:
    """\\filas usa el \\input primitivo, que no busca en \\input@path: se le pone la carpeta."""
    return re.sub(r"\\filas\{(?!\.\./)", f"\\\\filas{{../{carpeta}/", texto)


def incorporar_entradas(texto: str, carpeta: Path) -> str:
    """Pega el contenido de cada \\input local para que sus etiquetas también lleven el prefijo."""
    def pegar(m):
        ruta = carpeta / m.group(1)
        if ruta.suffix != ".tex":
            ruta = ruta.with_suffix(".tex")
        if not ruta.exists():
            return m.group(0)
        return incorporar_entradas(ruta.read_text(encoding="utf-8"), carpeta)  # LaTeX resuelve desde donde compila
    return re.sub(r"\\input\{([^}]+)\}", pegar, texto)


def documento_aparte(origen: Path, destino: str, prefijo: str, nota: str) -> None:
    texto = incorporar_entradas(cuerpo(origen), origen.parent)
    texto = rutas(texto, origen.parent.name)
    texto = prefijar_etiquetas(texto, prefijo)
    # Cada documento tenía su propia primera mención del plantel.
    texto = "\\global\\plantelfalse\n" + texto
    escribir(destino, f"% Generado por generar.py desde {origen.relative_to(RAIZ)}. {nota}\n" + texto)


# --------------------------------------------------------------------------
# Markdown a LaTeX (lo necesario para estos documentos)

ESPECIALES = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
              "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def escapar(texto: str) -> str:
    return "".join(ESPECIALES.get(c, c) for c in texto)


def limpiar_google(texto: str) -> str:
    """Quita los escapes que agrega la exportación de Google Docs."""
    texto = texto.replace("\\\\\\_", "_").replace("\\_", "_").replace("\\*", "*")
    texto = texto.replace("\\<", "<").replace("\\>", ">").replace("\\#", "#")
    return texto


def en_linea(texto: str) -> str:
    """Código, negritas, cursivas y enlaces dentro de un renglón."""
    partes = re.split(r"(`[^`]+`)", texto)
    salida = []
    for p in partes:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            salida.append(r"\cod{" + escapar(p[1:-1]).replace(r"\_", r"\_\allowbreak{}").replace("/", r"/\allowbreak{}") + "}")
            continue
        p = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", p)          # enlaces: solo el texto
        p = escapar(p)
        p = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", p)
        p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\\textit{\1}", p)
        p = p.replace("<", r"\textless{}").replace(">", r"\textgreater{}")
        salida.append(p)
    return "".join(salida)


def anchos(filas: list[list[str]], total: float = 15.6) -> list[float]:
    """Reparte el ancho según el texto, sin bajar del ancho de la palabra más larga."""
    n = len(filas[0])
    cm = 0.2                                        # ancho aproximado de un carácter en \\small
    def palabras(t):
        return re.sub(r"[`*]", "", t).split() or [""]
    minimo = [max(len(p) for f in filas if i < len(f) for p in palabras(f[i])) * cm + 0.3 for i in range(n)]
    largos = [max(8, min(60, max(len(f[i]) for f in filas if i < len(f)))) for i in range(n)]
    w = [total * l / sum(largos) for l in largos]
    for _ in range(n):                              # sube las angostas y descuenta de las demás
        falta = sum(max(0, minimo[i] - w[i]) for i in range(n))
        if falta <= 0:
            break
        libres = [i for i in range(n) if w[i] > minimo[i]]
        holgura = sum(w[i] - minimo[i] for i in libres)
        w = [max(w[i], minimo[i]) if i not in libres else w[i] - falta * (w[i] - minimo[i]) / holgura
             for i in range(n)]
    return [round(x - 0.25, 2) for x in w]


def tabla(filas: list[list[str]], titulo: str | None) -> str:
    filas = [f for f in filas if not all(re.fullmatch(r":?-+:?", c.strip()) or not c.strip() for c in f)]
    if not filas:
        return ""
    cab, cuerpo_ = filas[0], filas[1:]
    n = len(cab)
    cuerpo_ = [(f + [""] * n)[:n] for f in cuerpo_]
    w = anchos([cab] + cuerpo_)
    cols = "@{}" + "".join(f"P{{{x}cm}}" for x in w) + "@{}"
    lineas = [r"{\small\setstretch{1.05}", r"\begin{longtable}{" + cols + "}"]
    if titulo:
        lineas.append(r"\caption{" + titulo + r"}\\")
    lineas += [r"\toprule", " & ".join(r"\textbf{" + en_linea(c.strip("* ")) + "}" for c in cab) + r" \\",
               r"\midrule", r"\endhead", r"\bottomrule", r"\endfoot"]
    for f in cuerpo_:
        lineas.append(" & ".join(en_linea(c.strip()) for c in f) + r" \\")
    lineas += [r"\end{longtable}}"]
    if not titulo:
        # longtable cuenta una tabla aunque no lleve título.
        lineas.append(r"\addtocounter{table}{-1}")
    lineas.append("")
    return "\n".join(lineas)


def celdas(linea: str) -> list[str]:
    linea = linea.strip()
    if linea.startswith("|"):
        linea = linea[1:]
    if linea.endswith("|"):
        linea = linea[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", linea)]


def markdown(texto: str, nivel: int = 0, saltar_titulo: bool = True, numerado: bool = True) -> str:
    """nivel: 0 hace de # un \\section; 1, un \\subsection; etc."""
    niveles = ["section", "subsection", "subsubsection", "paragraph", "paragraph", "paragraph"]
    salida: list[str] = []
    renglones = texto.splitlines()
    i = 0
    pila: list[tuple[int, str]] = []          # (sangría, entorno) de las listas abiertas
    parrafo: list[str] = []
    primer_titulo = True

    def cerrar_parrafo():
        if parrafo:
            salida.append(en_linea(" ".join(s.strip() for s in parrafo)) + "\n")
            parrafo.clear()

    def cerrar_listas(hasta: int = -1):
        while pila and pila[-1][0] > hasta:
            salida.append(f"\\end{{{pila.pop()[1]}}}")

    while i < len(renglones):
        r = renglones[i]
        s = r.strip()
        if not s or s == "<!-- end list -->":
            cerrar_parrafo()
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            cerrar_parrafo(); cerrar_listas()
            if primer_titulo and saltar_titulo and len(m.group(1)) == 1:
                primer_titulo = False
                i += 1
                continue
            primer_titulo = False
            titulo = en_linea(m.group(2).replace("**", "").strip())
            k = min(len(m.group(1)) - 1 + nivel, len(niveles) - 1)
            salida.append(f"\\{niveles[k]}{'' if numerado else '*'}{{{titulo}}}")
            i += 1
            continue
        if s.startswith("|"):
            cerrar_parrafo(); cerrar_listas()
            filas = []
            while i < len(renglones) and renglones[i].strip().startswith("|"):
                filas.append(celdas(renglones[i]))
                i += 1
            salida.append(tabla(filas, None))
            continue
        m = re.match(r"^(\s*)(?:[-*+]|\d+\.)\s+(.*)$", r)
        if m:
            cerrar_parrafo()
            sangria = len(m.group(1).replace("\t", "    "))
            entorno = "enumerate" if re.match(r"^\s*\d+\.", r) else "itemize"
            if not pila or sangria > pila[-1][0]:
                pila.append((sangria, entorno))
                salida.append(f"\\begin{{{entorno}}}")
            else:
                cerrar_listas(sangria)
                if not pila:
                    pila.append((sangria, entorno))
                    salida.append(f"\\begin{{{entorno}}}")
            elemento = [m.group(2)]
            i += 1
            # Renglones de continuación del mismo elemento.
            while i < len(renglones):
                sig = renglones[i]
                if (not sig.strip() or re.match(r"^\s*(?:[-*+]|\d+\.)\s+", sig) or sig.strip().startswith(("|", "#"))):
                    break
                elemento.append(sig.strip())
                i += 1
            salida.append(r"\item " + en_linea(" ".join(elemento)))
            continue
        if pila and not r.startswith(" "):
            cerrar_listas()
        if re.fullmatch(r"\*Figura \d+\..*\*", s):     # figuras del documento original, sin imagen
            i += 1
            continue
        parrafo.append(s)
        i += 1
    cerrar_parrafo(); cerrar_listas()
    return "\n".join(salida) + "\n"


# --------------------------------------------------------------------------
# Propuesta de base de datos (Google Doc)


def base_datos_propuesta() -> None:
    texto = limpiar_google((AQUI / "fuentes" / "base-datos-propuesta.md").read_text(encoding="utf-8"))
    # Se omiten el encabezado, la nota de planeación y el índice con enlaces.
    texto = texto[texto.index("# **Resumen**"):]
    # Las fichas «**Llave:** … **Se envía a:** …» van en renglones separados.
    texto = re.sub(r"\s{2,}\*\*(Se envía a|La escriben):\*\*", r"\n\n**\1:**", texto)
    # «**Reglas**» es un subtítulo de la ficha, no un párrafo.
    texto = texto.replace("**Reglas**", "*Reglas*")
    escribir("bd-propuesta.tex", "% Generado por generar.py desde fuentes/base-datos-propuesta.md.\n"
             + markdown(texto, nivel=0, saltar_titulo=False))


# --------------------------------------------------------------------------
# Repositorio del sistema

MODELO = r"""
import json
from app.modelos import Base
salida = []
for t in Base.metadata.sorted_tables:
    clase = next((m.class_ for m in Base.registry.mappers if m.local_table is t), None)
    cols = []
    for c in t.columns:
        fk = ", ".join(sorted(f.column.table.name for f in c.foreign_keys))
        cols.append({"nombre": c.name, "tipo": str(c.type).lower(), "nulo": bool(c.nullable),
                     "llave": bool(c.primary_key), "fk": fk})
    salida.append({"tabla": t.name, "doc": (clase.__doc__ or "").strip() if clase else "", "columnas": cols})
print(json.dumps(salida, ensure_ascii=False))
"""


def modelo_implementado(sistema: Path) -> None:
    r = subprocess.run(["uv", "run", "--project", str(sistema / "servidor"), "python", "-c", MODELO],
                       cwd=sistema / "servidor", capture_output=True, text=True, check=True)
    tablas = json.loads(r.stdout.strip().splitlines()[-1])
    (AQUI / "fuentes" / "modelo-implementado.json").write_text(json.dumps(tablas, ensure_ascii=False, indent=1),
                                                                encoding="utf-8")
    lineas = ["% Generado por generar.py desde servidor/app/modelos.py de escanea-y-entra."]
    for t in tablas:
        lineas.append(f"\\subsubsection*{{\\cod{{{escapar(t['tabla'])}}}}}")
        if t["doc"]:
            lineas.append(en_linea(" ".join(t["doc"].split())) + "\n")
        filas = [["Columna", "Tipo", "Nulo", "Referencia"]]
        for c in t["columnas"]:
            nombre = c["nombre"] + (" (llave)" if c["llave"] else "")
            filas.append([f"`{nombre}`", f"`{c['tipo']}`", "sí" if c["nulo"] else "no", f"`{c['fk']}`" if c["fk"] else "—"])
        lineas.append(tabla(filas, None))
    escribir("bd-implementada.tex", "\n".join(lineas))


def documentos_sistema(sistema: Path) -> None:
    docs = sistema / "docs"
    adr = ["% Generado por generar.py desde docs/decisiones/ de escanea-y-entra."]
    for f in sorted((docs / "decisiones").glob("0*.md")):
        adr.append(markdown(f.read_text(encoding="utf-8").replace("# ", "## ", 1), nivel=-1, saltar_titulo=False,
                            numerado=False))
    escribir("decisiones.tex", "\n".join(adr))
    escribir("glosario.tex", "% Generado por generar.py desde docs/glosario.md.\n"
             + markdown((docs / "glosario.md").read_text(encoding="utf-8"), nivel=1))
    escribir("reglas-tescha.tex", "% Generado por generar.py desde docs/reglas-negocio-tescha.md.\n"
             + markdown((docs / "reglas-negocio-tescha.md").read_text(encoding="utf-8"), nivel=-1))


# --------------------------------------------------------------------------


def escribir(nombre: str, texto: str) -> None:
    (PARTES / nombre).write_text(texto, encoding="utf-8")
    print("escrito", PARTES.relative_to(RAIZ) / nombre)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sistema", type=Path, default=RAIZ.parent / "escanea-y-entra")
    args = p.parse_args()
    PARTES.mkdir(exist_ok=True)

    di = RAIZ / "documentacion-integral"
    documento_aparte(di / "plan-integral.tex", "plan-integral.tex", "pi-", "Versión 1.4, corte del 13 nov 2026.")
    documento_aparte(di / "pert-ruta-critica.tex", "pert-ruta-critica.tex", "pert-", "Incluye COCOMO.")
    documento_aparte(RAIZ / "documentacion-sistema" / "documentacion-sistema.tex", "sistema.tex", "sis-",
                     "Estado al 14 dic 2026.")
    base_datos_propuesta()

    if (args.sistema / "servidor" / "app" / "modelos.py").exists():
        modelo_implementado(args.sistema)
        documentos_sistema(args.sistema)
    else:
        print(f"aviso: no se encontró {args.sistema}; se conservan las partes del sistema ya generadas",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
