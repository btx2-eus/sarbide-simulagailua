# Aragoi: Zaragozako Unibertsitatea (UZ)

Zaragoza, Huesca, Teruel eta La Almunia de Doña Godinako campusak. Aurre-matrikulan gehienez **10 ikasketa**, lehentasun-ordenan (UZ, "Instrucciones para realizar la solicitud de admisión online"). Iturri guztiak: https://academico.unizar.es/acceso-admision-grado/ (PDFak testu-geruzarekin).

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2022-2026, kupo orokorra)
python3 haztapenak.py   # → haztapenak_2627.json
python3 sortu.py        # → pack.json
```

## Ebaki-notak

- Iturria: "Notas de corte estudios de Grado" orria (`/acceso-admision-grado/corte`). Urte bakoitzeko hiru PDF: ohiko deialdia (uztaila), azken deialdi ofizialaren ondoren (iraila) eta **"Definitivas"** (urria/azaroa).
- **Erabiltzen dena: "Definitivas", kupo orokorra** (EvAU-PAU / UNED / LH), prozesuaren amaierakoa, EHUren irizpide bera:
  `grados2223.pdf`, `grados2324o.pdf`, `grados2425f.pdf`, `grados2526d.pdf`, `grado2627d.pdf`.
- Zenbaki bakoitzaren ondoan fasea: **Or** (ohiko fasea) → `c`; **Ex** (azken plaza ezohiko fasean bete zen, ohiko faseko eskatzaile guztiak sartu ondoren) → `f: "E"`, `c` = ezohikoko nota.
- **Kontuz**: plazak azken unean hustu badira, behin betiko nota asko jaitsi daiteke. Adibidea, Fisika 2026: 10,811 (Or) irailean, 5,000 (Ex) urrian (100 plaza, aurreko urteetan baino gehiago). `grados2627s.pdf` (iraila) gorde da erreferentzia gisa.
- `irakurri.py`-k `pdftotext -layout` erabiltzen du; `pdftotext -raw`-ekin egindako irakurketa independente batekin alderatuta (2026-12-02): 365 nota, desberdintasunik gabe.
- Izen-aldaketak (`sortu.py`, `OLD`): Geografía y Ordenación del Territorio → Geografía, Territorio y Medio Ambiente (2025); Información y Documentación → Gestión de Información y Contenidos Digitales (2025); Ingeniería de Tecnologías y Servicios de Telecomunicación → Ingeniería de Tecnologías de Telecomunicación (2024).
  Modalitate bakarreko gradu zaharrak (Gestión y Administración Pública Huescan, Organización Industrial La Almunian, Electrónica y Automática Teruelen) **aurrez aurreko** modalitatearekin lotzen dira; birtualak berriak dira.
- 2026an bakarrik (gradu berriak): International Business, Filología Hispánica + Estudios Clásicos, Medikuntza Teruelen, GAP birtuala, Electrónica birtuala (Teruel).

## Graduak

- 2026-27ko ebaki-notetako gradu guztiak (77), **Turismoa izan ezik** (E.U. de Turismo, zentro atxiki pribatua; Madrilen eta Katalunian bezala).
- **EUPLA** (La Almunia) zentro atxikia da, baina La Almuniako Udalak kudeatzen du eta UZren prezio ofizialak kobratzen ditu, gehi matrikula osagarri bat → sartuta, oharrarekin.
- Huesca eta Teruelgo Erizaintza Eskolak (Aragoiko Gobernuari atxikiak, prezio publikoak) → sartuta.
- Defentsako Unibertsitate Zentroa: ez dago ebaki-notetan (Defentsa Ministerioaren hautaketa) → kanpo.
- Plazak: 2026-27 bakarrik ("Acuerdo de 4 de marzo de 2026 … oferta de plazas", `plazasadmision_2627.pdf`, `sortu.py`-n `PLACES`, eskuz kopiatuta). Filología Hispánica (65), Estudios Clásicos (25) eta haien programa bateratua (5) "onartzeko zain" agertzen ziren; programa bateratuak 2026an ebaki-nota du.
- Euskarazko izenak: geureak (UZk ez du euskarazko izenik).

## Haztapenak (2026-2027 eta hurrengoak)

- "Parámetros de ponderación aplicables en los procesos de admisión a estudios oficiales de GRADO … curso 2026-2027 y siguientes" (`anexo1ponder2627.pdf`; Gobernu Kontseiluaren erabakiak: 2024-10-31, 2026-03-04 International Business, 2026-04-28 HispaClas).
- Orri bakarra, zutabeen goiburuak biratuta; `haztapenak.py`-k `pdftotext -bbox` erabiltzen du (`COLS`: x-erdiguneak goiburutik). PDFko 723 balioak erabili dira (63 errenkada). ADE eta Zuzenbidea errenkadak irudiarekin alderatuta: bat datoz.
- UZk ikasgai komunak ere haztatzen ditu (Gaztelania, Espainiako Historia, Filosofiaren Historia, atzerriko hizkuntza): fase nagusiko ikasgaiek bi aldiz balio dezakete (fase nagusian eta, ≥ 5 bada, onarpen-fasean).
- Atzerriko hizkuntza: ingelesa, frantsesa eta alemana balio berarekin gradu guztietan → `atzerri1` (scriptak egiaztatzen du).
- Euskara ez da haztatzen.

## Jakintza-adarra

Haztapen-taulako "Rama de conocimiento" zutabea: AH → 1, C → 2, CS → 3, SJ → 4, IA → 5.

## Baldintzak eta oharrak

- International Business: ingelesa B2, ziurtagiri ofizialarekin (admisioko jarraibideak eta 2026ko liburuxka).
- Ingeniería Biomédica: hizkuntza-baldintza atzerritarrentzat bakarrik (gaztelania) → ez da jarri.
- Oharrak: EUPLA (matrikula osagarria), modalitate birtualak, Medikuntza Teruelen (berria 2026-27an).
- Urtero berrikusi: ebaki-nota "Definitivas" berriak (urria-azaroa), haztapen-taula berria, plazen erabakia (martxoa) eta liburuxkako "Nuevos estudios".

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik (EHUn bai): plazak onarpen-notaren arabera esleitzen dira. Iturria: UZ, 2025-06-25eko onarpen-erabakia, 6.3 art.. RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`; simulagailuak ohar hori erakusten du LH bidean. Egiaztatua 2026-12-02.
