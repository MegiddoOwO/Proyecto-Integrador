"""Estimación COCOMO (básico e intermedio, modo orgánico) para Escanea y Entra.

Lee cocomo-tamano.json y la duración PERT de pert-guia/resultados.json (correr antes
generar_pert_ruta.py). Escribe en cocomo/ las tablas y cifras.tex, con las cifras que
cita pert-ruta-critica.tex. Coeficientes de Boehm (1984).
"""
from fractions import Fraction
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'cocomo'
OUT.mkdir(exist_ok=True)
cfg = json.loads((ROOT / 'cocomo-tamano.json').read_text())
pert = json.loads((ROOT / 'pert-guia' / 'resultados.json').read_text())

# Modo orgánico: equipo pequeño y requisitos conocidos.
A_BAS, A_INT, B, C, D = 2.4, 3.2, 1.05, 2.5, 0.38

medido = sum(x['loc'] for x in cfg['medidos'])
for x in cfg['estimados']:
    x['TE'] = Fraction(x['O'] + 4 * x['M'] + x['P'], 6)
loc = {'Optimista': medido + sum(x['O'] for x in cfg['estimados']),
       'Esperado': medido + sum(x['TE'] for x in cfg['estimados']),
       'Pesimista': medido + sum(x['P'] for x in cfg['estimados'])}
eaf = 1.0
for m in cfg['multiplicadores']:
    eaf *= m['valor']

h_pm, gente = cfg['horas_por_persona_mes'], cfg['integrantes']
dias_pert = float(pert['duracion'].replace(',', '.'))
semanas_pert = dias_pert / 5
meses_pert = dias_pert / cfg['dias_habiles_por_mes']


def cocomo(kloc, a):
    e = a * kloc ** B
    d = C * e ** D
    return e, d, e / d


def n(x, dec=2):
    s = f'{float(x):,.{dec}f}'
    return s.replace(',', ' ').replace('.', ',').replace(' ', '\\,')


nl = ' \\\\\n'
with (OUT / 'tamano.tex').open('w') as f:
    for x in cfg['medidos']:
        f.write(f"{x['id']} & {x['componente']} & {x['lenguaje']} & \\multicolumn{{4}}{{c}}{{{n(x['loc'], 0)} (medido)}}{nl}")
    for x in cfg['estimados']:
        f.write(f"{x['id']} & {x['componente']} & {x['lenguaje']} & {x['O']} & {x['M']} & {x['P']} & {n(x['TE'], 0)}{nl}")
    f.write('\\midrule\n')
    f.write(f"\\multicolumn{{3}}{{l}}{{Total (líneas lógicas)}} & {n(loc['Optimista'], 0)} & & {n(loc['Pesimista'], 0)} & {n(loc['Esperado'], 0)}{nl}")

res = {}
for modo, a, factor in [('basico', A_BAS, 1.0), ('intermedio', A_INT, eaf)]:
    filas = []
    for esc, l in loc.items():
        kloc = float(l) / 1000
        e, d, p = cocomo(kloc, a)
        e *= factor
        d = C * e ** D
        p = e / d
        horas = e * h_pm
        filas.append(dict(escenario=esc, kloc=kloc, esfuerzo=e, duracion=d, personas=p,
                          horas=horas, horas_persona=horas / gente,
                          horas_semana=horas / gente / semanas_pert))
    res[modo] = filas
    with (OUT / f'{modo}.tex').open('w') as f:
        for r in filas:
            f.write(f"{r['escenario']} & {n(r['kloc'])} & {n(r['esfuerzo'])} & {n(r['duracion'])} & "
                    f"{n(r['personas'])} & {n(r['horas'], 0)} & {n(r['horas_semana'], 1)}{nl}")

with (OUT / 'multiplicadores.tex').open('w') as f:
    for m in cfg['multiplicadores']:
        f.write(f"{m['clave']} & {m['nombre']} & {m['nivel']} & {n(m['valor'])} & {m['razon']}{nl}")
    f.write('\\midrule\n')
    f.write(f"\\multicolumn{{3}}{{l}}{{EAF (producto de los valores)}} & {n(eaf, 3)} & Los demás multiplicadores se dejan en nominal (1,00).{nl}")

b, i = res['basico'][1], res['intermedio'][1]
cifras = {
    'LocMedido': n(medido, 0), 'KlocEsp': n(b['kloc']), 'KlocOpt': n(res['basico'][0]['kloc']),
    'KlocPes': n(res['basico'][2]['kloc']), 'EAF': n(eaf, 3),
    'EBas': n(b['esfuerzo']), 'DBas': n(b['duracion']), 'PBas': n(b['personas']),
    'HBas': n(b['horas'], 0), 'HPerBas': n(b['horas_persona'], 0), 'HSemBas': n(b['horas_semana'], 1),
    'EInt': n(i['esfuerzo']), 'DInt': n(i['duracion']), 'PInt': n(i['personas']),
    'HInt': n(i['horas'], 0), 'HPerInt': n(i['horas_persona'], 0), 'HSemInt': n(i['horas_semana'], 1),
    'HSemBasOpt': n(res['basico'][0]['horas_semana'], 1), 'HSemIntPes': n(res['intermedio'][2]['horas_semana'], 1),
    'DiasPert': pert['duracion'], 'SemPert': n(semanas_pert, 1), 'MesesPert': n(meses_pert),
    'HorasPM': str(h_pm), 'Integrantes': str(gente),
}
with (OUT / 'cifras.tex').open('w') as f:
    f.write('% Generado por generar_cocomo.py; no editar a mano.\n')
    for k, v in cifras.items():
        f.write(f'\\newcommand{{\\cocomo{k}}}{{{v}}}\n')
(OUT / 'resultados.json').write_text(json.dumps(dict(cifras=cifras, escenarios=res), ensure_ascii=False, indent=2) + '\n')
for k, v in cifras.items():
    print(f'{k:12} {v}')
