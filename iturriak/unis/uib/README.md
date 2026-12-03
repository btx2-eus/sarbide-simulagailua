# Balear Uharteak: Universitat de les Illes Balears (UIB)

UIB da Balear Uharteetako unibertsitate publiko bakarra: Palma (campus nagusia), Eivissa eta Menorca (unibertsitate-egoitzak), eta hiru zentro atxiki: Escola Universitària ADEMA (Palma), Escola Universitària d'Hoteleria de les Illes Balears eta Escola Universitària de Turisme del Consell Insular d'Eivissa i Formentera.

Eskaera-muga: "Seleccionar els estudis per ordre de preferència (màxim 6)" (aurre-matrikularako gida, PAU gainditua duten ikasleak; `pdf/guia_preinscripcio_PAU_2026.pdf`) → `max: 6`. LHko tituludunen gidak muga bera du.

## Eraiki

```
python3 lh_adarrak.py   # → lh_adarrak.json (LHko adarrak: EHUrekiko aldeak)
python3 haztapenak.py   # → haztapenak.json (2027-28)
python3 prozesuak.py    # → prozesuak.json + html/notes-de-tall_AAAA-MM-DD.html (sarea, ~60 eskaera)
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: "Notes i grups de tall" (estudis.uib.cat → Admissió). Orri nagusiaren lehen atala = kupo orokorra ("PAU i Cicles Formatius", 60 gradu); gradu bakoitzak "Processos anteriors" orria du (`…/grau/<izena>/<KODEA>/notesTallPla.html`), azken hiru ikasturteetako prozesu guztiekin (nota, taldea, itxaron-zerrenda, prozesua, data). `prozesuak.py`-k guztiak `prozesuak.json`-en gordetzen ditu.
- Ebaki-nota = **ohiko deialdiko azken prozesua** (7. prozesua "(JUN)", iraila), orri nagusiko "Nota de tall" eta hurrengo urteko "Nota final" bera. Ezohiko onarpen-deialdiko prozesuak ("(EXT)", iraila) ez dira kontuan hartzen: ohiko deialdian plazak bete gabe geratu ziren graduetan egiten dira.
- 2024-2026: `prozesuak.json`. 2023 eta 2022: orri nagusiaren Wayback Machine kopiak (`html/wayback_2023-12-09.html` → 2023-24; `html/wayback_2023-06-02.html` → 2022-23). Egiaztapena: 2023-12ko kopiaren "Nota final 2022-23" = 2023-06ko "Nota de tall" gradu guztietan. Pedagogiaren 2022ko errenkada hutsik dago → urte hori gabe.
- Plan-kode zaharrak (`sortu.py`, `G`-ko 5. zutabea): GMIN → GMI2, GMT3 → GMT5, GMA2 → GMA3, GAD2 → GAD3, GPD2 → GPD3, GPS2 → GPS3, GGE2 → GGE3, GDHO → GDH2, `primaria_GEIP` → `infantil-primaria_GEIP`, GEAM → GECA.
- Taldeak (azken prozesuko "Grup de tall"; ordre de prelació general):
  - `A` batxilergoa + PAU edo adarrari atxikitako LH, ohiko deialdia; `A1` gainera onarpen-proba gaindituta → bandera gabe.
  - `B`, `B1` berdin, PAUren ezohiko deialdia → `f: "E"` (`c` = ezohikoko azken onartua).
  - `C` adarrari atxiki gabeko LH → `f: "P"` (`c` = lehentasunik gabeko LHko azken onartua).
  - `E` (batxilergoa PAUrik gabe, kasu bereziak) edo talderik gabe 5,000 → `f: "*"`.
- Plazak: 2026-27ko numerus clausus (`pdf/oferta_places_2026-27.pdf`, I. eranskina); aurreko urteak `null`.

## Graduak

- `sortu.py`-ko `G` taula, eskuz: kodea, izena gaztelaniaz (bi hizkuntzetan), haztapen-zutabea, campusa (Palma / Eivissa / Menorca / online), plazak, kode zaharrak, oharrak → **60 gradu**.
- Oharrak: zentro atxikiak; Odontologia eta Belles Arts ingelesez (ADEMA); Hezkuntza Sozialeko online gradua; Ingeniaritza Agroelikagaiaren gradu berritua (haztapenak izen zaharrarekin).
- Baldintzak (`req`): Haur Hezkuntza, Lehen Hezkuntza eta bien gradu bikoitza: UIBren onarpen-proba (`A1` taldea); Odontologia (ADEMA, gaztelaniaz): ADEMAren onarpen-proba 2025etik.

## Haztapenak (2027-28)

- "Paràmetres de ponderació · Any acadèmic 2027-28" (Acord normatiu de dia 10 de juliol de 2026; `pdf/parametres_2027-28.pdf`). Bost orri, adarka; errenkadak ikasgaiak eta zutabeak graduak. `haztapenak.py`-k zenbakiak `pdftotext -bbox`-en posizioetatik irakurtzen ditu (45 gradu, 412 zenbaki; orri bakoitzeko zutabe-kopurua egiaztatzen du).
- Ez dira gordetzen (Euskadiko batxilergoan ez daude): Llengua Catalana i Literatura II eta Cultura Audiovisual II. "Llengua Castellana i Literatura II" (Hezkuntza, JFKZ…) → `gaztelania`; "Segona Llengua Estrangera II" → `atzerri2`.
- Gradu bikoitzek beren zutabea dute PDFan.

## LHko lehentasuna

Bai, badago: "a l'ordre de prelació tendran preferència les sol·licituds amb títol de tècnic superior adscrit a la branca de coneixement del grau" (2018-19tik; estudis.uib.cat → Accés amb el títol de tècnic superior). Prelazio-ordenan `A` taldean daude (batxilergokoekin), eta atxiki gabeko LHkoak `C` taldean.

- Graduaren adarra = UIBren sailkapena (haztapen-PDFaren orria eta webguneko menua bat datoz): adib. **Matematika eta haren gradu bikoitzak (informatika, telematika) Ingeniaritza eta Arkitekturan**; Matematika eta Fisika gradu bikoitza Zientzietan; JFKZ Gizarte eta Lege Zientzietan.
- Taula: "Vinculació dels títols de tècnic superior o equivalent a branques de coneixement" (`pdf/branques_cfgs.pdf`, 126 titulu katalanez). `lh_adarrak.py`-k ● ikurrak posizioz irakurtzen ditu eta izenak EHUren zerrendarekin parekatzen ditu. 8 zikloren adarrak desberdinak dira (`fpR`): Documentación y administración sanitarias [2, 3], Fabricación de productos farmacéuticos, biotecnológicos y afines [2, 3, 5], Mediación comunicativa [1, 3, 4], Organización del mantenimiento de maquinaria de buques [2, 5], Organización y control de obras de construcción [2, 5], Ortoprótesis y productos de apoyo [2, 3], Programación de la producción en moldeo de metales y polímeros [5], Ganadería y asistencia en sanidad animal [2, 3, 5].
- Taulan ez dauden zikloak (LOE titulu berriagoak, LOGSE batzuk, arte plastikoak) EHUren adarrekin geratzen dira. Kirol-teknikariak (`pdf/branques_esport.pdf`): Osasun eta Gizarte Zientziak, EHUren berdina. Egiaztatua 2026-12-03.

## Urtero berrikusi

- Irailean-urrian (7. prozesuaren ondoren): `python3 prozesuak.py` (orri nagusia `html/`-n gordetzen da) eta `sortu.py`-ko `YEARS` (urte berria gehitu, zaharrena kendu). Gradu edo plan-kode berriak → `G` (kode zaharra 5. zutabean). Prozesuen orriek hiru urte dituzte; zaharragoetarako Wayback kopiak.
- Plazak: oferta berria (martxoan) → `G`-ko 4. zutabea eta `pdf/`.
- Haztapenak: urteko PDF berria → `pdf/`, `haztapenak.py`-ko `PDF` eta `COLS` (graduen ordena orriz orri).
- LHko taula aldatzen bada → `pdf/branques_cfgs.pdf` eta `lh_adarrak.py` (126 titulu egiaztatzen ditu).
