# Madril: unibertsitate publikoak (barruti bakarra, DUM)

UCM, UAM, UAH, UC3M, UPM eta URJC. Madrilen eskaera bakarra egiten da sei unibertsitateentzat (gehienez 12 gradu, lehentasun-ordenan), beraz pakete bakarra da (`code: madrid`), eta unibertsitatea gradu bakoitzaren campusean agertzen da ("UCM", "URJC · Móstoles"…).

## Eraiki

```
python3 ebakiak.py 2026 NotasCorte_DUM_2026_septiembre.pdf > ebakiak_2026.jsonl   # urte bakoitzeko
python3 haztapenak.py Ponderaciones_2027_2028.pdf > haztapenak_2027_2028.json
python3 sortu.py            # → pack.json + lotura.json (gradua → haztapen-lerroa, berrikusteko)
```

## Ebaki-notak

- Iturria: "Notas de corte" DUM (Madrilgo Erkidegoa / unibertsitateak), urte bakoitzeko PDF bat, testu-geruzarekin. 2022–2025: UC3Mren artxiboa (https://www.uc3m.es/grado/admision/notas-corte); 2026: iraileko bertsioa (ohikoa + ezohikoa).
- Zutabea: **Grupo 1** (PAU + LH), **ohiko deialdia**. `ebakiak.py`-k `pdftotext -bbox` erabiltzen du: Grupo 1 / Ord. goiburuaren x-posizioa, kodea (4 digitu), izena (lerro anitzekoa izan daiteke) eta atala (unibertsitatea, jakintza-adarra, gradu bikoitzak, zentro atxikiak).
- Kodeak egonkorrak dira urte artean → aurreko urteak kodearen bidez lotzen dira (izena aldatu bada ere).
- 5,000 = eskatzaile guztiak sartu ziren. "-----" = ez zegoen plazarik talde/deialdi horretan → urte hori ez da gordetzen.
- **Zentro atxikiak** (CES Cardenal Cisneros, Don Bosco, La Salle, TAI, CEDEU, ESIC…) kanpo: pribatuak dira (matrikula garestiagoa).
- Plazak: PDF hauetan ez daude → `p: null`.
- Kontrastea: `pdftotext -layout`-ekin alderatuta, desberdintasun guztiak izena bi lerrotan dagoen errenkadak ziren (layout-testuan ezohiko zutabea hartzen zen); bbox-ekoak zuzenak (2026-12-01, begiz egiaztatua).
- Izen zatituak eskuz zuzenduta (`NAME_FIX`): 0320, 0347, 0779.

## Haztapenak (2027-28)

- "Parámetros de ponderación de las materias de modalidad en las universidades públicas madrileñas 2027-2028" (Madrilgo Erkidegoa, 2026-11-10). Matrize handia: gradua (unibertsitatea) × 27 ikasgai. `haztapenak.py`-k balioak x-posizioaren arabera zutabeari esleitzen dizkio (zutabeak beti leku berean).
- **Filosofiaren Historia / Espainiako Historia**: "sólo de fase de admisión" → `filosofiaren_historia@adm` / `espainiako_historia@adm` gakoak. Txantiloian, `@adm` gakoak onarpen-faseko azterketekin bakarrik bat egiten dute (`examOf`); sarbide-fasekoak ez du haztatzen.
- (1) oharra: Filosofiaren Historia bakarrik (Psikologia UAM, URJC). (2) oharra: bigarren atzerriko hizkuntza, frantsesa bakarrik → graduaren oharra eta `atzerri2~<hizkuntza>: 0` beste hizkuntzetarako (ikasleak onarpen-fasean hizkuntza aukeratzen du).
- "Lengua Extranjera adicional" → `atzerri2`.
- Gradu bikoitz batzuk bi adarretan agertzen dira; bi lerroak desberdinak badira, koefiziente altuena (`conflicts` JSONean: Ing. Informática - Matemáticas UAM).
- Lotura: unibertsitatea + izenaren osagaiak (laburdurak zabalduta: ADE, Admón., RR.HH., Ing.…; gradu bikoitzak multzo gisa, ordena axola gabe; UC3M "A y B"). Automatikoki lotzen ez direnak `MAP`-en (aipamenak, PARS, Máster bikoitzak, titulu internazionalak…). `lotura.json`-en dago gradu bakoitzaren lerroa; berrikusi urtero.

## Baldintzak (`req`)

Normas de solicitud 2026-27 (3.3 eta 2.2): Lehen Hezkuntza (Gaztelania ≥ 5 sarbide-fasean edo onarpen-nota ≥ 9), proba espezifikoak (UPM JFKZ, UCM-Sorbona Zuzenbidea, URJC ingelesezko graduak eta Itzulpengintza). Urtero berrikusi.

## Mugak

- Gradu-izenak gaztelaniaz (izen ofizialak) bi hizkuntzetan.
- Jakintza-adarra: PDFko ataletik; gradu bikoitzetan, osagaien adarrak (unibertsitate berean aurkitzen badira).
- Campusa: izenaren parentesitik (Móstoles, Fuenlabrada, Vicálvaro, Alcorcón, Aranjuez, Colmenarejo, Leganés, Guadalajara…); UAH lehenetsia Alcalá de Henares; UCM/UAM/UPM: Madril hiria (ez da idazten).

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik (EHUn bai): plazak onarpen-notaren arabera esleitzen dira. Iturria: DUM 2026-27 akordioa, 11. atala. RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`; simulagailuak ohar hori erakusten du LH bidean. Egiaztatua 2026-12-02.
