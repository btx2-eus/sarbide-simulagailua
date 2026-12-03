# Kanariak: Universidad de Las Palmas de Gran Canaria (ULPGC)

Kanarietan bi unibertsitate publiko daude, aurre-matrikula bereiziarekin: ULL (`../ull/`) eta ULPGC (Gran Canaria, Lanzarote, Fuerteventura eta online; pakete hau).

Eskaera-muga: "Se pueden incluir hasta 6 titulaciones oficiales de grado, ordenadas según el orden de preferencia" (ikasleentzako sarbide-gida 2026-27) eta "podrá incluir hasta SEIS titulaciones oficiales de Grado" (aurre-matrikula eta matrikularako jarraibidea 2025-26) → `max: 6`.

## Eraiki

```
python3 sortu.py   # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

www.ulpgc.es-k 403 itzultzen dio `curl`-i: PDFak nabigatzailean irakurri dira, haien testu-geruzatik, `tresnak/pdf_testua.js`-ekin (ulpgc.es-ko orri batean, kontsolan: `await ulpgcLines(url)`). Balioak `sortu.py`-ko `G` eta `W` tauletan daude. Egiaztatua 2026-12-03.

## Ebaki-notak

- Iturria: "Notas de corte y plazas en estudios de grado" (www.ulpgc.es/acceso/ofertplazas): urte bakoitzeko "Notas de corte definitivas" PDFa (2022-23tik 2026-27ra). "General" zutabea = kupo orokorreko azken onartuaren onarpen-nota (Batxilergoa + PAU eta GELH, zerrenda bakarrean), epe goiztiar edo arruntean aurre-matrikulatu eta ohiko deialdian baldintzak betetzen zituztenen artean, prozedura osoaren amaieran.
- `5` → `f: "*"`: eskatzaile horiek guztiak sartu ziren. PDFan marroiz daudenetan, haien ondoren itxaron-zerrenda geratu zen (eskaintzara egokitutakoak, ezohiko deialdikoak, epez kanpokoak); hemen ez du aldaketarik ekartzen.
- 2025-26ko balioak ULPGCren sarbide-gidarekin (`GuiaEstudiantesAcceso20267_1.pdf`, 12. or.) egiaztatu dira. Kodeak (4000…, 4800…) urte guztietan berdinak dira; izen-aldaketak: Lengua Española y Literaturas Hispánicas → Filología Hispánica, Geografía y Ordenación del Territorio → Geografía, Ciencias Territoriales y Medio Ambiente (2026), Telekomunikazioa 4037 → 4102 (2025).
- 2022ko Seguridad y Control de Riesgos-ek ez du balio orokorrik → urte hori gabe. Desagertutako graduak (Turismo online 2022, I.T. Telecomunicación + ADE gradu bikoitza 2022) ez dira sartu.
- Plazak: "Límites de admisión para el curso académico 2026/2027" → 2026; aurreko urteak `null`.

## Graduak

- 46 gradu + 6 gradu bikoitz = **52**. Campusa: Gran Canaria, salbu Erizaintza Lanzarote eta Fuerteventura, Turismoa Lanzarote (Tahiche, zentro atxikia) eta online graduak (Lehen Hezkuntza, Lan Harremanak, Gizarte Langintza, Segurtasuna eta Arriskuen Kontrola, Psikologia; azken hau 2026-27an hasia).
- Baldintza (`req`): Jarduera Fisikoaren eta Kirolaren Zientziak → sarbide-proba espezifikoa (Kanariako bi unibertsitateen ebazpen bateratua, 2025-03-21).

## Haztapenak

- "Materias ponderables por grados universitarios (PAU 2027)" (`ponderaciones_2027_tabla_unica.pdf`, admisioa 2027-28; www.ulpgc.es/gestion-academica/materiasdeponderacion): zutabeak graduak (46), errenkadak ikasgaiak (32). `W` taulan karaktere-kate bat gradu bakoitzeko (`.` / `1` = 0,1 / `2` = 0,2), `SUBJ` ordenan.
- Lau atzerriko hizkuntzek (ingelesa, frantsesa, alemana, italiera) balio bera dute → `atzerri1`. Gaztelania eta Espainiako historia ere haztatzen dituzte zenbait graduk.
- Gradu bikoitzak: "se aplicarán las ponderaciones más favorables de cualquiera de los dos grados" → bi gradu-errenkadak `w`-n; simulagailuak onena hartzen du.

## LHko lehentasuna

Ez: "Primero: Cupo General. Se adjudicarán plazas al alumnado que haya superado … la prueba de acceso … así como el alumnado que haya superado el Ciclo Formativo de Grado Superior" (aurre-matrikula eta matrikularako jarraibidea 2025-26, laugarren atala) → `fpPrio: false`. Batxilergokoak eta LHkoak zerrenda bakarrean, onarpen-notaren arabera.

## Urtero berrikusi

- Urrian-abenduan: "Notas de corte definitivas" berria → `G`-ko zerrendetan urte berria (eta `YEARS`), zaharrena kendu. Graduen kodeak PDFan daude.
- Plazak: "Límites de admisión" berria → `G`-ko 4. zutabea.
- Haztapenak: urriko taula berria (PAU AAAA) → `W` (`pdf_testua.js`-ekin irakurri; goiburuak biratuta daude).
