#!/usr/bin/env python3
"""UM (Murtziako Unibertsitatea): ebaki-notak → um_ebakiak.json.

Erabilera: python3 um_irakurri.py

Iturriak:
- 2026/27 eta 2025/26: "Notas de corte estudios de grado curso AAAA-AAAA" (Sección de Acceso, Admisión y Estudios de Grado),
  pdf/um_notas_corte_AAAA-AA.pdf; errenkada bat gradu bakoitzeko: kodea (3 zifra), izena, "Cupo General" (lehen zutabea).
  Legenda: "(NP) Opción NO PRIORITARIA de Formación Profesional", "(S) Segundo Plazo"; "La nota de corte indicada corresponde
  a la última persona matriculada una vez finalizado el proceso de admisión".
- 2024/25, 2023/24, 2022/23: SIUren "Evolución de las notas de corte" orriak (adar bakoitzeko taula bat, um_html/evo_*.html);
  "(J) convocatoria de junio — (S) convocatoria de septiembre", (NP) bera.
Irteera: {urtea: {gakoa: {n, v}}}; PDFetan gakoa = kodea (Itzulpengintzan 262_en / 262_fr), SIUn gakoa = izena.
"""
import glob, html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PDFS = {'2026': 'um_notas_corte_2026-27.pdf', '2025': 'um_notas_corte_2025-26.pdf'}
SIU = {'2022/23': '2022', '2023/24': '2023', '2024/25': '2024'}
VAL = r'(\d{1,2}(?:,\d{1,3})?\s*(?:\((?:NP|S|J|P3|OD)\)\s*)*)'


def pdf(path):
    txt = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout
    D, pend = {}, None
    for line in txt.splitlines():
        m = re.match(r'^\s*(\d{3})\s+((?:GRADO|DTIE)\S*(?: \S+)*)\s{2,}' + VAL, line)
        if m:
            D[m.group(1)] = {'n': m.group(2).strip(), 'v': re.sub(r'\s+', '', m.group(3))}
            pend = None
            continue
        # Itzulpengintza eta Interpretazioa: B hizkuntza bakoitzak bere nota (bi lerrotan)
        m = re.match(r'^\s*(?:(\d{3})\s+)?(?:GRADO EN TRADUCCIÓN E)?\s*(?:INTERPRETACIÓN)?\s*LENGUA B (INGLÉS|FRANCÉS)\s+' + VAL, line)
        if m:
            k = '262_' + ('en' if m.group(2) == 'INGLÉS' else 'fr')
            D[k] = {'n': 'GRADO EN TRADUCCIÓN E INTERPRETACIÓN (LENGUA B ' + m.group(2) + ')', 'v': re.sub(r'\s+', '', m.group(3))}
            continue
        # izen luzeen bigarren lerroa
        m = re.match(r'^\s{8,}([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ .,/]+)$', line)
        if m and D and not line.strip().startswith(('NOTAS', 'ESPAÑA')):
            last = list(D)[-1]
            if not last.startswith('262') and len(m.group(1).split()) <= 6 and D[last]['n'].split()[-1] in ('EN', 'E', 'IN', 'ACTIV', 'EDUCACIÓN', 'BACHELOR', 'DE', 'ADMINISTRACIÓN', 'LA', 'Y'):
                D[last]['n'] += ' ' + m.group(1).strip()
    return D


def siu():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'um_html', 'evo_*.html'))):
        t = re.sub(r'<script.*?</script>|<style.*?</style>', '', open(f).read(), flags=re.S)
        for tb in re.findall(r'<table.*?</table>', t, flags=re.S):
            R = [[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)]
                 for tr in re.findall(r'<tr.*?</tr>', tb, flags=re.S)]
            head = R[0]
            for r in R[1:]:
                for col, y in SIU.items():
                    j = head.index(col)
                    v = re.sub(r'\s+', '', r[j]) if j < len(r) else ''
                    if v:
                        out.setdefault(y, {})[r[0]] = {'n': r[0], 'v': v}
    return out


def main():
    out = {y: pdf(os.path.join(HERE, 'pdf', f)) for y, f in PDFS.items()}
    out.update(siu())
    json.dump(dict(sorted(out.items())), open(os.path.join(HERE, 'um_ebakiak.json'), 'w'), ensure_ascii=False, indent=1)
    for y in sorted(out):
        print(y, len(out[y]))
    for k, d in out['2026'].items():
        print(' ', k, d['v'], '|', d['n'], '| 2025:', out['2025'].get(k, {}).get('v'), out['2025'].get(k, {}).get('n', '-') if out['2025'].get(k, {}).get('n') != d['n'] else '')


if __name__ == '__main__':
    main()
