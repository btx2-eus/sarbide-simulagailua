# Katalunia: unibertsitate publikoak (aurre-matrikula bakarra)

UB, UAB, UPC, UPF, UdL, UdG eta URV (eta haien arteko gradu unibertsitate-artekoak). Katalunian eskaera bakarra egiten da zazpi unibertsitateentzat (gehienez **8 lehentasun**), beraz pakete bakarra da (`code: cat`), eta unibertsitatea gradu bakoitzaren campusean agertzen da ("UAB · Cerdanyola del Vallès").

Iturri guztiak: Generalitateko Canal Universitats, https://universitats.gencat.cat/ca/preinscripcions/ (PDFak testu-geruzarekin). Curl-ekin deskargatzeko nabigatzaile-`User-Agent` bat behar da (bestela 403).

## Eraiki

```
python3 irakurri.py     # → plazak_2026.json, ebakiak_2021_2025.json, ebakiak_2026.json, plazak_2025.json
python3 haztapenak.py   # → haztapenak_2027.json
python3 sortu.py        # → pack.json + lotura.json (2026ko kodea → 2021-2025eko kodea)
```

`irakurri.py`-k `pdftotext -bbox` erabiltzen du: 5 digituko kodeak markatzen du errenkada, eta izenaren lerro zatituak y hurbilenaren kodeari esleitzen zaizkio (taularen goiburuaren azpitik bakarrik). Bi izen gaizki zatituta → `NAME_FIX` (31111, 31086).

## Graduak

- "Centres d'estudis i places 2026, convocatòria juny" (`Preins-2026-Juny_v4.pdf`): **"U. Pública"** motako zentroak bakarrik (414 gradu).
- Kanpo: zentro atxikiak ("U. Pública CA": Tecnocampus, EUNCET, CETT, ESIC, Gimbernat…, matrikula pribatua) eta UVic-UCC (unibertsitate pribatua), Madrilen bezala; EBtik kanpoko ikasleentzako eskaintza (oharra 24) eta Investigació Privada (titulu propioa, ez ofiziala).
- Izenak katalanez (izen ofizialak) bi hizkuntzetan.
- Plazak: 2026 (eskaintzaren PDFa) eta 2025 (`quadre_comparatiu_nota_tall_juny_2025.pdf`); aurrekoak `null`.

## Ebaki-notak

- PAU/CFGS bidea, **ekaineko deialdia, prozesuaren amaierakoa** ("nota de tall al final del procés", azken esleipenaren ondoren), EHUren irizpide bera.
  - 2022–2025: `Notes-de-tall-via-PAU-CFGS_2021_2025.pdf` ("inici" / "final" zutabeak → final). 2021 ez da erabiltzen (azken 5 urteak).
  - 2026: `Notes-tall-7a-assignacio_juny_2026.pdf` (7. eta azken esleipena, 2026-10-14).
- **Kontuz**: Katalunian 1. esleipeneko nota (uztaila) askotan altuagoa da, eta azken esleipenetan nota asko jaitsi daiteke (adib. UAB ADE/Dret 2022: 10,603 hasieran, 5,824 amaieran). Generalitatearen datu irekiak (`usyn-hngc`) eta prentsako zerrendak 1. esleipenekoak dira, ez erabili alderatzeko.
- 5,000 = eskatzaile guztiak sartu ziren (`c: 5.0`).
- Urte zaharrak kodearen bidez lotzen dira; kodea aldatu bada (adib. UdG ADE/Dret 81053 → 81090), izenaren osagaiak (ordena axola gabe) + herria + unibertsitatea. 13 gradu berriak dira (2026 bakarrik).
- Egiaztatua 2026-12-02: 2026ko 414 notak eta 2021-2025eko 368 errenkada osoak `pdftotext -layout`-ekin alderatuta, desberdintasunik gabe.

## Haztapenak (2027)

- "Ponderació de matèries de modalitat de 2n de batxillerat per a l'admissió a estudis de grau. 2027" (`Ponderacions-2027_v2.pdf`, Comissió d'Accés i Afers Estudiantils, 2025-05-13). Matrizea: kodea × 27 ikasgai; zutabeak orri guztietan leku berean (`COLS`).
- Modalitateko ikasgaiak bakarrik: Katalunian ez dira haztatzen ez atzerriko hizkuntzak, ez Historia, ez Filosofia.
- **Literatura Castellana** eta **Literatura Catalana**: Kataluniako modalitateko ikasgaiak, Euskadin ez daude → ez dira gordetzen.
- Gradu bikoitzak bi ordenatan agertzen dira; desberdinak badira, koefiziente altuena (61080: Moviments culturals i artístics).
- Ponderacions 2028 ere badago orrian (hurrengo urterako).

## Jakintza-adarra

Generalitatearen agiriek ez dute adarra ematen. `sortu.py`-ko `RAMA_RULES`: izenaren osagai bakoitzetik, RUCTeko ohiko sailkapenaren arabera (Ingeniaritza/Arkitektura, Osasuna, Zientziak, Arteak eta Humanitateak; gainerakoak Gizarte eta Lege Zientziak). Mugakoak (JFKZ → 4, Psikologia → 3, Geografia → 4…) Madrilgo paketearen irizpidearekin. LHko lehentasunerako bakarrik erabiltzen da; ez da ofiziala.

## Baldintzak eta oharrak

- Hezkuntzako graduak (oharra 19): **gaitasun pertsonaleko proba (PAP)**.
- Oharrak: otsailean hasten dena (06), birtuala (14), Lleida/Igualada (11), PARS gradua + masterra (28), UPFko Grau Obert (07).
- Urtero berrikusi eskaintzaren PDFko oharrak (B2 ingelesa, 26, gaur zentro atxikietan bakarrik).

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik (EHUn bai): plazak onarpen-notaren arabera esleitzen dira. Iturria: Generalitatearen ohiko galderak: "per un ordre de nota rigorós". RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`; simulagailuak ohar hori erakusten du LH bidean. Egiaztatua 2026-12-02.
