# Murtzia: barruti bakarra (UM + UPCT)

Murtziako Eskualdeko bi unibertsitate publikoek aurre-matrikula bateratua dute (Distrito Único Universitario de la Región de Murcia, DURM): Murtziako Unibertsitatea (UM: Murcia, Lorca, Cartagena, San Javier; ISEN zentro atxikia Cartagenan) eta Cartagenako Unibertsitate Politeknikoa (UPCT).

Eskaera-muga: "podrán incluir en la misma hasta seis titulaciones por orden de preferencia" (DURM akordioa; `pdf/acuerdo_durm.pdf`) → `max: 6`. Arauak: UM eta UPCTren jarraibide bateratuak, R-683/2026 (`pdf/um_normas_admision_R-683-2026.pdf`).

## Eraiki

```
python3 lh_adarrak.py     # → lh_adarrak.json (LHko adarrak: EHUrekiko aldeak)
python3 um_irakurri.py    # → um_ebakiak.json (UM 2022-2026)
python3 upct_irakurri.py  # → upct_ebakiak.json (UPCT 2023-2026)
python3 haztapenak.py     # → haztapenak.json (UM eta UPCT, 2027-28)
python3 sortu.py          # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- **UM**, kupo orokorra, behin betiko nota ("corresponde a la última persona matriculada una vez finalizado el proceso de admisión"):
  - 2026/27 eta 2025/26: "Notas de corte estudios de grado" PDFak (`pdf/um_notas_corte_2026-27.pdf`, `pdf/um_notas_corte_2025-26.pdf`; um.es/web/estudios/admision/notas-de-corte).
  - 2024/25, 2023/24, 2022/23: SIUren "Evolución de las notas de corte" orriak, adarka (`um_html/evo_*.html`; um.es/web/siu/servicios/evolucion-de-las-notas-de-corte). Zientzia Politikoak 2022/23 ("6435,866") hautsita dago orrian → baztertua.
  - Legenda: `(S)` bigarren epea (lehen epeko eskatzaile guztiak onartu ziren) → `f: "S"`; `(NP)` LHko aukera ez-lehentasunezkoa (lehentasun "bat"eko guztiak onartu ziren; nota = lehentasunik gabeko LHko azken onartua) → `f: "P"`; biak → `"S"`; ≤ 5 → `"*"`. SIUn `(J)` ekaina eta `(S)` iraila; `(P3)` ez da kontuan hartzen.
  - Gradu bikoitzen (DTIE) kodeak 2026an aldatu ziren (264 → 286, 263 → 280, 269 → 281, 273 → 282, 270 → 284, 274 → 283).
  - Itzulpengintza eta Interpretazioa: bi gradu (B hizkuntza: ingelesa / frantsesa), nota eta plaza bananduak.
- **UPCT**: "lista 1" bakarrik (uztaileko lehen esleipena) argitaratzen du urtero, eta orria ordezten du. 2026/27 orri bizitik (`upct_html/notas_corte_2026-12-03.html`), 2025/26 eta 2024/25-2023/24 Wayback Machine-ren kopietatik (`upct_html/wayback_*.html`). Urte guztietan lista 1 erabiltzen da koherentziagatik; graduaren oharrean esaten da azken nota baxuagoa izan ohi dela. 5 → `"*"`. PARS programak (570, 571) 2024tik.

## Graduak eta plazak

- `sortu.py`-ko `UM` (69) eta `UPCT` (23) taulak, eskuz: kodea, izena, campusa, haztapen-izena, SIUko izena, adarra(k) eta 2026/27ko plazak (R-683/2026, V. eranskina) → **91 gradu** (Itzulpengintza bitan).
- Adarrak: UMn haztapen-taularen eremutik (Arte eta Humanitateak, Gizarte eta Lege Zientziak, Osasun Zientziak, Zientziak, Ingeniaritza); gradu bikoitzetan bien batura. UPCT: ingeniaritzak eta arkitektura 5, ADE eta Turismoa 4.
- Oharrak: ISEN zentro atxikia; Estudios de Comunicación y Medios (ingeleseko B2); UPCTren lista 1.

## Haztapenak (2027-28)

- UM: "Ponderaciones PAU 2027 · admisión al curso 2027/28" web-orria (`um_html/um_ponderaciones_2027-28.html`, 8 taula); Gobernu Kontseiluaren 2026-09-25eko taula (`pdf/um_modif_ponderaciones_2027.pdf`) bera dela egiaztatu da (gradu bakoitzeko balio-kopurua).
- UPCT: "Parámetros de ponderación … curso académico 2027/2028" (Gobernu Kontseilua 2026-04-30, `pdf/upct_ponderaciones_2027-28.pdf`, 3. orria etzana; zutabeak ADEren errenkadatik). PARSek beren erreferentziako graduaren haztapenak dituzte.
- "2º Idioma" → `atzerri2`; lehen atzerriko hizkuntza ez da haztatzen.

## LHko lehentasuna

"Tendrán preferencia 'uno' quienes dispongan de título o títulos adscritos a la rama de conocimiento de los grados que deseen cursar" (R-683/2026, 5.2 a), bi unibertsitateetarako. Taula: UMren "Relaciones entre títulos de FP superior y ramas de conocimiento" (`pdf/adscripcion_familias_ramas.pdf`). EHUren taularekin eskuz erkatuta, 13 zikloren adarrak desberdinak dira (`lh_adarrak.py`, `fpR`). Salbuespena: Ganadería y Asistencia en Sanidad Animal → Veterinaria, lehentasun "bat" (`fpC`). Egiaztatua 2026-12-03.

## Urtero berrikusi

- Urrian: UMren PDF berria (`pdf/um_notas_corte_AAAA-AA.pdf`, `um_irakurri.py`-ko `PDFS`); zaharrena kendu (SIU urteak `SIU`-n). UPCTren orria gorde (`upct_html/`) eta `upct_irakurri.py`-ko `FILES`.
- Kode berriak (batez ere DTIE) → `sortu.py`-ko taulak (aurreko kodeak 8. zutabean). Plazak: R-683ren eranskin berria.
- Haztapen berriak (UM: web-orria/PDF; UPCT: tablon.upct.es) → `haztapenak.py`. LHko taula aldatzen bada → `lh_adarrak.py`.
