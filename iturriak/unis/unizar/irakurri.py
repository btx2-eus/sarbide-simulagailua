"""Zaragozako Unibertsitateko "Notas mínimas de ingreso" PDFak (testu-geruzarekin) irakurtzen ditu.
Erabilera: python3 irakurri.py  → ebakiak.json {urtea: {"CAMPUS|IZENA": {"c": 9.38, "ph": "Or"|"Ex"}}}

Kupo orokorra (EvAU-PAU / UNED / LH) bakarrik: lerroaren lehen zenbakia eta haren fasea
(Or = ohiko fasea; Ex = ezohiko fasea: ohikoan plaza guztiak ez ziren bete).
"""
import re, json, subprocess, os

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {2022: 'grados2223.pdf', 2023: 'grados2324o.pdf', 2024: 'grados2425f.pdf',
         2025: 'grados2526d.pdf', 2026: 'grado2627d.pdf'}  # "Definitivas" (prozesuaren amaiera)
CAMPUS = ('ZARAGOZA', 'LA ALMUNIA', 'HUESCA', 'TERUEL')
ROW = re.compile(r'^(\S.*?)\s{2,}(\d{1,2},\d{2,3})\s*\(?(Or|Ex)\)?')


def read(pdf):
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, pdf), '-'], capture_output=True, text=True).stdout
    out, campus = {}, None
    for line in txt.splitlines():
        s = line.strip()
        if s in CAMPUS:
            campus = s
            continue
        m = ROW.match(line)
        if m and campus:
            name = re.sub(r'\s+', ' ', m.group(1)).strip()
            k = f'{campus}|{name}'
            assert k not in out, (pdf, k)
            out[k] = {'c': float(m.group(2).replace(',', '.')), 'ph': m.group(3)}
        elif campus and re.match(r'^[A-ZÁÉÍÓÚÑ]', line) and not line.startswith(('Or:', 'FECHA')):
            out.setdefault('_nocut', []).append(f'{campus}|{s[:90]}')
    return out


if __name__ == '__main__':
    res = {y: read(f) for y, f in FILES.items()}
    json.dump(res, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=0)
    for y, d in res.items():
        print(y, len([k for k in d if k != '_nocut']), 'nocut:', d.get('_nocut', []))
