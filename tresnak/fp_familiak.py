"""EHU 'Ciclos Formativos de Grado Superior y Ramas de Conocimiento' (28.11.2018) PDF -> iturriak/fp/zikloak.json.
Bullets are matched to the nearest cycle line by y; columns by x (1 Arte-Hum, 2 Zientziak, 3 Osasuna, 4 Gizarte-Lege, 5 Ing-Ark)."""
import re, json, subprocess, sys
pdf = 'iturriak/fp/familiak_adarrak_2018.pdf'
h = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
COLS = [(510, 1), (523, 2), (536, 3), (549, 4), (562, 5)]
cycles, fams = [], []
kind = 'fp'
for pi, p in enumerate(h.split('<page ')[1:]):
    words = [(float(a), float(b), w) for a, b, c, d, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', p)]
    lines = {}
    for x, y, w in words:
        k = next((k for k in lines if abs(k - y) <= 3), y)
        lines.setdefault(k, []).append((x, w))
    page_cycles = []
    bullets = []
    last_fam_y = last_cyc_y = None
    for y in sorted(lines):
        ws = sorted(lines[y])
        txt = ' '.join(w for x, w in ws)
        if 'Artes Plasticas' in txt and 'Técnico Superior' in txt and not any(x < 180 and re.match(r'\d{3}$', w) for x, w in ws): kind = 'arte'
        if 'Deportiv' in txt and 'Técnico' in txt and kind != 'kirol' and not any(re.match(r'\d{3}$', w) for x, w in ws): kind = 'kirol'
        bullets += [(min(COLS, key=lambda c: abs(c[0] - x))[1], y) for x, w in ws if w == '•' and x > 495]
        left = [w for x, w in ws if x < 180]
        mid = [w for x, w in ws if 180 <= x < 495 and w != '•']
        if left and ' '.join(left) not in ('Familia Profesional',) and not ('Técnico' in left and 'Superior' in left):
            name = ' '.join(left)
            name = re.sub(r'^\d{3}\s+', '', name)
            if last_fam_y is not None and y - last_fam_y <= 14 and fams: fams[-1]['name'] += ' ' + name
            else: fams.append({'name': name, 'kind': kind})
            last_fam_y = y
        if mid and mid != ['Grado', 'Superior']:
            m = re.match(r'^(\d{3})\s+(?:(LOE|Logse|logse)\s+)?(.*)$', ' '.join(mid))
            if m and m.group(3):
                c = {'code': m.group(1), 'plan': (m.group(2) or '').upper(), 'name': m.group(3).strip(), 'fam': len(fams) - 1, 'y': y, 'r': set()}
                cycles.append(c); page_cycles.append(c); last_cyc_y = y
            elif last_cyc_y is not None and y - last_cyc_y <= 14 and page_cycles and not re.match(r'^\d', mid[0]):
                page_cycles[-1]['name'] += ' ' + ' '.join(mid); last_cyc_y = y
    for col, y in bullets:
        if not page_cycles: continue
        c = min(page_cycles, key=lambda c: abs(c['y'] - y) if c['y'] <= y + 4 else abs(c['y'] - y) + 3)
        if abs(c['y'] - y) <= 12: c['r'].add(col)
        else: print('stray bullet', pi + 1, y, col, file=sys.stderr)
out = []
for c in cycles:
    f = fams[c['fam']]
    fam = re.sub(r'\s*\b\d{3}\b\s*', ' ', f['name']).strip().rstrip('/. ').replace(' /', '/')
    kind = f['kind']
    if int(c['code']) >= 900: kind, fam = 'kirol', 'Técnico Deportivo Superior'
    out.append({'fam': fam, 'kind': kind, 'code': c['code'], 'plan': c['plan'],
                'name': re.sub(r'\s+', ' ', c['name']).rstrip('. '), 'r': sorted(c['r'])})
json.dump(out, open('iturriak/fp/zikloak.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'cycles;', sum(1 for c in out if not c['r']), 'without branch')
