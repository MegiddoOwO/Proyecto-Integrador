"""Aplica los siete pasos de la guía «Método PERT y Ruta Crítica» a la hoja PERT del equipo.

Lee pert-hoja-fuente.json (copia de la pestaña gid=1001, sin modificar Sheets) y escribe
las tablas y la red de nodos que carga pert-ruta-critica.tex. Cálculos con fracciones
exactas; los dos decimales son solo de presentación.
"""
from fractions import Fraction
from pathlib import Path
import json
import math

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'pert-guia'
OUT.mkdir(exist_ok=True)

source = json.loads((ROOT / 'pert-hoja-fuente.json').read_text())
acts = {}
for row in source['values'][1:24]:
    key, name, dep, _, o, m, p, *_ = row
    pre = [] if dep == '-' else dep.split(',')
    assert all(x in acts for x in pre), f'Dependencia fuera de orden: {key}'
    o, m, p = map(int, (o, m, p))
    acts[key] = dict(nombre=name, pre=pre, O=o, M=m, P=p,
                     TE=Fraction(o + 4 * m + p, 6), sigma=Fraction(p - o, 6))
for k, a in acts.items():
    a['suc'] = [s for s, b in acts.items() if k in b['pre']]

# Paso 5: recorrido hacia adelante.
for a in acts.values():
    a['ES'] = max((acts[x]['EF'] for x in a['pre']), default=Fraction(0))
    a['EF'] = a['ES'] + a['TE']
T = max(a['EF'] for a in acts.values())
# Paso 6: recorrido hacia atrás.
for a in reversed(list(acts.values())):
    a['LF'] = min((acts[x]['LS'] for x in a['suc']), default=T)
    a['LS'] = a['LF'] - a['TE']
# Paso 7: holguras y ruta crítica.
for a in acts.values():
    a['H'] = a['LS'] - a['ES']
    assert a['H'] == a['LF'] - a['EF'] and a['H'] >= 0
crit = [k for k, a in acts.items() if a['H'] == 0]


def edge_critical(u, v):
    return acts[u]['H'] == 0 and acts[v]['H'] == 0 and acts[u]['EF'] == acts[v]['ES']


def paths(k):
    a = acts[k]
    if not a['pre']:
        return [[k]]
    return [r + [k] for x in a['pre'] if edge_critical(x, k) for r in paths(x)]


final = [k for k, a in acts.items() if not a['suc']]
assert final == ['W']
rutas = paths('W')

assert len(acts) == 23 and T == Fraction(347, 6)


def n(x):
    return f'{float(x):.2f}'.replace('.', ',')


def lista(xs):
    return ', '.join(xs) if xs else '--'


nl = ' \\\\\n'

# Paso 1: actividades y predecesoras.
with (OUT / 'paso1.tex').open('w') as f:
    for k, a in acts.items():
        f.write(f"{k} & {a['nombre']} & {lista(a['pre'])}{nl}")

# Pasos 2 y 3: tres tiempos, TE y sigma.
with (OUT / 'paso2-3.tex').open('w') as f:
    for k, a in acts.items():
        calc = f"$({a['O']}+{4 * a['M']}+{a['P']})/6$"
        sig = f"$({a['P']}-{a['O']})/6$"
        f.write(f"{k} & {a['O']} & {a['M']} & {a['P']} & {calc} & {n(a['TE'])} & {sig} & {n(a['sigma'])}{nl}")
    f.write('\\midrule\n')
    f.write(f"\\multicolumn{{5}}{{l}}{{Suma de las 23 actividades}} & {n(sum(a['TE'] for a in acts.values()))} & & --{nl}")

# Paso 5: recorrido hacia adelante.
with (OUT / 'paso5.tex').open('w') as f:
    for k, a in acts.items():
        if not a['pre']:
            calc = 'Sin predecesoras: ES = 0'
        elif len(a['pre']) == 1:
            calc = f"EF de {a['pre'][0]} = {n(a['ES'])}"
        else:
            vals = '; '.join(n(acts[x]['EF']) for x in a['pre'])
            calc = f"máx(EF de {lista(a['pre'])}) = máx({vals}) = {n(a['ES'])}"
        f.write(f"{k} & {calc} & {n(a['ES'])} & {n(a['TE'])} & {n(a['EF'])}{nl}")

# Paso 6: recorrido hacia atrás.
with (OUT / 'paso6.tex').open('w') as f:
    for k, a in reversed(list(acts.items())):
        if not a['suc']:
            calc = f"Actividad final: duración total = {n(T)}"
        elif len(a['suc']) == 1:
            calc = f"LS de {a['suc'][0]} = {n(a['LF'])}"
        else:
            vals = '; '.join(n(acts[x]['LS']) for x in a['suc'])
            calc = f"mín(LS de {lista(a['suc'])}) = mín({vals}) = {n(a['LF'])}"
        f.write(f"{k} & {calc} & {n(a['LF'])} & {n(a['TE'])} & {n(a['LS'])}{nl}")

# Paso 7: holguras.
with (OUT / 'paso7.tex').open('w') as f:
    for k, a in acts.items():
        marca = '\\textbf{Sí}' if a['H'] == 0 else 'No'
        f.write(f"{k} & {n(a['ES'])} & {n(a['LS'])} & {n(a['EF'])} & {n(a['LF'])} & "
                f"{n(a['LS'])} $-$ {n(a['ES'])} = {n(a['H'])} & {marca}{nl}")

# Paso 4 (resuelto): red de nodos con el formato de la guía.
WS, WC, HGT = 0.9, 1.45, 0.48  # ancho de celdas laterales y central, alto de renglón (cm)
W = WS / 2 + WC / 2  # del centro del nodo al centro de una celda lateral


def nodo(k, x, y):
    a = acts[k]
    est = 'nodocritico' if a['H'] == 0 else 'nodonormal'
    s = [f"\\node[caja,{est}] ({k}) at ({x},{y}) {{}};",
         f"\\draw[{est}] ($({k}.west)$) -- ($({k}.east)$);",
         f"\\draw[{est}] ($({k}.north west)+({WS},0)$) -- ($({k}.south west)+({WS},0)$);",
         f"\\draw[{est}] ($({k}.north east)-({WS},0)$) -- ($({k}.south east)-({WS},0)$);"]
    cells = [(-W, HGT / 2, n(a['ES'])), (0, HGT / 2, f"\\textbf{{{k}}} ({n(a['TE'])})"),
             (W, HGT / 2, n(a['EF'])), (-W, -HGT / 2, n(a['LS'])),
             (0, -HGT / 2, f"H = {n(a['H'])}"), (W, -HGT / 2, n(a['LF']))]
    for dx, dy, txt in cells:
        s.append(f"\\node[celda] at ($({k}.center)+({dx},{dy})$) {{{txt}}};")
    return '\n'.join(s) + '\n'


def flecha(u, v, ruta=None):
    est = 'fcritica' if edge_critical(u, v) else 'fnormal'
    return f"\\draw[{est}] {ruta or f'({u}) -- ({v})'};\n"


def conector(nombre, etiqueta, x, y):
    return f"\\node[conector] ({nombre}) at ({x},{y}) {{{etiqueta}}};\n"


head = ('\\begin{tikzpicture}[font=\\scriptsize,\n'
        f' caja/.style={{draw,minimum width={2 * WS + WC}cm,minimum height={2 * HGT}cm,inner sep=0pt,line width=0.6pt}},\n'
        ' celda/.style={inner sep=0pt},\n'
        ' nodocritico/.style={draw=critico,line width=0.9pt,fill=critico!8},\n'
        ' nodonormal/.style={draw=azul,fill=white},\n'
        ' conector/.style={circle,draw=azul,dashed,inner sep=1pt,minimum size=0.55cm},\n'
        ' fnormal/.style={-{Latex[length=1.8mm]},azul,thin},\n'
        ' fcritica/.style={-{Latex[length=2mm]},critico,line width=1pt}]\n')

dx = 3.95
c = [i * dx for i in range(6)]
p1 = head
for k, x, y in [('A', c[0], 0), ('B', c[1], 0), ('D', c[1], 2.2), ('C', c[2], 0),
                ('E', c[2], 2.2), ('I', c[2], -2.4), ('G', c[3], 1.0), ('H', c[3], -1.0),
                ('F', c[3], 2.9), ('J', c[4], 0), ('K', c[5], 0)]:
    p1 += nodo(k, x, y)
p1 += conector('aN', 'N', c[2], 1.05) + conector('aS', 'S', c[4], 2.9)
p1 += flecha('A', 'B') + flecha('A', 'D', '(A.north) |- (D.west)')
p1 += flecha('B', 'C') + flecha('B', 'I', '(B.south) |- (I.west)')
p1 += flecha('D', 'E') + flecha('D', 'F', '(D.north) -- ++(0,1.4) -| (F.north)')
p1 += flecha('E', 'F') + '\\draw[fnormal,dashed] (E.south) -- (aN);\n'
p1 += '\\draw[fnormal,dashed] (F.east) -- (aS);\n'
p1 += flecha('C', 'G', '(C.east) -- (G.west)') + flecha('C', 'H', '(C.east) -- (H.west)')
p1 += flecha('G', 'J', '(G.east) -- (J.west)') + flecha('H', 'J', '(H.east) -- (J.west)')
p1 += flecha('I', 'K', '(I.east) -| (K.south)') + flecha('J', 'K')
p1 += '\\end{tikzpicture}\n'
(OUT / 'red-1.tex').write_text(p1)

dx2 = 3.6
c = [0] + [2.6 + i * dx2 for i in range(7)]
bx = c[1] - WS - WC / 2 - 0.35  # tramo vertical de las flechas que salen de K
p2 = head
for k, x, y in [('L', c[1], 3.2), ('M', c[1], 1.1), ('N', c[1], -1.0), ('O', c[1], -3.4),
                ('T', c[1], -5.5), ('P', c[2], 3.2), ('Q', c[3], 0), ('R', c[4], 0),
                ('S', c[5], 2.2), ('U', c[5], -2.2), ('V', c[6], -2.2), ('W', c[7], 0)]:
    p2 += nodo(k, x, y)
p2 += conector('dK', 'K', bx - 0.8, 0) + conector('dE', 'E', c[1] + 1.0, -2.2)
p2 += conector('dF', 'F', c[5], 4.1)
bus = f'(dK.east) -- ({bx},0) |-'
for v in 'LMNOT':
    est = 'fcritica' if edge_critical('K', v) else 'fnormal'
    p2 += f"\\draw[{est}] {bus} ({v}.west);\n"
p2 += '\\draw[fnormal,dashed] (dE) -- (dE |- N.south);\n'
p2 += flecha('L', 'P')
for u in 'MNOP':
    p2 += flecha(u, 'Q', f'({u}.east) -- (Q.west)')
p2 += flecha('Q', 'R')
p2 += flecha('R', 'S', '(R.north) |- (S.west)')
p2 += flecha('R', 'U', '(R.south) |- (U.west)')
p2 += '\\draw[fnormal,dashed] (dF) -- (S.north);\n'
p2 += flecha('T', 'U', '(T.east) -| (U.south)') + flecha('U', 'V')
p2 += flecha('S', 'W', '(S.east) -- (W.west)') + flecha('V', 'W', '(V.east) -- (W.west)')
p2 += '\\end{tikzpicture}\n'
(OUT / 'red-2.tex').write_text(p2)

# Cifras para el texto.
var = [sum(acts[k]['sigma'] ** 2 for k in r) for r in rutas]
res = dict(duracion=n(T), criticas=crit, rutas=rutas,
           sigma_rutas=[n(math.sqrt(v)) for v in var],
           holguras={k: n(a['H']) for k, a in acts.items() if a['H'] > 0})
(OUT / 'resultados.json').write_text(json.dumps(res, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(res, ensure_ascii=False, indent=2))
