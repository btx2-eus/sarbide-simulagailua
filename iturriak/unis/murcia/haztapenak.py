#!/usr/bin/env python3
"""Murtziako haztapenak, 2027-28ko onarpenerako → haztapenak.json {'um': [...], 'upct': [...]}.

Erabilera: python3 haztapenak.py

- UM: "Ponderaciones PAU 2027 · admisión al curso 2027/28" (um.es/web/estudios/utilidades/ponderaciones), web-orriko 8 taulak
  (um_html/um_ponderaciones_2027-28.html); Gobernu Kontseiluaren 2026-09-25eko taula berria (pdf/um_modif_ponderaciones_2027.pdf)
  bera dira (gradu bakoitzeko balio-kopurua egiaztatuta).
- UPCT: "Parámetros de ponderación para la admisión al curso 2027-28" (Gobernu Kontseilua 2026-04-30,
  pdf/upct_ponderaciones_2027-28.pdf, 3. orria, etzana). `pdftotext -layout`; zutabeen posizioak ADEren errenkadatik
  (26 ikasgaiak ditu).
Hizkuntzak: "2º Idioma" → `atzerri2` (onarpen-faseko bigarren atzerriko hizkuntza); lehen atzerriko hizkuntza ez da haztatzen.
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = [  # (UMko izena, UPCTko zutabea, id)
    ('2ºIdioma', '2º IDIOMA', 'atzerri2'), ('Artes Escénicas', 'ARTES ESCÉNICAS', 'arte_eszenikoak'),
    ('Fundamentos Artísticos', 'FUNDAMENTOS ARTÍSTICOS', 'oinarri_artistikoak'), ('Diseño', 'DISEÑO', 'diseinua'),
    ('Hª del Arte', 'HISTORIA DEL ARTE', 'artearen_historia'), ('Griego II', 'GRIEGO II', 'greziera'),
    ('Latín II', 'LATÍN II', 'latina'), ('Geografía', 'GEOGRAFÍA', 'geografia'),
    ('Empresa y diseño de modelo de negocio', 'EMPRESA', 'enpresa'), ('Matemáticas CCSS II.', 'MATEMÁTICAS CCSS II', 'mate_gz'),
    ('Matemáticas II.', 'MATEMÁTICAS II', 'matematika'), ('Física', 'FÍSICA', 'fisika'),
    ('Geología y Ciencias Ambientales', 'GEOLOGÍA', 'geologia'), ('Biología', 'BIOLOGÍA', 'biologia'), ('Química', 'QUÍMICA', 'kimika'),
    ('Dibujo Técnico II', 'DIBUJO TÉCNICO II', 'marrazketa_teknikoa'), ('Ciencias Generales', 'CIENCIAS GENERALES', 'zientzia_orokorrak'),
    ('Tecnología e Ingeniería II', 'TECNOLOGÍA', 'teknologia'), ('Dibujo artístico II', 'DIBUJO ARTÍSTICO II', 'marrazketa_artistikoa'),
    ('Dibujo técnico aplicado a las artes plástica y al diseño II', 'DT AAPD', 'marrazketa_teknikoa_ap'),
    ('Técnica de expresión gráfico-plástica', 'TÉCNICAS DE EXPRESIÓN', 'teknika_grafikoak'), ('Coro y técnica vocal II', 'CORO', 'korua'),
    ('Análisis Musical II', 'ANÁLISIS MUSICAL', 'musika_analisia'), ('Historia de la Música y de la danza', 'HISTORIA DE LA MÚSICA', 'musika_historia'),
    ('Literatura dramática', 'LITERATURA DRAMÁTICA', 'literatura_dramatikoa'), ('Movimientos culturales y artísticos', 'MOVIMIENTOS', 'mugimenduak'),
]
# UPCTko zutabeen ordena (ezkerretik eskuinera, 3. orriko irudian egiaztatua)
UPCT_COLS = ['ARTES ESCÉNICAS', 'BIOLOGÍA', 'DIBUJO TÉCNICO II', 'DISEÑO', 'EMPRESA', 'FÍSICA', 'FUNDAMENTOS ARTÍSTICOS', 'GEOGRAFÍA',
             'GEOLOGÍA', 'GRIEGO II', 'HISTORIA DEL ARTE', 'LATÍN II', 'MATEMÁTICAS II', 'MATEMÁTICAS CCSS II', 'QUÍMICA', '2º IDIOMA',
             'TECNOLOGÍA', 'DIBUJO ARTÍSTICO II', 'DT AAPD', 'TÉCNICAS DE EXPRESIÓN', 'CIENCIAS GENERALES', 'CORO', 'ANÁLISIS MUSICAL',
             'HISTORIA DE LA MÚSICA', 'LITERATURA DRAMÁTICA', 'MOVIMIENTOS']


def um():
    t = open(os.path.join(HERE, 'um_html', 'um_ponderaciones_2027-28.html')).read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    sid = {a: c for a, b, c in RULES}
    res = []
    for tb in re.findall(r'<table.*?</table>', t, flags=re.S):
        R = [[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', c))).strip()
              for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)] for tr in re.findall(r'<tr.*?</tr>', tb, flags=re.S)]
        for j, name in enumerate(R[0][1:], 1):
            w = {}
            for r in R[1:]:
                if r[0] not in sid:
                    sys.exit(f'UM ikasgai ezezaguna: {r[0]!r}')
                if j < len(r) and r[j]:
                    w[sid[r[0]]] = float(r[j].replace(',', '.'))
            res.append({'name': name, 'w': w})
    return res


def upct():
    pdf = os.path.join(HERE, 'pdf', 'upct_ponderaciones_2027-28.pdf')
    txt = subprocess.run(['pdftotext', '-f', '3', '-l', '3', '-layout', pdf, '-'], capture_output=True, text=True).stdout
    rows = []
    for line in txt.splitlines():
        m = re.match(r'^\s*(\S.*?\S)\s{3,}(0[.,][12]\b.*)$', line)
        if not m or not re.search(r'[a-z]', m.group(1)):
            continue
        vals = [(mm.start() + m.start(2), float(mm.group().replace(',', '.'))) for mm in re.finditer(r'0[.,][12]', m.group(2))]
        rows.append((m.group(1).strip(), vals))
    ade = [r for r in rows if r[0].startswith('Administración y Dirección')][0]
    assert len(ade[1]) == len(UPCT_COLS), len(ade[1])
    X = [x for x, v in ade[1]]
    sid = {b: c for a, b, c in RULES}
    res = []
    for name, vals in rows:
        w = {}
        for x, v in vals:
            j = min(range(len(X)), key=lambda k: abs(X[k] - x))
            assert abs(X[j] - x) <= 3, (name, x)
            assert sid[UPCT_COLS[j]] not in w, (name, UPCT_COLS[j])
            w[sid[UPCT_COLS[j]]] = v
        res.append({'name': name, 'w': w})
    return res


def main():
    out = {'um': um(), 'upct': upct()}
    json.dump(out, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    for k, L in out.items():
        print(k, len(L), 'gradu')
        for r in L:
            print(f"  {r['name'][:70]:70} {len(r['w']):2}")


if __name__ == '__main__':
    main()
