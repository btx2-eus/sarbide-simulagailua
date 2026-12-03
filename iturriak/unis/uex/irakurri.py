#!/usr/bin/env python3
"""UEx (Extremadurako Unibertsitatea): "Notas de corte de preinscripción" → ebakiak.json.

Erabilera: python3 irakurri.py

Iturriak (pdf/notas_corte_AAAA-AA.pdf, Servicio de Acceso y Gestión de Estudios de Grado, urriko behin betiko orria):
errenkada bat gradu-campus bakoitzeko: "KODEA - Izena (B)" eta zutabeak General, Titulad., May.25, May.40, May.45.
Kupo orokorra = lehen zutabea ("General"). Legenda (orriaren amaieran):
  #        plazak libre geratu ziren epe ofizialetan (ebaki-nota 5,000)
  9,999    plaza guztiak ohiko deialdian bete ziren: matrikulatutako azken notarik baxuena
  [9,999]  ohiko deialdian plaza libreak geratu ziren, ohiz kanpokoan bete ziren
Irteera: {urtea: {kodea: {n, campus, v}}}, v = '#' | '9.999' | '[9.999]'
"""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'2023': 'notas_corte_2023-24.pdf', '2024': 'notas_corte_2024-25.pdf',
         '2025': 'notas_corte_2025-26.pdf', '2026': 'notas_corte_2026-27.pdf'}
LINE = re.compile(r'^\s*(\d{4}) - (.+?)\s{2,}(#|X|\[?\d{1,2},\d{3}\]?)(\s|$)')


def main():
    out = {}
    for y, f in FILES.items():
        txt = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, 'pdf', f), '-'],
                             capture_output=True, text=True).stdout
        assert f'Curso {y}-' in txt, f
        D = {}
        for line in txt.splitlines():
            m = LINE.match(line)
            if not m:
                continue
            code, name, v = m.group(1), m.group(2).strip(), m.group(3).replace(',', '.')
            c = re.search(r'\(([BCMPA])\)\s*$', name)
            D[code] = {'n': re.sub(r'\s*\([BCMPA]\)\s*$', '', name), 'campus': c.group(1) if c else None, 'v': v}
        out[y] = D
        print(y, len(D), 'gradu')
    json.dump(out, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
