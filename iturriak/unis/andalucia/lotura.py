#!/usr/bin/env python3
"""Andaluzia (DUA): graduen eta LHko zikloen lotura ("Relación de vinculación entre Grados y Ciclos Formativos") → lotura.json.

Erabilera: python3 lotura.py   (sarea behar du; ~250 eskaera, 0,3 s-ko tartearekin)

Iturria: DUAren atariko bilatzailea (?q=grados&d=g_acceso_titulacion_top.php); titulazio bakoitzeko POST bat
g_acceso_titulacion.php-ra (titulpet = titulazio-kodea) → taula "Titulación | Ciclo Formativo".
Arau-esparrua: DUAren Batzordearen 2017-03-22ko Akordioa (BOJA 81, 2017-05-02; `pdf/fp_familia_rama_BOJA81-2017.pdf`):
graduaren jakintza-adarrarekin lotutako titulua dutenak lehenik, batxilergokoekin batera; besteak azkenik.
2018-11-30eko aldaketa (BOJA 245, 2018-12-20; `pdf/fp_psicologia_BOJA245-2018.pdf`): Integración Social eta Mediación
Comunicativa → Psikologia.
Irteera (trinkoa): {"cycles": [izenak], "grados": {graduaren izena: [zikloen indizeak]}}.
"""
import html, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://www.juntadeandalucia.es/economiaconocimientoempresasyuniversidad/sguit/'


def curl(*args):
    return subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0', *args], capture_output=True, check=True).stdout.decode('latin-1')


def main():
    top = curl(BASE + '?q=grados&d=g_acceso_titulacion_top.php')
    sel = top[top.find('name="titulpet"'):top.find('name="ciclo"')]
    codes = sorted({c for c, _ in re.findall(r'<option value="(\d+)">([^<]*)</option>', sel)})
    print(len(codes), 'titulazio', file=sys.stderr)
    G = {}
    for code in codes:
        r = curl('--data-urlencode', f'titulpet={code}', '--data-urlencode', 'ciclo=', '--data-urlencode', 'area=',
                 BASE + 'g_acceso_titulacion.php')
        r = r[r.find('-->'):]  # SQL iruzkina kendu
        pairs = re.findall(r'<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', r, flags=re.S)
        n = re.search(r'>(\d+)</span> Resultados', r)
        assert (int(n.group(1)) if n else 0) == len(pairs), code
        for g, c in pairs:
            G.setdefault(html.unescape(g).strip(), set()).add(html.unescape(c).strip())
        time.sleep(0.3)
    cycles = sorted({c for s in G.values() for c in s})
    ix = {c: i for i, c in enumerate(cycles)}
    out = {'cycles': cycles, 'grados': {g: sorted(ix[c] for c in s) for g, s in sorted(G.items())}}
    json.dump(out, open(os.path.join(HERE, 'lotura.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(G), 'gradu,', len(cycles), 'ziklo', file=sys.stderr)


if __name__ == '__main__':
    main()
