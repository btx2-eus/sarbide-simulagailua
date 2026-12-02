# UPNA (Nafarroako Unibertsitate Publikoa)

`pack.json` sortzeko: `python3 iturriak/unis/upna/sortu.py` (proiektuaren erroan), gero `python3 tresnak/build_data.py && python3 tresnak/build_html.py`.
Datuak `sortu.py`-n daude (taula bat, gradu bakoitzeko lerro bat), iturriak karpeta honetan.

## Ebaki-notak (kupo orokorra)

- 2022-23 … 2025-26: UPNAren urteko laburpena, "Notas de corte UPNA curso …" (`NotasCorte_YYYY_ZZ.pdf`), "Cupo general" zutabea, eskuz transkribatua.
- 2026-27: oraindik ez dago laburpenik (2026-12-01) → 10. zerrenda, azkena (2026-10-07, `NotasCorte_2026_27_lista10_7oct.pdf`). Laburpena argitaratzen denean, ordeztu.
- `*` = ezohiko deialdiko nota (UPNAren oharra: "Nota de corte de la convocatoria extraordinaria") → `f: "E"` (ohikoan plazak bete gabe, 5 nahikoa). "Sin lista de espera" duten notak argitaratutako balioarekin gorde dira.
- Programa internazionalek (ADE, ADE+Zuzenbidea, ADE+Ekonomia, Haur/Lehen Hezkuntza, Industria Teknologiak) zerrenda propioa dute → gradu bereizi gisa.
- Kontrastea: 2022-2026ko 49 zerrenda guztiak (`pdftotext`) parseatu eta alderatu dira: 202 gelaxketatik 194 bat datoz urteko azken zerrendarekin. Beste 8etan laburpenak nota baxuagoa dakar (adib. 2022 Medikuntza 12,977 vs 13,107; 2023 Fisio+JFKZ 10,943 vs 11,857): laburpenaren balioa (ofiziala) gorde da.

## Plazak

`PlazasGrado_2026_2027_cas.pdf` (Consejo de Gobiernoaren akordioa, II. eranskina), 2026-27 bakarrik. Programa internazionalen plazak graduaren plazen barruan daude → gradu arruntari kendu zaizkio (adib. ADE 195 = 170 + 25).

## Haztapenak

`Anexoponderacion_2027_2028_cas.pdf` (2027-28tik aurrera; gaur egungo BTX2koentzat). `pdftotext -bbox` bidez irakurri (`haztapenak_2027_2028_raw.json`) eta orri bakoitza irudiarekin egiaztatu (gorria = 0,2, beltza = 0,1). Gradu bikoitzek zutabe propioa dute (errenkada bakarra). ADE+Zuzenbidea eta Datuen Zientzia+ADE bi orritan agertzen dira; balioak berdinak dira (scriptak egiaztatzen du).
UPNAk ikasgai komunak ere haztatzen ditu (gaztelania, euskara, historia/filosofia, atzerriko hizkuntza) gradu batzuetan; "Lengua Extranjera II" → `atzerri1`.
Ikasgai berriak `SUBJ`-en: `marrazketa_teknikoa_ap` (Dibujo Técnico Aplicado a las Artes Plásticas y al Diseño II) eta `korua` (Coro y Técnica Vocal II).

## Besteak

- Campusa: Tutera = Fisioterapia, Diseinu Mekanikoaren Ingeniaritza (plazen PDFa); Fisioterapia + JFKZ gradu bikoitza: lehen ikasturteak Tuteran (UPNAren Tuterako campusaren orria). Gainerakoak Iruñean.
- Jakintza-adarra: BOEko ikasketa-planak (Datuen Zientzia = Zientziak; Elikagaien Prozesu… = Ingeniaritza; JFKZ = Osasun Zientziak).
- Aurre-matrikula: gehienez 6 gradu, lehentasun-ordenan (https://www.unavarra.es/sites/estudios/acceso-y-admision/admision-en-estudios-de-grado/haz-tu-preinscripcion.html).
- Euskarazko izenak: UPNAren zerrenda elebidunetatik ("Ingeniaritza Mekanikoa" zuzenduta; gradu bikoitzak "eta"-rekin eta "(gradu bikoitza)").

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik (EHUn bai): plazak onarpen-notaren arabera esleitzen dira. Iturria: UPNA: sarbide-bideen orria eta Foru Agindua 114/2024 (ez dago lehentasun-klausularik). RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`; simulagailuak ohar hori erakusten du LH bidean. Egiaztatua 2026-12-02.
