# Kantabria: Kantabriako Unibertsitatea (UC)

Unibertsitate publiko bakarra (Santander eta Torrelavega). Aurre-matrikula: eskaera bakarra, graduak lehentasun-ordenan (Normativa de Grado, I. titulua, 3.1). UCk ez du gehienezko gradu-kopururik argitaratzen → `max: 30` (tresnaren goiko muga).

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2022-2026, web/ orrietatik)
python3 haztapenak.py   # → haztapenak_2627.json
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: "Admisión" orriko "Notas de Corte Curso AAAA/AA" taula (https://web.unican.es/admision/procedimiento-de-ingreso-en-estudios-de-grado/admision), **kupo orokorra**, zutabeak ekaina / uztaila / iraila. Prozesuaren amaierako notak dira (azken onartua deialdi bakoitzean).
- Orri bakoitza `web/`-n: 2022/23 (Wayback 2022-12-06), 2023/24 (2023-12-08), 2024/25 (2025-03-20), 2025/26 (2025-12-16), 2026/27 (zuzenean, 2026-12-02). Egiaztapena: 2025/26ko taula = estatistiketako PDFa (`pdf/notas_corte_2025-26_estadisticas.pdf`, adib. Medicina 12,727).
- Bandera (`irakurri.py`): ekaineko nota > 5 eta geroko deialdirik ez → `c`; uztailean edo irailean > 5 → ekainekoak guztiak sartu ziren eta plazak hurrengo deialdian bete ziren → `f: "E"`, `c` = azken deialdikoa; bestela (5,000) → `f: "*"`.
- Izenen akatsak zuzenduta (`TYPO`: "Ingerniería", "Inernacionales"). Ingeniería Marítima (2022-2023) → Ingeniería Marítima y Arquitectura Naval (2024tik): historia lotuta, oharrarekin.

## Graduak

- 2026/27ko taula: 40 lerro → **36 gradu**. Kanpo: UCk "Centro Privado Adscrito" deitzen dituenak (Fisioterapia, Logopedia, Estudios Hispánicos, Gestión Hotelera y Turística).
- Ibilbide elebidunak (Ingeniería Civil, Economía): gradu bereizi gisa (beren ebaki-nota; plazak oinarrizko graduaren barruan), oinarrizko graduaren haztapenekin. Baldintza: **ingelesa B2** (Caminos eskolaren "Folleto IBI" eta Ekonomia fakultatearen "Folleto IB Economía", `pdf/`).
- Gradu berriak 2026/27an: Inteligencia de Negocio y Analítica de Datos, Gestión de Proyectos Internacionales de Ingeniería Civil eta Ingeniería Civil + GPIIC gradu bikoitza.
- Campusa: Torrelavega Recursos Mineros eta Recursos Energéticos (Minen eta Energiaren Eskola Politeknikoa); beste guztiak Santander.
- Plazak: 2026/27ko taulatik.

## Haztapenak ("Estudios de Grado y Ponderaciones 2026-27", 2026/27tik aurrera)

- `pdf/pond_2026-27.pdf` (2026-03-02). Ez da laukitxo-sarea: gradu bakoitzak bi buletzerrenda ditu (0,2 / 0,1). `haztapenak.py`-k graduen arteko mugak taulako marra horizontaletatik hartzen ditu (orria 72 dpi-tan errendatuta, PGM, Python hutsez) eta zutabeak buleten x-etik (orri bakoitzean).
- 39 errenkada, 428 balio. Irudiarekin alderatuta (ADE + Economía, Historia, Derecho): bat datoz.
- **Hizkuntzak**: UCk hizkuntza bakoitza bereiz haztatzen du, eta ingelesa ez dator beti alemana/frantsesarekin bat (Historia, Geografía: alemana eta frantsesa 0,2, ingelesa ezer ez; ADE, Economía: alemana/frantsesa 0,1, ingelesa ezer ez; gradu bikoitzak eta Ingeniería Civil: ingelesa bai). Euskal ikasleentzat: Inglés → `ingelesa` (fase komuneko ingelesa), Alemán = Francés → `atzerri2` (bigarren atzerriko hizkuntza onarpen-fasean). Interpretazio hori gurea da.
- Ikasgai komunak ere haztatzen dira (Historia de España, Historia de la Filosofía, Lengua Castellana).
- Gradu bikoitzek errenkada propioa dute taulan. Terapia Ocupacional taulan dago baina oraindik ez da eskaintzan.

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: plazak deialdiaren arabera (ohikoa, ezohikoa, gehigarria) eta gero onarpen-notaren arabera esleitzen dira (UC, Normativa de Grado, I. titulua, 2.4 "Criterios de adjudicación de plazas", `pdf/normativa_grado_t01.pdf`, 2026-06-24). RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-02.

## Urtero berrikusi

Admisión orriko "Notas de Corte Curso" taula berria (gorde orria `web/admision_AAAA-MM-DD.html` gisa eta gehitu `PAGES`-en), "Estudios de Grado y Ponderaciones" berria, plaza-mugak, ibilbide elebidunen baldintzak, zentro atxikien zerrenda eta gradu berriak (`NEW`, `WNAME`).
