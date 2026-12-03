# Gaztela eta Leon: unibertsitate publikoak (aurre-matrikula bakarra)

Burgosko Unibertsitatea (UBU), Leongoa (ULE), Salamancakoa (USAL) eta Valladolidekoa (UVa). Lau unibertsitateek **aurre-matrikula bakarra** dute: eskaera bakarra, gehienez **12 titulazio** lehentasun-ordenan (UBU, "Admisión a grado"). Lau unibertsitateek bakoitzak bere ebaki-notak eta haztapen-taula argitaratzen dituzte (BOCYL); formatuak desberdinak dira.

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (kupo orokorra, prozesuaren amaierako notak)
python3 haztapenak.py   # → haztapenak_2728.json (BOCYLeko lau taulak)
python3 sortu.py        # → pack.json   (--txostena: gradu bakoitzaren loturak)
```

## Ebaki-notak (kupo orokorra, itxarote-zerrenden ondoren)

| Unib. | Urteak | Fitxategiak (`pdf/`) | Oharrak |
|---|---|---|---|
| UVa | 2024-2026 | `uva_2024_25.pdf`, `uva_2025_26.pdf` (Wayback; jatorrizko URLak 404), `uva_2026_27.pdf` | `-bbox`; "General"/"Todos" lerroa. Deskribapena: "prioritaria ordinaria" → `c`; "extraordinaria" → `f: "E"`; "no prioritaria" edo "Todos" → `f: "*"`. 2022-2023 ez daude eskuragarri. |
| USAL | 2022-2026 | `usal_2022_23_web.pdf` (**3. zerrenda**, 2022-09-05), `usal_2023_24_finales_web.pdf` (Wayback), `usal_2024_25_tras_llamamientos_web.pdf`, `usal_2025_26_eo.pdf` (2025-10-31ko ofizialaren kopia, elorienta.com; USALen webgunetik kendu dute), `usal_2026_27_tras_llamamientos_web.pdf` | `-layout`; balioaren ondoko parentesia: "prioritaria ord." → `c`; "extraord." → `E`; 5,000 edo "no prioritaria" → `*`. 2022ko oharra graduetan. |
| ULE | 2023-2026 | `ule_2023_eo.pdf` (elorienta.com kopia), `ule_2024.pdf` (Wayback), `ule_2025.pdf`, `ule_2026.pdf` | `-layout`; "General PAEU/Form.Prof." zutabea. Izartxoa balioaren aurrean → `E`; `**` graduan edo 5,000 → `*`. |
| UBU | 2022-2026 | `ubu_2026_27.pdf` ("Evolución por cursos" 2021-2026, 2026ko urria) | **Eskuz transkribatua** (`irakurri.py`, `UBU` hiztegia): taulak koloreak erabiltzen ditu. Gris = plaza-mugarik gabe → `*`; berdea = ez zen eskaini → urtea kanpo; `*` atzizkia (kupo ez-lehentasunezkoa) → `*`. Koloreak PPM errenderetik egiaztatuak, balioak `-layout` testuarekin. |

Egiaztapenak (2026-12-02): lerro-kopuruak PDFetako testuarekin bat datoz (uva 89/90/92; usal 107/109/111/110/106; ule 46/47/47/48 — 2 PCEO bikoiztuta; ubu 36-42). Lagin-balioak PDFekin alderatuak (USAL Medicina 2025 12,787; UVa Medicina 2024 12,888; ULE Veterinaria 2024 11,63…).

## Graduak

- 2026ko zerrenda guztiak: **288 gradu** (USAL 106, UVa 92, ULE 48, UBU 42). Aurreko urteak izenaren token-multzoarekin lotzen dira campus berean (`tokens()`, `ABBR`, `STOP`, `PREV_ALIAS`).
- 2026 bakarrik (gradu berriak): Medicina UBU eta ULE, Veterinaria USAL, Biotecnología UVa (Palencia), Farmacia UVa. USALen Traducción e Interpretación 2025 arte hizkuntzaka banatuta zegoen → historiarik gabe.
- Campusak: UVa (Palencia, Segovia, Soria, Valladolid) PDFko campus-lerrotik; USAL eta ULE parentesitik (Ávila, Zamora, Béjar, Ponferrada) edo `CAMPUS_FIX`; UBU beti Burgos.
- Gakoak: aplikazioko id-a `cyl_<gakoa>` da, beraz gakoak bakarrak dira paketean. Gradu bera campus batean baino gehiagotan badago, azkenak gakoa gordetzen du eta besteei campusa eransten zaie (`usal_enfermeria_avila`, `uva_derecho_segovia`…). 2026-12-03 arte 29 gradu ezin ziren hautatu (id bikoiztua); `tresnak/check_pack.py`-k orain gako bikoiztuak baztertzen ditu.
- Plazak 2026: UVa `uva_plazas_2026.pdf`-tik (`uva_places()`); besteak ebaki-noten PDFetatik.
- Ciencias Gastronómicas: gradu bateratua (UBU, ULE, UVa) → oharra.
- Zentro atxikiak, oharrarekin: ULE Trabajo Social (Escuela Universitaria de Trabajo Social) eta USAL Piloto de Aviación Comercial (Adventia). Ávila eta Zamorako erizaintza-eskolak (Diputazioak) ez dute oharrik.

## Haztapenak (2027-28 eta 2028-29 ikasturteak)

- BOCYL: UVa `uva_pond_2728.pdf` (2026-09-04), USAL `usal_pond_2728.pdf` (2026-10-07), ULE `ule_pond_2728.pdf`, UBU `ubu_pond_2728.pdf` (2026-06-24).
- Lau taulek 33 zutabe dituzte, goiburu biratuekin; `haztapenak.py`-k orri bakoitzeko goiburutik hartzen ditu (`RULES` → `SUBJ` id-ak). Ingelesa → `atzerri1` (alemana eta frantsesa berdinak direla egiaztatzen du); italiera eta portugesa kanpo.
- Emaitza: uva 92, usal 95, ule 41, ubu 36 errenkada → 55 errenkada bakar (R1…). Irudiarekin alderatuta (UBU Ciencias Gastronómicas, CyTA, Matemática Aplicada, Ciencia Política; UVa Biotecnología…): bat datoz.
- Lotura: izenaren tokenak campus berean; salbuespenak `W_ALIAS` eta `NAME_FIX`.
- **ULEren PCEOak** (6): ez dute errenkada propiorik → bi graduen haztapen altuena ikasgai bakoitzeko (**estimazioa**, graduaren oharrean).

## Baldintzak

- USAL, "Requisitos idiomáticos matrícula 2026/27" (`pdf/usal_req_idioma_2627.pdf`): ingelesa B2 Estudios Globales/Global Studies (edo batxilergoa ingelesez), B1 Antropología eta Estudios Ingleses, A2 Estudios de Asia Oriental. Gaztelania-baldintzak (B1/B2/C1) Batxilergoa gaztelaniaz egin ez dutenentzat bakarrik → ez dira jarri. `REQ` (`sortu.py`).
- UVa, ULE eta UBU: ez dugu onarpen-baldintzarik aurkitu (UVaren ADE elebiduna onarpenaren ondoren aukeratzen da).

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: 1. lehentasun-taldean PAU eta goi-mailako zikloak batera doaz, lehenik ohiko deialdikoak eta gero notaren arabera (UVa, "Criterios de adjudicación de plazas. Estudios de grado", `pdf/uva_criterios_adj.pdf`). RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-02.

## Urtero berrikusi

- Ebaki-notak (urria-azaroa, itxarote-zerrenden ondorengoak): UVa (`notas_de_corte-YYYY_YYYY-Valladolid.pdf`), USAL ("tras llamamientos"), ULE (`notas_de_corte_YYYY.pdf`), UBU (bilakaera-taula; **eskuz** gehitu zutabe berria `UBU` hiztegian, koloreak egiaztatuz).
- Haztapen-taula berriak (BOCYL, 2029-30etik aurrera), UVaren plazen PDFa, USALen hizkuntza-baldintzak, gehienezko titulazioak (12).
