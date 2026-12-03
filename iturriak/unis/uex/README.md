# Extremadura: Extremadurako Unibertsitatea (UEx)

Unibertsitate publiko bakarra: Badajoz, Cáceres, Mérida, Plasencia eta Almendralejo (Santa Ana Unibertsitate Zentroa, atxikia).

Eskaera-muga: "Se podrán seleccionar hasta 7 titulaciones" (Normas básicas de preinscripción 2026-27, `pdf/instrucciones_preinscripcion_2026-27.pdf`) → `max: 7`.

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2023-2026)
python3 haztapenak.py   # → haztapenak.json (2026-27 eta 2027-28)
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: "Notas de corte de preinscripción - Curso AAAA-AA" (Servicio de Acceso y Gestión de Estudios de Grado), urriko behin betiko orria; **"General" zutabea** (kupo orokorra).
  - 2026/27: `pdf/notas_corte_2026-27.pdf` (2026-10-07; alumnado.unex.es/preinscripcion).
  - 2025/26: `pdf/notas_corte_2025-26.pdf` (2025-10-14), 2024/25: `pdf/notas_corte_2024-25.pdf` (2024-10-07), alumnado.unex.es.
  - 2023/24: `pdf/notas_corte_2023-24.pdf` (2023-10-02; unex.es zaharra, Wayback Machine-ren kopia).
  - 2022/23: ez dago (Wayback-en ez da aurkitu; paketeak 4 urte ditu).
- Legenda: `#` = plazak libre epe ofizialetan (5,000) → `"*"`; `9,999` = plaza guztiak ohiko deialdian bete ziren (matrikulatutako azken nota) → `c`; `[9,999]` = ohiko deialdian plazak libre, ohiz kanpokoan bete ziren → `f: "E"`, `c` = nota hori; `X` = kupo horretan plazarik ez.
- Kodeak (4 zifra) gradu-gakoa dira; aldaketak `OLDCODES`-en (ADE + Zuzenbidea 1190 → 1199, Zuzenbidea + ADE 0390 → 0392, Medikuntza 0212 → 0218, Arte Historia 0441 → 0445, Información y Documentación 1706 → 1710). Informatika eta telekomunikazioko gradu berregituratuek (1647, 1648, 1523, 1524, 1592) 2026 bakarrik dute.

## Graduak

- 2026ko orriko 80 errenkada → **80 gradu**. Izenak orri horretatik (gaztelaniaz bi hizkuntzetan); gradu bikoitzak "A + B" erara; laburtuak `DISPLAY`-n.
- Santa Ana zentro atxikiko graduek (Almendralejo) oharra dute.
- Plazak: UExk ez du gradu bakoitzeko plaza-kopururik argitaratzen preinskripzio-orrian (Gobernu Kontseiluaren akta-eranskina bakarrik) → `p: null`.

## Haztapenak

- Iturria: "Tabla de Ponderaciones de Materias de la PAU en Titulaciones de GRADO · Aplicable para la Admisión de los Cursos 2026-27 y 2027-28" (Gobernu Kontseilua 2026-05-21), `pdf/ponderaciones_2026-28.pdf`.
- `haztapenak.py`: 2. eta 3. orriak (orri etzanak, goiburu biratuak) → 68 errenkada, 915 zenbaki, denak esleituta. `pdftocairo`-rekin berridatzi ondoren irakurtzen da.
- Hizkuntzak: "L. Extr. - Inglés" → `ingelesa`, "L. Extr. - Francés" → `atzerri2` (Kantabriako paketearen irizpidea; gure interpretazioa); portugesak frantsesaren balio bera du beti.
- Ikasgai komunak ere haztatzen dira (Historia de España, Historia de la Filosofía, Lengua Castellana).
- Izen laburtuak (adib. "Doble Grado en: ITI / ADE", "Ing. en Diseño Industr. …") eskuz lotuta `WMAP`-en (2026ko kodea → taulako izena); gainerakoak izen normalizatuaren bidez.

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: "las plazas ofertadas para cada cupo se adjudicarán en función de la nota de admisión" (Normativa de Admisión a Estudios de Grado de la UEx, 2026, 6.3 art., `pdf/normativa_admision_2026.pdf`). `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-03.

## Urtero berrikusi

- Urrian, "Notas-corte-AAAA-AAAA_DEF" berria (alumnado.unex.es/preinscripcion) → `pdf/notas_corte_AAAA-AA.pdf`, `irakurri.py`-ko `FILES` (urte berria gehitu, zaharrena kendu).
- Kode berriak edo izen-aldaketak → `OLDCODES`, `WMAP`, `DISPLAY`, `CAMPUS`.
- Haztapen berriak (maiatzean, Gobernu Kontseilua) → `pdf/ponderaciones_AAAA-AA.pdf` eta `haztapenak.py`.
