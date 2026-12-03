# Andaluzia: unibertsitate publikoak (Distrito Único Andaluz, DUA)

Aurre-matrikula bakarra bederatzi unibertsitateentzat: Almería (UAL), Cádiz (UCA), Córdoba (UCO), Granada (UGR), Huelva (UHU), Jaén (UJA), Málaga (UMA), Pablo de Olavide (UPO) eta Sevilla (US). Zentro atxikiak ere bai (oharrarekin).

Eskaera-muga: "indicará por orden de preferencia todas las titulaciones y centros…" (Procedimiento de admisión 2026-27, `pdf/procedimiento_admision_2026-27.pdf`): mugarik ez. Aplikazioak 30 onartzen ditu gehienez → `max: 30`.

## Eraiki

```
python3 haztapenak.py   # → haztapenak.json (macOS: pdftoppm, pdftotext, swiftc)
python3 lotura.py       # → lotura.json (sarea: DUAren gradu ↔ ziklo lotura)
python3 lh_adarrak.py   # → lh_adarrak.json (LHko lehentasuna: fpR, fpC, fpAll)
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: DUAren "Notas de corte de años anteriores" bilatzailea, CSV esportazioa (POST `univpet=&familia=&anio=AAAA&titulpet=` → `g_not_cor_anteriores_csv.php`). `csv/nc_2022.csv` … `csv/nc_2026.csv` (ISO-8859-1, `;`). Errenkada bat eskaera-kode (PETICION) bakoitzeko = gradu × zentro; **GENERAL** zutabea (kupo orokorra).
- Legenda (DUA):
  - `6,197 PREF` → `c` (batxilergokoentzat eta zikloa lehentasunezkoa dutenentzat; lehentasunik gabeko LHkoak atzetik doaz).
  - `5,850 N.P.` → `f: "P"`: batxilergokoentzat eta lehentasunezko zikloentzat 5 nahikoa; lehentasunik gabeko zikloentzat, zifra hori.
  - `5,000` (atzizkirik gabe, edo ≤ 5) → `"*"` (plaza libreak).
- Gakoa: PETICION kodea (urteetan egonkorra). Kodea aurreko urtean ez badago, unibertsitate + zentro + izen normalizatua.
- Plazak: CSVak ez ditu → `p: null`.

## Graduak

- 2026ko CSVko 629 errenkada → **629 gradu**. Izenak CSVtik (maiuskulak → `title()`), bi hizkuntzetan gaztelaniaz.
- Campusa: `UAL · Almería` erara. Hiria zentroaren izenetik (`TOWN_RE`: Algeciras, Jerez, La Línea, Belmez, Ceuta, Melilla, Linares, Úbeda, Ronda, Antequera, Osuna) edo `TOWN_CENTRE`-tik (UCAren Puerto Realeko campuseko zentroak, Jerezko Zuzenbide Fakultatea, UHUren ETSI La Rábidan → Palos de la Frontera); bestela unibertsitatearen hiria. Hiri berean gradu bera bi zentrotan badago, zentroaren izena ere bai.
- Zentro atxikiek (`(ADS)`) oharra dute.

## Haztapenak

- Iturriak:
  - BOJA 192 (2025-10-06), DUAren Batzordearen 2025-05-15eko Akordioa, `pdf/ponderaciones_2027-28_BOJA192-2025.pdf` (3.-12. orriak). BOJA 207-k (2025-10-28, `pdf/ponderaciones_aplicacion_BOJA207-2025.pdf`) zehazten du "a partir del curso 2026-2027" = 2026-27an deitutako onarpena → **2027-28ko sarrera**.
  - BOJA 112 (2026-06-12), 2026-06-01eko Akordio osagarria (gradu berriak), `pdf/ponderaciones_complementarias_BOJA112-2026.pdf`, 4. orria (2027-28). Izen bera bi tauletan badago, honek agintzen du.
- **Letra-tipoaren arazoa**: taulek ez dute Unicode maparik (pdftotext-ek "ТяУ" = 0,1, "ТяФ" = 0,2 ematen du; testua irakurtezina). `haztapenak.py`-k:
  - zenbakiak `pdftotext -bbox`-en posizioetatik hartzen ditu (zehatzak);
  - orria 300 dpi-ra marrazten du eta taularen lerroak bilatzen ditu (`tresnak/vrules.swift`, `tresnak/rules.swift`): zutabeak (ordena finkoa, `COLS192`/`COLS112`, goiburuetatik eskuz egiaztatua) eta errenkadak;
  - gradu-izenak macOS Visionekin irakurtzen ditu (`tresnak/ocr.swift`); OCR akatsak `FIX`-en.
  - Emaitza: 233 + 11 errenkada, 2.840 + 147 zenbaki; laginak orrien irudiekin alderatuta (2026-12-03). OCRak bertsio batetik bestera alda daitekeenez, `haztapenak.json` da erreferentzia.
- Hizkuntza: "Segunda Lengua Extranjera II" → `atzerri2`. Ingelesa (lehen atzerriko hizkuntza) ez da haztatzen.
- **Matematika-araua** (Akordioaren 4. puntua): Matemáticas II eta Matemáticas Aplicadas a las CC. SS. II biek 0,2 badute, onena bakarrik kontatzen da, beste ikasgai desberdin batekin → paketean `mathOne: true` (txantiloian `pick2()`, `bonusFor`, `topCoefs`, `top2`).
- CSVko izenak → taulako izenak: izen normalizatua (azentu, parentesi, hizkuntza-aldaera eta "+" ordenarik gabe); bestela `WALIAS`/`WALIAS_RAW`. Taulan ez dauden energia eta meatzaritzako ingeniaritza berriek (`WNOTE`) taulako balio bereko errenkada bat dute, oharrarekin (adarreko ingeniaritza guztiek balio berak dituzte).

## LHko lehentasuna

Bai, badago: "En primer lugar serán atendidos dentro del cupo de que se trate, quienes hayan obtenido un título relacionado con la rama del conocimiento en el que se incardine los estudios de grado solicitados" (DUAren 2017-03-22ko Akordioa, BOJA 81, 2017-05-02, `pdf/fp_familia_rama_BOJA81-2017.pdf`; aldaketa: BOJA 245, 2018-12-20, Psikologia, `pdf/fp_psicologia_BOJA245-2018.pdf`).

- Lotura ofiziala: DUAren "Relación de vinculación entre Grados y Ciclos Formativos" (`lotura.py` → `lotura.json`, 270 gradu × 227 ziklo).
- `lh_adarrak.py`-k datu horietatik ateratzen du:
  - zikloen adarrak (adar bakarreko graduetatik; araua garbia da: % 100 edo < % 10) eta EHUren taularekiko 20 aldeak → `fpR` (LOEko aeronautikako bost tituluak eta "Formación para la movilidad segura y sostenible" ez daude DUAren zerrendan → `[]`);
  - graduen salbuespenak → `fpC` (Psikologia: Educación Infantil, Integración Social, Mediación Comunicativa, Prevención de Riesgos Profesionales; Veterinaria: Ganadería; Fisika: Proyectos de Obra Civil; Materialen eta Kimika-ingeniaritzak: Laboratorio de Análisis y de Control de Calidad);
  - ÁREA = SIN diren gradu bikoitzak (28): DUAk bi adarrei lotutako zikloak bakarrik ematen ditu → `rama` = bi adarrak, `fpAll: true` (txantiloian `hasPrio`: `every`).
- Eredua DUAren zerrendaren berdina da gradu guztietan (script-ak egiaztatzen du). Egiaztatua 2026-12-03.

## Urtero berrikusi

- Urrian-azaroan, DUAren CSV berria (`anio=AAAA`) → `csv/nc_AAAA.csv`, `sortu.py`-ko `YEARS` (urte berria gehitu, zaharrena kendu).
- Haztapen berriak edo akordio osagarriak (BOJA) → `pdf/`, `haztapenak.py`-ko `DOCS` eta `FIX`; izen berriak `WALIAS`-en.
- `lotura.py` berriro (DUAren lotura-taula) eta `lh_adarrak.py`; zentro berriak `TOWN_RE`/`TOWN_CENTRE`-n.
