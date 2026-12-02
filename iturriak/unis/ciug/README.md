# Galizia: unibertsitate publikoak (CiUG: UDC, USC, UVigo)

Aurre-matrikula bakarra Galiziako Unibertsitateen arteko Batzordearen (CiUG) bidez, hiru unibertsitate publikoetarako: A Coruñako Unibertsitatea (UDC: A Coruña, Ferrol), Santiago de Compostelako Unibertsitatea (USC: Santiago, Lugo) eta Vigoko Unibertsitatea (UVigo: Vigo, Ourense, Pontevedra).

Eskaera-muga: "ata cinco ensinanzas universitarias diferentes, cun máximo de dez peticións no caso de ensinanzas … dispensada en máis dun centro" (Convocatoria de preinscrición 2026, 7. oinarria, `pdf/convocatoria_preinscricion_2026.pdf`) → `max: 10`. Hau da, gehienez 5 gradu desberdin, eta gradu bera zentro batean baino gehiagotan eskatuz gero 10 eskaera arte. Aplikazioak 10eko muga bakarrik egiaztatzen du.

## Eraiki

```
python3 irakurri.py     # → ebakiak.json (2022-2026)
python3 haztapenak.py   # → haztapenak.json (2027-28)
python3 sortu.py        # → pack.json (eta gradu bakoitzaren urteak pantailan)
```

## Ebaki-notak

- Iturria: CiUGren "Notas de corte", hau da, matrikulara deitutako azken pertsonaren nota, prozesuaren amaieran (azaroa). **Kupo orokorra** ("Xeral" zutabea).
  - 2026/27: `pdf/notas_corte_2026.pdf` (CiUG, 2026-11-19, "derradeira listaxe, convocatoria vacantes"; ciug.gal hasiera-orrian "Notas de corte").
  - 2023/24, 2024/25, 2025/26: `pdf/notas_corte_3anos_2023-2025.pdf` (CiUG, "Notas de corte 3 últimos anos", 2026-03; admision-sug orrian). 2025eko zutabea urte horretako azken orriarekin alderatuta (2025-10-23ko bertsioa, Wayback): bat dator.
  - 2022/23: `pdf/notas_corte_2022.pdf` (CiUG, 2022-10-20, Wayback Machine-ren kopia, `ciug.gal/PDF/ACCESO2022/notas_corte.pdf`).
- Kodeak: 5 zifra (2023tik), lehen zifra = campusa (1 Ourense, 2 Pontevedra, 3 Vigo, 4 Santiago, 5 Lugo, 6 A Coruña, 7 Ferrol). 2022an 4 zifra: ×10 (`p` → 0, `v`/`i` → 1). Kodeak urte guztietan egonkorrak dira (2022/23ko izenak 2023koekin alderatuta).
- Bandera: "Ord." eta nota > 5 → `c`; "Ext." (azken deitua ohiz kanpoko deialdikoa da, hau da, ohiko deialdiko guztiak sartu ziren) eta nota > 5 → `f: "E"`, `c` = nota hori; nota 5,000 → `"*"`. 2022an "E" atzizkia = "Ext.".
- 2026ko azken zerrendak irailaren hasierako "sexto prazo"-ko notak baino baxuagoak izan daitezke (adib. Ciencias Empresariais 7,634 → 5,178): azken zerrenda da erreferentzia.

## Graduak

- 2026ko orriko 194 errenkada → **194 gradu** (zentro atxikiak barne, kupo orokorra CiUGren bidez esleitzen baita).
- Izenak galegoz bi hizkuntzetan (Kataluniako paketearen irizpidea). Simultaneotasunak eta PCEOak "A + B" erara (`DISPLAY`); aldaerak parentesi artean (presencial / en liña / dual / en inglés / Meixoeiro / Povisa; PARS = gradua + masterra ibilbide jarraituan).
- Oharrak plazen eskaintzatik (`pdf/oferta_prazas_2026-27.pdf`): zentro atxikia (`ADSC`), zentro atxikia "con condicións económicas superiores" (`ADSC_SUP`), CSHGko matrikula bikoitza (Xestión de Empresas Hostaleiras). Eskakizunak (`req`): proba espezifikoa (JFJZ/CAFD, `PROBA`) eta hizkuntza-baldintzak (Relacións Internacionais Ourense eta Ferrol, Xestión Industrial da Moda; `LANGREQ`).
- Plazak: 2026/27ko eskaintza (Anexo II, CiUG), kodearen bidez automatikoki (194/194).

## Haztapenak

- Iturria: "Parámetros de ponderación de materias troncais de modalidade e materias de opción da PAU … do Sistema Universitario de Galicia · Acceso ao curso 2027-2028" (CiUG, 2026-10-13), `pdf/ponderacions_2027.pdf`. Hiru unibertsitateentzat berdinak, gradu-izen orokorraren arabera (ez campusaren arabera).
- `haztapenak.py`: 6 orri (adar bakoitzeko taula bat + gradu bikoitzak / irekiak), orri bakoitzak bere zutabeak goiburu biratuekin. Gelaxka guztiek balio bat dute (0 barne) → 128 errenkada, 2718 zenbaki, denak esleituta. Irudiarekin alderatuta (Ciencias da Saúde orria; Enxeñaría Informática, Dereito): bat datoz.
- PDFaren "Author" metadatuak `pdftotext -bbox` hausten du: script-ak lehenik `pdftocairo -pdf`-rekin berridazten du aldi baterako fitxategi batean.
- Hizkuntza: "2ª Lingua estranxeira II" bakarrik haztatzen da → `atzerri2`. Lehen atzerriko hizkuntza ikasgai komuna da.
- Izen laburtuak edo desberdinak (adib. "Sim. Enx. Agraria…", "Grao en Enx. de Tecn. de Telecomunicación") eskuz lotuta `WMAP`-en; gainerakoak izen normalizatuaren bidez. Haztapen-errenkada guztiak erabiltzen dira.

## LHko lehentasuna

Ez dago lanbide-familia → jakintza-adarra lehentasunik: kupo orokorreko plazak onarpen-notaren arabera esleitzen dira, eta Batxilergoa eta LH bide biak dituenak bat aukera dezake ("Se marca as dúas vías, a aplicación Nerta elixirá a vía que máis lle conveña"). Iturria: Convocatoria de preinscrición 2026, 7. oinarria, 2.a). `sortu.py`-n `fpPrio: False` eta `fpSrc`. Egiaztatua 2026-12-02.

## Urtero berrikusi

- Azaroan, CiUGren "Notas de corte AAAA" berria (hasiera-orria edo admision-sug) → `pdf/notas_corte_AAAA.pdf` eta `irakurri.py` (urte berria gehitu, zaharrena kendu; "3 últimos anos" orria eguneratzen bada, haren zutabeak erabili).
- Plazen eskaintza berria → `pdf/oferta_prazas_AAAA-AA.pdf` (kodeak automatikoki); oharren multzoak (`ADSC`, `ADSC_SUP`, `PROBA`, `LANGREQ`) berrikusi.
- Haztapen berriak (urrian, "Ponderacións AAAA") → `pdf/ponderacions_AAAA.pdf` eta `haztapenak.py`.
- Gradu berriak edo izen-aldaketak → `WMAP`, `DISPLAY`.
