# Asturias: Oviedoko Unibertsitatea (Uniovi)

Unibertsitate publiko bakarra (campusak: Oviedo, Gijón, Mieres). Aurre-matrikula: eskaera bakarra, **gehienez 6 gradu** lehentasun-ordenan ("un máximo de 6 estudios por orden de preferencia", Procedimiento 2026-27, BOPA 2026-06-15, `pdf/procedimiento_2026-27.pdf`; berdin `pdf/instrucciones_preinscripcion_2026-27.pdf`) → `max: 6`.

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2023-2026, "Notas de corte" orrietatik)
python3 haztapenak.py   # → haztapenak.json
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: urteroko "Díptico Oferta Académica Estudios de Grado · Notas de Corte" (2 orri, bi zutabe), **kupo orokorra**, prozesuaren amaierakoak (7. adjudikazioa, iraila). Zutabeak: Junio (Ordinaria) eta Julio (Extraord.).
  - 2026/27: Uniovi webgunea (EBAU orria → "Grados ofertados / Notas de corte 2026/2027"), `pdf/notas_2026-27.pdf`.
  - 2025/26, 2024/25, 2023/24: Wayback Machine-ren kopiak (`.../Díptico+Oferta+Académica+Estudios+de+Grado-Notas+de+Corte_AAAA-AAAA.pdf`). 2023/24ak bi bertsio zituen (diseinua soilik aldatzen da, balioak berdinak); geroagokoa gorde da.
  - 2022/23ko orririk ez da aurkitu → 4 urte.
- `irakurri.py`: `pdftotext -bbox`; errenkada bakoitzaren aingura = prezioaren zenbakia (771,12…). PDFetan testu bertikal ezkutu bat dago Julio zutabearen ondoan (zifra solteak, beste altuera batekoak): altueragatik eta lerrokatzeagatik baztertzen da. Adar-etiketa bertikalak (Ciencias de la Salud…) izenen hasieratik ezkerrera geratzen dira.
- Bandera (UCren arau bera): ekainekoa > 5 → `c`; ekainekoa 5 eta uztailekoa > 5 → `f: "E"`, `c` = uztailekoa; bestela `"*"`.
- Egiaztapena irudiarekin (2025/26 eta 2026/27ko orriak): Matemáticas 8,536 (2025), Mat.+Física A 5/5 (2025), Inf. TI + Datos 8,154 (2026)… bat datoz.

## Graduak

- 2026/27ko orria: 70 errenkada → **65 gradu**. Kanpo: (1) "Centro adscrito privado" (Padre Ossó: Magisteritza Haur/Lehen, Gizarte Hezkuntza, Terapia Okupazionala; 2026an JFJZ (CAFD) bigarren zentro bat). (2) = zentro publiko atxikia (Gijóngo Erizaintza Fakultatea): barne, oharrarekin.
- 2023an "(5) Prevista su implantación para el curso 2024/2025" (CAFD, Kriminologia): 2024tik aurrera bakarrik; Kriminologia + Zuzenbidea ere ez dago 2023ko orrian.
- (3)/(4) ikurrak = ibilbide elebidunak (ingelesa) graduaren barruan: oharra ("Tiene itinerario bilingüe"), ez gradu bereizia.
- Izenak gaztelaniaz bi hizkuntzetan; gradu bikoitzak "A + B" erara (`DISPLAY`). 2026ko orrian "Doble Grado en Grado en …" akatsa zuzendua.
- Plazak: 2026/27ko eskaintza, "Nuevo Ingreso" zutabea (`pdf/plazas_2026-27.pdf`, Gobernu Kontseilua 2026-03-02 eta 04-06), eskuz kopiatuak `sortu.py`-ko `PLACES`-en. PCEOen plazak oinarrizko graduen barruan daude.

## Haztapenak

- Iturria: "Parámetros de ponderación de materias para la admisión a enseñanzas oficiales de grado de la Universidad de Oviedo · PAU" (Díptico Ponderaciones PAU, DL AS 2720-2024), `pdf/ponderaciones_pau.pdf`. Gobernu Kontseiluaren erabakiak 2023-06-26, 2023-12-01 eta 2024-07-26; 2026ko EBAU orriko "PONDERACIONES.pdf" taula beraren irudi eskaneatua da (alderatuta). 2027-28rako aldaketarik ez da argitaratu (egiaztatua 2026-12-02).
- `haztapenak.py`: 2. orria, 38 zutabe goiburu biratuekin; zutabeen x-a goiburuko lerro bertikaletatik, balioak (`0,1`/`0,2`) zutabe eta errenkada hurbilenari. 67 errenkada, 624 zenbaki (denak esleituta). Irudiarekin alderatuta (Medicina, Historia, Derecho, Ingeniería Civil): bat datoz.
- Ikasgai komunak ere haztatzen dira (Historia de España, Historia de la Filosofía, Lengua Castellana).
- **Hizkuntzak**: Uniovik 1. eta 2. atzerriko hizkuntza bereizten ditu, eta hizkuntza bakoitza bere aldetik (adib. Economía: ingelesa bakarrik; Magisteritza: ingelesa eta frantsesa, alemana ez; Turismo: ingelesa 0,2, frantsesa/alemana 0,1). Gure interpretazioa:
  - 1. hizkuntza: hirurak berdinak → `atzerri1`; bestela ingelesa → `ingelesa` eta frantsesa/alemanaren txikiena → `atzerri1` (aplikazioak handiena hartzen du, beraz ingelesa duenak ingelesarena).
  - 2. hizkuntza → `atzerri2` = frantsesa eta alemanaren txikiena (Euskadin 2. hizkuntza ia beti frantsesa edo alemana).
  - Hizkuntzak bat ez datozen graduetan oharra benetako balioekin.
  - 2. hizkuntza: `atzerri2`-ren balioa ez duten hizkuntzak → `atzerri2~<hizkuntza>` (ingelesa, frantsesa, alemana, italiera, portugesa; gelaxka hutsa = 0). Ikasleak onarpen-fasean hizkuntza aukeratzen du (`sortu.py`-ko `l2w`).
- Taulan ez dagoen gradu bikoitz berria (Pedagogía + Educación Social, 2026): bi graduen haztapenen maximoa, oharrarekin (`COMBO`).

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: Reglamento de admisión (Acuerdo 2017-05-12, BOPA 2017-05-29) 21. art.: LH tituludunak (12. art.) lehen taldean daude EBAU/PAUkoekin, eta onarpen-notaren arabera ordenatzen dira; 2026-27ko prozedurak araudi hori aplikatzen du. `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-02.

## Urtero berrikusi

- Urriko "Notas de corte AAAA/AAAA" orri berria (EBAU orrian edo preinscripción orrian) → `pdf/notas_AAAA-AA.pdf`, `irakurri.py`-ko `FILES` (urte berria gehitu, zaharrena kendu).
- Eskaintza berria (plazak) → `PLACES`.
- Haztapen-taula berria (Gobernu Kontseiluaren erabakia) → `pdf/ponderaciones_pau.pdf` eta `haztapenak.py`.
- Gradu berriak / izen-aldaketak → `WNAME`, `DISPLAY`, `COMBO`.
