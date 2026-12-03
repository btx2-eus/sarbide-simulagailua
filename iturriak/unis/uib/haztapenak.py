#!/usr/bin/env python3
"""Illes Balears (UIB): haztapen-parametroak (2027-28) → haztapenak.json {graduaren izena: {rama, ikasgaia: koef}}.

Erabilera: python3 haztapenak.py   (pdftotext behar da)

Iturria: "Paràmetres de ponderació · Any acadèmic 2027-28" (pdf/parametres_2027-28.pdf; Acord normatiu de dia 10 de
juliol de 2026; estudis.uib.cat → Accés → Paràmetres de ponderació). Bost orri, adar bakoitzeko bat (Arts i Humanitats,
Ciències, Ciències de la Salut, Ciències Socials i Jurídiques, Arquitectura i Enginyeries): errenkadak = ikasgaiak,
zutabeak = graduak. Zenbakiak `pdftotext -bbox`-en posizioetatik: zutabeak x-en multzokatuta (orri bakoitzeko
gradu-kopurua egiaztatzen da), ikasgaia ezkerreko testutik (bi lerroko izenak barne).
Orriaren adarra = UIBren gradu-sailkapena (webguneko menuarekin bat dator; adib. Matematika → Ingeniaritza).
Ez dira gordetzen (Euskadiko batxilergoan ez daude): "Llengua Catalana i Literatura II" eta "Cultura Audiovisual II".
"Llengua Castellana i Literatura II" → `gaztelania`; "Segona Llengua Estrangera II" → `atzerri2`.
"""
import json, os, re, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'parametres_2027-28.pdf')
COLS = {  # orria (= adarra) → graduak, ezkerretik eskuinera (PDFko goiburuak)
    1: ['Belles Arts (ADEMA)', 'Estudis Anglesos', 'Filosofia', 'Història', "Història de l'Art",
        'Llengua i Literatura Catalanes', 'Llengua i Literatura Espanyoles'],
    2: ['Biologia', 'Bioquímica', 'Ciències de la Mar', 'Física', 'Matemàtiques i Física', 'Química'],
    3: ['Farmàcia', 'Fisioteràpia', 'Infermeria', 'Medicina', 'Nutrició Humana i Dietètica (ADEMA)',
        'Odontologia (ADEMA)', 'Psicologia'],
    4: ["Administració d'Empreses", "Administració d'Empreses i Turisme", "Ciències de l'Activitat Física i de l'Esport",
        "Direcció Hotelera (Escola Universitària d'Hoteleria)", 'Dret', "Dret i Administració d'Empreses", 'Economia',
        'Economia i Turisme', 'Educació Infantil', 'Educació Infantil i Educació Primària', 'Educació Primària',
        'Educació Social', 'Geografia', 'Pedagogia', 'Relacions Laborals', 'Treball Social', 'Turisme'],
    5: ['Edificació', 'Enginyeria Agroalimentària i del Medi Rural', 'Enginyeria Electrònica Industrial i Automàtica',
        'Enginyeria Informàtica', 'Enginyeria Informàtica i Matemàtiques', 'Enginyeria Telemàtica',
        'Enginyeria Telemàtica i Matemàtiques', 'Matemàtiques'],
}
SUB = [  # izen normalizatuaren hasiera → ikasgaiaren id-a (None = ez da gordetzen)
    ('analisimusical', 'musika_analisia'), ('artsesceniques', 'arte_eszenikoak'), ('biologia', 'biologia'),
    ('cienciesgenerals', 'zientzia_orokorrak'), ('coritecnicavocal', 'korua'), ('culturaaudiovisual', None),
    ('dibuixartistic', 'marrazketa_artistikoa'), ('dibuixtecnicaplicat', 'marrazketa_teknikoa_ap'),
    ('dibuixtecnic', 'marrazketa_teknikoa'), ('disseny', 'diseinua'), ('empresaidisseny', 'enpresa'),
    ('fisica', 'fisika'), ('fonamentsartistics', 'oinarri_artistikoak'), ('geografia', 'geografia'),
    ('geologia', 'geologia'), ('grec', 'greziera'), ('historiadelafilosofia', 'filosofiaren_historia'),
    ('historiadelamusica', 'musika_historia'), ('historiadelart', 'artearen_historia'),
    ('historiadespanya', 'espainiako_historia'), ('llenguacastellana', 'gaztelania'), ('llenguacatalana', None),
    ('literaturadramatica', 'literatura_dramatikoa'), ('llati', 'latina'), ('matematiquesaplicades', 'mate_gz'),
    ('matematiques', 'matematika'), ('movimentsculturals', 'mugimenduak'), ('quimica', 'kimika'),
    ('segonallengua', 'atzerri2'), ('tecniquesdexpressio', 'teknika_grafikoak'), ('tecnologiaienginyeria', 'teknologia'),
]


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', s)


def subj(t):
    n = norm(t)
    for k, v in sorted(SUB, key=lambda x: -len(x[0])):
        if n.startswith(k):
            return k, v
    raise SystemExit('ikasgai ezezaguna: ' + t)


def main():
    out = subprocess.run(['pdftotext', '-bbox', PDF, '-'], capture_output=True, text=True, check=True).stdout
    res, n, skipped = {}, 0, set()
    for p, pg in enumerate(out.split('<page ')[1:], 1):
        W = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in
             re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)]
        V = [w for w in W if re.fullmatch(r'0,[12]', w[4])]
        cl = []
        for x in sorted((w[0] + w[2]) / 2 for w in V):
            if cl and x - cl[-1][-1] < 12:
                cl[-1].append(x)
            else:
                cl.append([x])
        cx = [sum(c) / len(c) for c in cl]
        assert len(cx) == len(COLS[p]), (p, len(cx))
        x0 = min(w[0] for w in V) - 15
        top = min(w[1] for w in V) - 12
        lab = [w for w in W if w[2] < x0 and w[1] > top]
        for name in COLS[p]:
            res[name] = {'rama': p}
        for v in V:
            yc = (v[1] + v[3]) / 2
            ws = sorted([w for w in lab if abs((w[1] + w[3]) / 2 - yc) < 9], key=lambda w: (round(w[1]), w[0]))
            k, s = subj(' '.join(w[4] for w in ws))
            n += 1
            if s is None:
                skipped.add(k)
                continue
            d = res[COLS[p][min(range(len(cx)), key=lambda i: abs(cx[i] - (v[0] + v[2]) / 2))]]
            assert s not in d, (d, s)
            d[s] = float(v[4].replace(',', '.'))
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'gradu,', n, 'zenbaki; gorde gabe:', sorted(skipped), file=sys.stderr)


if __name__ == '__main__':
    main()
