# Valentziako Erkidegoa: unibertsitate publikoak (aurre-matrikula bakarra)

Alacanteko Unibertsitatea (UA), Jaume I (UJI), Miguel Hernández (UMH), València Politeknikoa (UPV) eta València (UV). Generalitat Valentzianak (GVA) aurre-matrikula bakarra kudeatzen du: gehienez **20 titulazio**, lehentasun-ordenan ("Instrucciones de preinscripción 2026"). Iturri nagusia: https://universitats.gva.es/es/preinscripcio-universitaria (PDFak testu-geruzarekin; `curl`-ek nabigatzaile-User-Agent behar du).

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2022-2026, kupo orokorra, 1. adjudikazioa + 2026ko azkena)
python3 haztapenak.py   # → haztapenak_2027.json
python3 sortu.py        # → pack.json
```

## Ebaki-notak

- Iturria: "Informes y notas de corte" (`/es/informes-i-notes-de-corte`), "Notas de Corte por Titulaciones y Cupos", zutabea **General**.
- **Erabiltzen dena: 1. adjudikazioa (uztaila)**, urte guztietan: `notas2022.pdf` (2022-07-15), `notas2023.pdf` (2023-07-12), `notas2024.pdf` (2024-07-12), `notas2025_1_11jul.pdf`, `notas2026_1_10jul.pdf`.
  - Arrazoia: 2022-2024rako GVAk 1. adjudikazioa bakarrik gordetzen du (Wayback-en ere ez dago besterik), eta Valentzian hori da erreferentzia ofiziala (GVA, UA "Notas de corte tras la 1ª adjudicación", prentsa).
  - **Kontuz**: hurrengo adjudikazioetan asko jaisten dira. 2026an, 1. adjudikaziotik azkenera (urriak 1, `notas2026_8_1oct.pdf`) 278 gradutan jaitsi zen, mediana −0,95 puntu (adib. Ciencias del Mar UA 9,893 → 5,512). Pakeak `cutKind: 'adj1'` darama (aplikazioak ebaki-nota guztiak «1. adjudikazioa» etiketaz markatzen ditu: bilaketan, laburpenean eta txartelean) eta gradu bakoitzak `fin` = 2026ko azken adjudikazioko nota (laburpenean eta txartelean agertzen da). Beraz, simulagailuaren iritzia kontserbadorea da Valentzian (EHUn eta beste paketeetan prozesuaren amaierako nota erabiltzen da).
  - 2025eko azken adjudikazioa ere gorde da erreferentzia gisa (`notas2025_9_2oct.pdf`).
- Zenbakiaren ondoan: **(Jun.)** → `c`; **(Jul.)** (azken onartua uztaileko PAUtik, ekaineko eskatzaile guztiak sartu ondoren) → `f: "E"`; atzizkirik gabe eta **5** (plazak bete gabe) → `f: "*"`, `c: null`. 2022-2024an atzizkirik gabeko beste balio batzuk daude (deialdia adierazi gabe) → `c`, bandera gabe.
- Gako-kodea: GVAren aurre-matrikula kodea (`v<kodea>`), urteetan egonkorra (izenak aldatzen dira: "-UV" atzizkiak, Telekomunikazio-graduen izen berriak…).
- `irakurri.py`-k `pdftotext -bbox` erabiltzen du (titulu-zutabea x < 320, "General" goiburuaren azpiko zenbakiak). Egiaztapenak (2026-12-02): kode-kopurua = PDFeko testuko kode bakarrak (274/279/288/302/311); gure balio guztiak `-layout` testuan daude; UAren 58 balioak (2026) UAren webguneko taularekin berdin-berdinak.

## Graduak

- 2026ko 1. adjudikazioko gradu guztiak (311) **kenduta**: zentro atxiki pribatuak (`(Privado)`: Florida, EDEM, ESIC, IMEP; 17) eta UPVren Hangzhouko (Txina) Beihang campuseko 4 graduak → **290**.
- Eldako Lan Harremanen Eskola (UA, "Adscrito publico") → sartuta, oharrarekin.
- PARS (gradu + masterra jarraian, UPV eta UJI): gradu gisa sartuta, jatorrizko graduaren haztapenekin (taularen oharra; "Relación GRADOS-PARS 2026").
- Izenak gaztelaniaz bi hizkuntzetan (Madrilen bezala). Izen bera duten graduak bereizteko atzizkiak (`SUFFIX`): UAko Itzulpengintza (frantsesa/alemana/ingelesa, eskaintzako PDFa), UA Kriminologia online, UMH Zuzenbidea aurrez aurre (508, 100 plaza) / erdi-presentziala (528, 80 plaza; UMHren 2026-27ko eskaintza). **UVko Traducción y Mediación Interlingüística**: 160 = ingelesa (50 plaza); 159 eta 161 frantsesa eta alemana dira (25na), baina ez dugu iturri ofizialik aurkitu zein den zein → hala adierazten da.
- Plazak: 2026 ("Oferta de plazas … Convocatoria 2026", `oferta_<uni>.pdf`). UJIko Historia y Patrimonio (411): eskaintzako lerroan kodea falta da → 60 eskuz (`PLACES_FIX`).
- Jakintza-adarra: ez da jarri (Valentzian ez dago LHko lehentasunik; ikus behean).

## Haztapenak (aurre-matrikula 2027 → 2027-28 ikasturtea)

- "PONDERACIONES 2027" (Comisión Gestora, 2026-05-05), `ponderaciones2027.pdf`, 9 orri, 30 zutabe goiburu biratuekin; `haztapenak.py`-k orri bakoitzeko goiburutik hartzen ditu zutabeen x-erdiguneak (`MAP` → `SUBJ` id-ak).
- Errenkada bat gradu-izen bakoitzeko, unibertsitate guztietan berdina ("Derecho (UA, UJI, UMH, UV)"). 133 errenkada, 1330 balio. Irudiarekin alderatuta (ADE, Arqueología, Biología, …): bat datoz.
- Valentziera (Llengua i Literatura II) zutabea kanpo (euskal ikasleek ez dute egiten; 20 balio).
- Ikasgai komunak ere haztatzen dira (Gaztelania, Espainiako Historia, Filosofiaren Historia, atzerriko hizkuntza → `atzerri1`).
- Gradu bikoitzak: **ikasgai bakoitzeko haztapen altuena** bi graduen artean (taularen oharra) → errenkada bateratua (`COMBO`). Izenen lotura: automatikoa + `ALIAS` eskuz.

## Baldintzak ("Grados con condiciones especiales en la Preinscripción 2026")

- Ingelesa B1 aurre-matrikulan: UA Relaciones Internacionales eta Derecho + RRII; UV BIA, Derecho + Economía, Derecho + RRII.
- Ingelesa B2: UJI Economía de la Empresa Internacional (IBE).
- Beste baldintza guztiak (gaztelania/valentziera B2) gaztelaniaz ikasi ez dutenentzat bakarrik → ez dira jarri.

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: plazak onarpen-notaren eta eskaerako lehentasun-ordenaren arabera esleitzen dira; lehentasun bakarra ekaineko/uztaileko deialdiarena da (GVA, "Instrucciones de preinscripción 2026", 2. atala). RD 534/2024, 23.2 art.: aukerakoa da unibertsitateentzat. `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-02.

## Urtero berrikusi

Ebaki-noten karpeta berria (uztailetik urrira, 1. adjudikazioa eta azkena), "PONDERACIONES 20xx" berria (maiatza), eskaintzako PDFak, "Grados con condiciones especiales", "Relación Grados-PARS" eta jarraibideak (gehienezko titulazioak).
