#!/usr/bin/env python3
"""Valentziako unibertsitate publikoen haztapen-taula (GVA, "PONDERACIONES 2027", preinscripción 2027 → 2027-28 ikasturtea).

Erabilera: python3 haztapenak.py → haztapenak_2027.json {"izena": {"unis": ["UA", ...], "w": {ikasgaia: 0.2}}}

Taula: errenkada bat gradu-izen bakoitzeko (unibertsitate guztietan berdina), 30 zutabe goiburu biratuekin.
Zutabeen x-erdiguneak orri bakoitzeko goiburutik hartzen dira, eta izenak `SUBJ`-eko id-etara itzultzen dira (MAP).
Errenkadak: lerroak (izena + balioak) bilduta, lerroartea < 12 pt bada errenkada bera.
"""
import html, json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'ponderaciones2027.pdf')
MAP = {
    'Análisis Musical II': 'musika_analisia', 'Artes Escénicas II': 'arte_eszenikoak', 'Biología': 'biologia',
    'Ciencias Generales': 'zientzia_orokorrak', 'Coro y Técnica Vocal II': 'korua',
    'Dibujo Artístico II': 'marrazketa_artistikoa',
    'Dibujo Técnico Aplicado a las Artes Plásticas': 'marrazketa_teknikoa_ap',
    'Dibujo Técnico II': 'marrazketa_teknikoa', 'Diseño': 'diseinua',
    'Empresa y Diseño de Modelos de Negocio': 'enpresa', 'Física': 'fisika',
    'Fundamentos Artísticos': 'oinarri_artistikoak', 'Geografía': 'geografia',
    'Geología y Ciencias Ambientales': 'geologia', 'Griego II': 'greziera', 'Historia del Arte': 'artearen_historia',
    'Historia de España': 'espainiako_historia', 'Historia de la Filosofía': 'filosofiaren_historia',
    'Historia de la Música y la Danza': 'musika_historia', 'Inglés, Alemán, Francés e Italiano': 'atzerri1',
    'Latín II': 'latina', 'Lengua castellana y Literaura II': 'gaztelania',
    'Literatura Dramática': 'literatura_dramatikoa', 'Matemáticas Aplicadas C.Sociales II': 'mate_gz',
    'Matemáticas II': 'matematika', 'Movimientos Culturales y Artísticos': 'mugimenduak', 'Química': 'kimika',
    'Técnicas de Expresión Gráfico-plástica': 'teknika_grafikoak', 'Tecnología e Ingeniería II': 'teknologia',
    'Valencià: Llengua i Literatura II': None,   # euskal ikasleek ez dute egiten → kanpo
}
VAL = re.compile(r'^0,[12]$')
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def pages():
    xml = subprocess.run(['pdftotext', '-bbox', PDF, '-'], capture_output=True, text=True, check=True).stdout
    for chunk in xml.split('<page ')[1:]:
        yield [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(chunk)]


def main():
    out, dropped = {}, 0
    for pno, W in enumerate(pages(), 1):
        anchors = [w for w in W if w[4] == 'Preinscripción']
        if not anchors:
            continue
        # goiburua: hitz bertikalak (zabalera < 20) taularen gainean
        body = max(w[3] for w in W if w[4] in ('2027-2028)',)) + 1
        cols = defaultdict(list)
        for w in W:
            if w[1] < body and w[0] > 330 and (w[2] - w[0]) < 20:
                cols[round((w[0] + w[2]) / 2)].append(w)
        COLS = []
        for x in sorted(cols):
            name = ' '.join(w[4] for w in sorted(cols[x], key=lambda w: -w[1]))
            if name not in MAP:
                sys.exit(f'{pno}. orria: zutabe ezezaguna {name!r}')
            COLS.append((x, MAP[name]))
        if len(COLS) != 30:
            sys.exit(f'{pno}. orria: {len(COLS)} zutabe')
        lines = defaultdict(list)
        for w in W:
            if w[1] > body and w[1] < 575:
                lines[round(w[1], 1)].append(w)
        # errenkaden erdiguneak: balioak dituzten lerroak; balio gabeko izen-lerroak (> 10 pt urrun) errenkada propioak
        vy = sorted(y for y in lines if any(VAL.match(w[4]) and w[0] > 330 for w in lines[y]))
        centers = list(vy)
        for y in sorted(lines):
            if not any(abs(y - c) <= 10 for c in vy) and not any(abs(y - c) <= 13 for c in centers if c not in vy):
                centers.append(y)
        centers.sort()
        rows = defaultdict(list)
        for y in lines:
            c = min(centers, key=lambda c: abs(c - y))
            rows[c] += lines[y]
        rows = [rows[c] for c in sorted(rows)]
        for r in rows:
            name = ' '.join(w[4] for w in sorted([w for w in r if w[0] < 330], key=lambda w: (round(w[1]), w[0])))
            if not name:
                continue
            w = {}
            for x in r:
                if x[0] < 330 or not VAL.match(x[4]):
                    continue
                xc = (x[0] + x[2]) / 2
                cx, sid = min(COLS, key=lambda c: abs(c[0] - xc))
                if abs(cx - xc) > 5:
                    sys.exit(f'{name}: balioa zutabetik kanpo {x}')
                if sid is None:
                    dropped += 1
                    continue
                assert sid not in w, (name, sid)
                w[sid] = float(x[4].replace(',', '.'))
            m = re.search(r'\(((?:UA|UJI|UMH|UPV|UV)(?:[,\s]+(?:UA|UJI|UMH|UPV|UV))*)\)', name)
            unis = re.findall(r'UA|UJI|UMH|UPV|UV', m.group(1)) if m else []
            if not unis:
                if w:
                    sys.exit(f'unibertsitaterik gabeko errenkada balioekin: {name}')
                continue   # oin-oharrak
            if name in out:
                sys.exit(f'izen bikoiztua: {name}')
            out[name] = {'unis': unis, 'w': dict(sorted(w.items()))}
    json.dump(out, open(os.path.join(HERE, 'haztapenak_2027.json'), 'w'), ensure_ascii=False, indent=0)
    print('haztapenak_2027.json', len(out), 'errenkada,', sum(len(v['w']) for v in out.values()), 'balio;',
          dropped, 'valentzierazko balio kanpo')


if __name__ == '__main__':
    main()
