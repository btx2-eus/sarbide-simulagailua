# Errioxako Unibertsitatea (UR)

`pack.json` sortzeko (proiektuaren erroan):

```
python3 iturriak/unis/ur/haztapenak.py iturriak/unis/ur/Parametros_ponderacion_2026_27.pdf > iturriak/unis/ur/haztapenak_2026_27.json
python3 iturriak/unis/ur/sortu.py
python3 tresnak/build_data.py && python3 tresnak/build_html.py
```

## Ebaki-notak (kupo orokorra)

- Iturria: "Notas de corte cupo general YYYY-YYYY" (UR, Oficina de Estudiantes, "Cálculo de la nota de admisión…" orria; PDFak SharePointen).
  2026-27: orri horretako esteka (2026-11-24ko bertsioa). 2025-26 eta 2024-25: orri beraren Wayback Machineko kopietako estekak (2025-12 eta 2024-11).
- PDFak hiru zutabe ditu: ekaineko deialdia (hasierako nota) | ekaineko deialdia, zerrenden azken jaitsieraren ondoren | uztaileko deialdia.
  **Erabiltzen dena: ekainekoa, azken jaitsieraren ondoren** (azken onartuaren nota, EHUren eta UPNAren datuen parekoa).
  - Zenbakia → `c`.
  - `SNC` (sin nota de corte) ekainean eta uztailean nota → `f: "E"`, `c` = uztaileko nota (ohikoan denak onartuak; ezohikoan lehia).
  - `SNC` bietan (edo uztailean `*` = plaza hutsik ez) → `f: "*"` (5 nahikoa).
- 2022-23 eta 2023-24: ez dugu aurkitu azken jaitsieraren ondoko notarik. Transparentzia-atariko "02.03 Notas de Corte. Evolución por curso" xlsx-ak (`NotasCorte_evolucion_2026_27.xlsx`) hasierako notak bakarrik ditu (jaitsieren aurrekoak, altuagoak) → ez dira sartu, urteak nahasi ez daitezen. Gorde dira erreferentzia gisa.
- Gradu berriak 2026-27an: Medikuntza (30 plaza) eta Hizkuntzaren Teknologia (25).
- Erizaintza eta Medikuntza ez dira ezohiko onarpen-aldian eskaintzen (2026) → graduaren oharra.

## Plazak

`Plazas_evolucion_2026_27.xlsx` (transparentzia-ataria, "02.01 Oferta de plazas. Evolución por curso"): eskaintza osoa, kupo guztiak. 2024-2026 berdinak (Erizaintza 120).

## Haztapenak

`Parametros_ponderacion_2026_27.pdf`, "De aplicación a partir del curso 2026-2027" (Comisión Académica, 2025-10-31). 2026-12-02an ez dago taula berririk 2027-28rako → hau da indarrean dagoena. `haztapenak.py`-k `pdftotext -bbox` erabiltzen du: orri bakoitzean taula bat, zutabeen x-zentroak "Educación Infantil" errenkadatik (zutabe guztiak beteta).
- URk ikasgai komunak ere haztatzen ditu (gaztelania, historia, filosofia, atzerriko hizkuntza).
- Atzerriko hizkuntza: ingelesa, frantsesa eta alemana balio berarekin gradu guztietan → `atzerri1` (scriptak egiaztatzen du).
- `layout`-testuarekin errenkadaz errenkada alderatuta (ADE, Zuzenbidea, Ingeles Ikasketak, Turismoa, Matematika): bat datoz.

## Besteak

- Aurre-matrikula: gehienez 7 gradu, lehentasun-ordenan (UR, "Normativa por la que se regulan los procedimientos de admisión a estudios oficiales de Grado").
- Campusa: Logroño (gradu guztiak).
- Jakintza-adarra: graduaren orria ("Rama de conocimiento").
- Baldintzak: Hizkuntzaren Teknologia, ingelesa B2 (graduaren orria, "Requisito de idioma"). Beste gradu-orriek ez dute baldintzarik.
- Gradu bikoitza Ingeniaritza Agrikola + Enologia (PCEO, 50 plaza) webgunean agertzen da, baina ez 2026-27ko ebaki-notetan ez plazen taulan → ez da sartu. Ebaki-nota duenean, gehitu.
- Euskarazko izenak: geureak (URk ez du euskarazko izenik).

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik (EHUn bai): plazak onarpen-notaren arabera esleitzen dira. Iturria: UR onarpen- eta matrikula-araudia, 6.3 art.. RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`; simulagailuak ohar hori erakusten du LH bidean. Egiaztatua 2026-12-02.
