#!/usr/bin/env python3
"""Illes Balears (UIB): ebaki-noten prozesu guztiak (kupo orokorra, "PAU i Cicles Formatius") → prozesuak.json.

Erabilera: python3 prozesuak.py   (sarea; ~60 eskaera, 1 s-ko tartearekin)

Iturria: "Notes i grups de tall" (estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/admissio/notes-de-tall).
Orri nagusia `html/notes-de-tall_AAAA-MM-DD.html`-n gordetzen da (data = deskarga-eguna); bertako lehen ataleko
(PAU i Cicles Formatius) gradu bakoitzaren "Processos anteriors" orria (…/grau/<izena>/<KODEA>/notesTallPla.html)
deskargatzen da: azken hiru ikasturteetako prozesu guztiak (nota, taldea, itxaron-zerrenda, prozesua, data).
Irteera: {"<izena>_<KODEA>": {"izena": …, "fakultatea": …, "urteak": {"AAAA": [[nota, taldea, itxaron, prozesua, data], …]}}}.
"""
import datetime, html, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/admissio/notes-de-tall'


def curl(url):
    for i in range(4):  # zerbitzariak batzuetan konexioa mozten du
        r = subprocess.run(['curl', '-sSL', '-m', '120', '--http1.1', '-A', 'Mozilla/5.0', url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode('utf-8')
        time.sleep(3)
    raise SystemExit('ezin da deskargatu: ' + url)


def txt(x):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', x)).split())


def main():
    s = curl(URL)
    open(os.path.join(HERE, 'html', f'notes-de-tall_{datetime.date.today()}.html'), 'w').write(s)
    t = s[s.find('PAU i Cicles'):]
    deg, fac = [], ''
    for m in re.finditer(r'<h[1-5][^>]*>(.*?)</h[1-5]>|<tr[^>]*>(.*?)</tr>', t, flags=re.S):
        if m.group(1):
            h = txt(m.group(1))
            if not h.startswith('Informació'):
                fac = h
            continue
        link = re.findall(r'href="([^"]*/grau/([^/"]+)/([^/"]+)/notesTallPla\.html)"', m.group(2))
        if not link:
            continue
        code = link[0][1] + '_' + link[0][2]
        if any(d[0] == code for d in deg):  # hurrengo kupoa hasi da
            break
        cells = [txt(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), flags=re.S)]
        deg.append((code, cells[0], fac, link[0][0]))
    print(len(deg), 'gradu', file=sys.stderr)
    out = {}
    for code, name, fac, url in deg:
        p = curl(url)
        p = re.sub(r'(?s)<div id="popup.*?<div class="popup-overlay"[^>]*>.*?</div>', '', p)
        yrs = {}
        for m in re.finditer(r'<div id="(\d{4})-\d\dGEN_content">(.*?)</table>', p, flags=re.S):
            rows = []
            for tr in re.findall(r'<tr>(.*?)</tr>', m.group(2), flags=re.S):
                c = [txt(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, flags=re.S)]
                if c:
                    assert len(c) == 5, (code, c)
                    rows.append(c)
            yrs[m.group(1)] = rows
        out[code] = {'izena': name, 'fakultatea': fac, 'urteak': yrs}
        time.sleep(1)
    json.dump(out, open(os.path.join(HERE, 'prozesuak.json'), 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
