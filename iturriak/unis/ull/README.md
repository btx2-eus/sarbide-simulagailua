# Kanariak: Universidad de La Laguna (ULL)

Kanarietan bi unibertsitate publiko daude, aurre-matrikula bereiziarekin: ULL (Tenerife eta La Palma; pakete hau) eta ULPGC (Gran Canaria, Lanzarote, Fuerteventura; `../ulpgc/`).

Eskaera-muga: "podrás consignar hasta un máximo de cinco titulaciones por orden de preferencia" (ull.es → Preguntas frecuentes de preinscripción) → `max: 5`.

## Eraiki

```
python3 haztapenak.py   # → haztapenak.json (pdftoppm + swiftc; macOS)
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: "Notas de corte" (ull.es → Admisión → PAU → Notas de corte). Kupo orokorra (Batxilergoa + PAU, GELH, UNED), irailaren 30ean; PDF bat urteko eta beste bat gradu bikoitzentzat.
- `pdf/notas-corte_2024-25.pdf`, `pdf/notas-corte_2025-26.pdf` eta `pdf/notas-corte-dobles_2025-26.pdf` irudiak dira: macOS Vision OCR-arekin irakurriak eta markak irudian egiaztatuak. 2026-27koak testua dira. Balioak `sortu.py`-ko `G` taulan daude, eskuz.
- Markak (PDFetako legenda):
  - `(1)` ohiko deialdian plazak hutsik geratu ziren, eta nota ezohiko deialdikoa da → `f: "E"`. Gradu bikoitzetan `(1)` = plazak hutsik ohiko deialdia amaitutakoan → `E` ere bai.
  - `(2)` ezohiko deialdiaren ondoren ere plazak hutsik (5,000) → `f: "*"`.
- 2022 eta 2023: ULLren PDF zaharrek (Google Drive) saioa hastea eskatzen dute (2026-12-03) → urte horiek gabe.
- Plazak: ez dago gradu guztien eskaintza dokumentu bakarrean → `null`.

## Graduak

- 49 gradu + 8 gradu bikoitz = **57**. Gradu bikoitzak 2025-26an hasi ziren (Nautika + Itsas Teknologiak 2026-27an).
- Campusa: La Laguna, salbu Erizaintza Candelaria (zentro atxikia, Santa Cruz de Tenerife), Erizaintza La Palma, Turismoa Adeje eta Nautika / Itsas Teknologiak (Santa Cruz de Tenerife).

## Haztapenak

- "Ponderación de materias troncales según Grado · Curso 2025-2026 y siguientes" (Consejo de Gobierno, 2023-05-31; `pdf/ponderaciones_grados.pdf`, 46 gradu) eta "Admisión a Dobles Grados · Curso 2026-2027 y siguientes" (`pdf/ponderaciones_dobles.pdf`, 8). Bi PDFak irudiak dira.
- `haztapenak.py`-k 300 dpi-tan errendatzen ditu eta `tresnak/gridcells.swift`-ek sareta eta gelaxka bakoitzaren balioa (hutsik / 0,1 / 0,2) pixeletatik irakurtzen ditu. Emaitza irudiarekin gelaxkaz gelaxka egiaztatu da; gradu bikoitzen taulan bi gelaxka zuzendu dira eskuz (`FIX`).
- Lau atzerriko hizkuntzek (ingelesa, frantsesa, alemana, italiera) balio bera dute errenkada guztietan → `atzerri1`. ULLren oharraren arabera, fase orokorreko ikasgaiek ere haztatzen dute (gutxienez 5): gaztelania, Espainiako historia, filosofiaren historia eta atzerriko hizkuntza ere gordetzen dira.
- Erizaintzako hiru taldeek eta Turismoko biek errenkada bera dute.

## LHko lehentasuna

Ez: "Las solicitudes se ordenarán y priorizarán atendiendo a la nota de admisión correspondiente a cada cupo" (ull.es → Preinscripción) → `fpPrio: false`. Batxilergokoak eta LHkoak zerrenda bakarrean, onarpen-notaren arabera.

## Urtero berrikusi

- Urrian (irailaren 30eko notak): PDF berriak `pdf/`-n, eta `sortu.py`-n `YEARS` eta `G`-ko balioak (urte berria gehitu, zaharrena kendu). Gradu berriak → `G`.
- Haztapen-taula aldatzen bada: PDF berria `pdf/`-n; errenkadak edo zutabeak aldatzen badira, `haztapenak.py`-ko `ROWS` / `DROWS` / `COLS` eta `TABLES`-eko eskualdea. Emaitza irudiarekin egiaztatu.
