# Genera datos.js a partir de la hoja "Data fármacos dinámicas 2026", pestaña Data_FB_Ads,
# bloques de diciembre (desde la columna HL). Cada dinámica es un bloque "Global \n<MARCA>_GLOBAL_DIC_META_ADS".
# Uso: python3 datos/build_data.py <volcado.json>   (filas del rango Data_FB_Ads!HL1:...)
import json, os, sys
D0 = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(sys.argv[1], encoding='utf-8')); h = rows[0]
g = lambda r, i: r[i].strip() if i < len(r) else ''
N = lambda x: float(str(x).replace(',', '') or 0)
REG = {'Región Autónoma del Atlántico Norte': 'RACCN', 'Región Autónoma del Atlántico Sur': 'RACCS', 'Unknown': 'Desconocido'}
reg = lambda x: REG.get(x, x.replace(' Department', ''))
GEN = {'female': 'Mujer', 'male': 'Hombre', 'unknown': 'Desconocido'}
MARCA = {'LUBRIDERM': 'Lubriderm', 'NEUROBION': 'Neurobion', 'CEBION': 'Cebión', 'LA_SANTE': 'La Santé', 'LASANTE': 'La Santé', 'LISTERINE': 'Listerine', 'HIPOGLOS': 'Hipoglós Sport'}
ORDEN = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
CUT = os.environ.get('CORTE', '9999')  # último día completo; el día en curso no entra (se conservan los totales de la hoja)
starts = [i for i, x in enumerate(h) if x.startswith('Global') and '_GLOBAL_DIC' in x]
out = []
for k, s in enumerate(starts):
    fin = starts[k + 1] if k + 1 < len(starts) else len(h)
    clave = h[s].split('\n')[-1].strip().split('_GLOBAL_')[0]
    di = s + 1
    ci = h.index('Date', di + 1, fin); gi = h.index('Gender', ci, fin); ai = h.index('Age', gi, fin); ri = h.index('Region', ai, fin)
    dia, res = [], None
    for r in rows[1:]:
        if g(r, di)[:2] != '20': continue
        f, camp, a, i, e, cpe, cpm, com = [g(r, di + j) for j in range(8)]
        if g(r, di + 8): res = dict(campana=camp, frecuencia=N(g(r, di + 8)), cpm=N(g(r, di + 9)), alcance=int(N(g(r, di + 10))))
        if f > CUT: continue
        dia.append(dict(fecha=f, alcance=int(N(a)), impresiones=int(N(i)), interacciones=int(N(e)), likes=None, comentarios=int(N(com)), cpm=N(cpm), cpe=N(cpe)))
    dia.sort(key=lambda d: d['fecha'])
    cre, thumb = [], {}
    for r in rows[1:]:
        if g(r, ci)[:2] != '20': continue
        f, url, nom, a, i = [g(r, ci + j) for j in range(5)]
        if f > CUT: continue
        red = 'FB' if nom.upper().endswith('_FB') else 'IG'
        cre.append(dict(fecha=f, red=red, nombre=nom, alcance=int(N(a)), impresiones=int(N(i))))
        thumb.setdefault(red, url)
    gen = [dict(seg=GEN.get(g(r, gi), g(r, gi)), v=int(N(g(r, gi + 1)))) for r in rows[1:] if g(r, gi)]
    edad = sorted([dict(seg=g(r, ai), v=int(N(g(r, ai + 1)))) for r in rows[1:] if g(r, ai) and g(r, ai) != 'Unknown'], key=lambda x: ORDEN.index(x['seg']) if x['seg'] in ORDEN else 99)
    region = [dict(seg=reg(g(r, ri)), v=int(N(g(r, ri + 1)))) for r in rows[1:] if g(r, ri) and g(r, ri) != 'Unknown']
    di_, dc = sum(d['impresiones'] for d in dia), sum(c['impresiones'] for c in cre)
    if di_ != dc: print('aviso', clave, 'impresiones global', di_, 'creativos', dc)
    out.append(dict(marca=MARCA.get(clave, clave.title()), **res, diario=dia, creativos=cre, thumb=thumb, genero=gen, edad=edad, region=region))
out.sort(key=lambda m: m['diario'][0]['fecha'])
data = dict(dinamicas=out, actualizado=__import__('os').environ.get('ACTUALIZADO') or max(d['fecha'] for m in out for d in m['diario']))
open(os.path.join(D0, '..', 'datos.js'), 'w', encoding='utf-8').write('window.DN_DIC = ' + json.dumps(data, ensure_ascii=False) + ';\n')
print([(m['marca'], m['alcance'], sum(d['impresiones'] for d in m['diario']), sum(d['comentarios'] for d in m['diario'])) for m in out], data['actualizado'])
