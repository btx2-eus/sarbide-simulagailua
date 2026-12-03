# Gaztela-Mantxa: Gaztela-Mantxako Unibertsitatea (UCLM)

Unibertsitate publiko bakarra, sei campusetan: Albacete, Ciudad Real, Almadén, Cuenca, Toledo eta Talavera de la Reina.

Eskaera-muga: "por orden de preferencia, hasta un máximo de nueve opciones" (UCLMren Normativa de admisión a estudios universitarios oficiales de grado) → `max: 9`.

## Eraiki

```
python3 haztapenak.py   # → haztapenak.json (2027-28)
python3 sortu.py        # ebakiak.txt + haztapenak.json → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: UCLMren Power BI panela "Notas de Corte" (https://www.uclm.es/es/perfiles/preuniversitario/acceso/preinscripcion/ponderacionesynotascorte orritik estekatua). Errenkada bat urte × readmisio × gradu bakoitzeko: Curso, Readmisión (Admisión-Inicial, Readmisión-1…8), Campus, Cod Plan, Estudio, "Cupo General" (`8.810 - O` erara).
- Panelak ez du PDF edo CSV esportaziorik; datuak nabigatzailetik bildu ziren (iragazkiak + taula irakurrita) 2026-12-03an, eta `ebakiak.txt`-n daude: `urtea|campusa|Cod Plan|Admisión-Inicial|azken readmisioa|readmisio-zenbakia[|izena]`. Urteko azken readmisioa: 2022/23 → 4., 2023/24 → 6., 2024/25, 2025/26 eta 2026/27 → 8.
- Erreferentzia = urteko **azken readmisioko** kupo orokorreko nota (prozesuaren amaiera). Hasierako onarpenekoa (`Admisión-Inicial`) ere gordetzen da, baina ez da erabiltzen.
- Letrak (PDF ofizialen legenda, adib. 2025/26ko lehen onarpena, Wayback):
  - `O` (ohiko deialdia) eta nota > 5 → `c`.
  - `E` (ohiz kanpoko deialdia: ohiko deialdiko guztiak onartu ziren) → `f: "E"`, `c` = nota hori.
  - `C` (batxilergo homologatua: ohiko eta ohiz kanpoko deialdietako guztiak onartu ziren) eta `S` (ikasketen aldiberekotasuna: beste ikasketarik egingo ez duten guztiak onartu ziren) → `"*"` (plaza libreak; 5 nahikoa).
- Panelean ez dauden graduak "matrícula directa" dira ("No se incluyen las titulaciones de matrícula directa"): plaza guztiak bete gabe → `"*"`. Gradu batek urte batean daturik ez badu baina lehenago bai, urte horretan ere `"*"`; lehen agerpenaren aurreko urteak ez dira erakusten. Inoiz agertu ez direnek (adib. Historia, Almadéngo graduak) 2026 bakarrik dute (`"*"`).
- Kode-aldaketak (`OLDCODES`): Medikuntza 331/332 → 428/429, Farmazia 376 → 426, Arkitektura 378 → 427 → 434 ("Fundamentos de Arquitectura"), Ekonomia 316 → 435, Ingeniería Civil 345 → 430, Erizaintza-Podologia D011 → D024, Zuzenbidea-Ekonomia D001 → D019. Gainerakoak 2026ko kode berarekin.
- Oharra: 2025/26ko bilketan lehen bi errenkadak (301, 302) galdu ziren eta eskuz osatu ziren panelean bertan.

## Graduak

- Plazen eskaintzako (`pdf/oferta_plazas_2026-27.pdf`, Gobernu Kontseilua 2026-03-24) gradu-campus guztiak → **105 gradu**. Plazak eskuz kopiatuta `PLACES`-en (izen normalizatua → plazak).
- Gakoa: campusaren lehen 3 letrak + izen normalizatuaren hitzen lehen 5 letrak (adib. `alb_medic`, `tol_derec_estud_inter`); Power BI-ko kodeak aldatzen direnez, ez dira gakoan erabiltzen.
- Izenak gaztelaniaz bi hizkuntzetan; gradu bikoitzak "A + B" erara (ADE zabalduta).

## Haztapenak

- Iturria: "Parámetros de ponderación para estudiantes que superen la PAU · Admisión a estudios de Grado. Curso 2027/28 y curso 2028/29" (Secretaría General), `pdf/ponderaciones_2027-28.pdf`.
- `haztapenak.py`: orri bakarra; ezkerrean campus bakoitzeko "X"-ak, eskuinean ikasgai-zutabeak goiburu biratuekin → 67 errenkada, 32 zutabe, 852 zenbaki.
- PDFaren metadatuek `pdftotext -bbox` hausten dute: script-ak lehenik `pdftocairo -pdf`-rekin berridazten du aldi baterako fitxategi batean.
- Hizkuntzak: "Segunda Lengua Extranjera II: X" zutabe bananduak → `atzerri2` = frantsesa eta alemanaren txikiena. Bat ez datorren kasu bakarra (RRLL y Desarrollo de RRHH: ingelesa eta italiera 0,2, frantsesa eta alemana 0) → `atzerri2~ingelesa` / `atzerri2~italiera` (hizkuntzaren araberako balioa; ikaslea onarpen-fasean hizkuntza aukeratzen du) eta graduaren oharra.
- Izen desberdinak `WALIAS`-en (haztapen-taula → plazak) eta `PALIAS`-en (Power BI → plazak). Haztapen-errenkada guztiak erabiltzen dira.

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: kupo orokorreko plazak onarpen-notaren arabera esleitzen dira; berdinketan bakarrik du lehentasuna graduaren adar bereko modalitate-ikasgaia edo zikloa duenak (UCLMren onarpen-araudia). `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-03.

## Urtero berrikusi

- Azaroan, Power BI panela: urte berria hautatu (Admisión-Inicial + readmisio guztiak), errenkadak bildu eta `ebakiak.txt`-ra gehitu (zaharrena kendu); 2026ko izenak urte berrikoekin ordeztu. Kode berriak edo desagertuak → `OLDCODES`, `PALIAS`.
- Plazen eskaintza berria (martxoan, Gobernu Kontseilua) → `pdf/oferta_plazas_AAAA-AA.pdf` eta `PLACES`.
- Haztapen berriak → `pdf/ponderaciones_AAAA-AA.pdf` eta `haztapenak.py`.
