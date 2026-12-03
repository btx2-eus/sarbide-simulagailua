# Unibertsitate publikorako sarbide-simulagailua

BTX2ko ikasleentzako (eta tutore, orientatzaile eta familientzako) tresna: batxilergoko eta USaPeko notak sartuta, onarpen-nota kalkulatzen du eta graduak alderatzen ditu EHUren (8 gradu arte, azken 5 urteak) eta beste unibertsitate publiko batzuen (UPNA, Madril, Errioxa, Katalunia, Aragoi, Valentzia, Gaztela eta Leon, Kantabria, Asturias, Galizia, Gaztela-Mantxa, Extremadura, Murtzia, Andaluzia, Balear Uharteak, Kanariak) ebaki-notekin. EUS/CAS. Lehen izena: "EHU sarbide-simulagailua".

## Fitxategiak

- `index.html`: orrialde osoa, GitHub Pagesen jartzeko (datuak barruan).
- `artifact.html`: orrialde bera, Claude Artifact gisa argitaratzeko (doctype gabe).
- `src/index.template.html`: iturburua (HTML + CSS + JS). Hau editatu.
- `datuak.js`: sortua; ez editatu eskuz.
- `iturriak/`: EHUren PDFak, eskuz egindako transkripzioak (`tYYYY.csv`) eta haztapen-taularen erauzketa (`param_raw.json`).
- `tresnak/`: OCR (macOS Vision), pixel-laginketa haztapenetarako, eta build scriptak.

## Datuak

- Ebaki-notak: EHU, "Plaza kopuruak eta onarpenerako gutxieneko notak", kupo orokorra (Batxilergoa + LH), 2022-23 … 2026-27.
  `*` = plazak bete gabe (5 nahikoa). `E` = ezohiko deialdiko (bigarren deialdiko) nota; ohikoan plazak bete gabe, beraz 5 nahikoa (esanahia egiaztatuta, 2026-12).
- Haztapenak: EHU, "Parámetros de ponderación curso 2026-2027 y siguientes".
- PDFak irudi gisa daude: notak begiz transkribatu ziren eta OCRarekin kontrastatu (`tresnak/check.py`).
  Haztapenak gelaxken kolorearen bidez irakurri ziren (gris argia = 0,1; iluna = 0,2) eta orri bakoitza begiz egiaztatu zen.

## Urtero eguneratzeko (uztaila/iraila)

Paketeak (UPNA, Madril, Errioxa, Katalunia, Aragoi, Valentzia, Gaztela eta Leon, Kantabria, Asturias, Galizia, Gaztela-Mantxa, Extremadura, Murtzia, Andaluzia, Balear Uharteak, Kanariak — ULL eta ULPGC): urteko laburpena argitaratzean, eguneratu `iturriak/unis/<kodea>/sortu.py`-ko taula (urte berria gehitu, zaharrena kendu) eta haztapen-PDF berria; gero build.


1. Deskargatu EHUren PDF berria `iturriak/`-era eta errendatu: `pdftoppm -r 300 -png URTEA.pdf iturriak/img_URTEA`.
2. Sortu `iturriak/tURTEA.csv` (`campus|gakoa|plazak|nota`), aurreko urtekoa eredu gisa hartuta.
3. `tresnak/build_data.py`: gehitu urtea `years`-en eta kendu zaharrena (5 urte), gradu berriak `DEG`-en.
4. `python3 tresnak/build_data.py && python3 tresnak/build_html.py`.

## Kalkulua

- BN = BTX1 + BTX2ko ikasgai guztien batez bestekoa (Erlijioa kanpo), 2 hamartar.
- SF = sarbide-faseko 5 azterketen batez bestekoa (4, euskaratik salbuetsita), 3 hamartar; gutxienez 4.
- NAG = 0,6·BN + 0,4·SF + a·M1 + b·M2 (bi haztapen onenak, ≥ 5 diren azterketetatik; sarbide-fasekoak barne). Gradu bikoitzetan, bi graduen haztapenetatik altuena.
- Onarpen-fasea: gehienez 3 ikasgai, sarbide-fasekoen desberdinak, + 2. atzerriko hizkuntza; ikasgai bakoitza behin bakarrik kontatzen da (`admStatus`).
- "Zenbat behar duzu?": helburuak arau guztiak batera betetzen ditu: SF ≥ 4, 0,6·BN + 0,4·SF ≥ 5, haztatzen duen ikasgaia ≥ 5, eta NAG ≥ ebaki-nota.
- Emaitzak iragana deskribatzen du, ez iragarpena: "k/n ikasturtetan berdintzen edo gainditzen duzu". 3 ikasturte baino datu gutxiagorekin ez da emaitzarik ematen.
- Baldintza gehigarriak (EHUren aurre-matrikulako galderak, 2027): `reqsOf()` txantiloian (Medikuntza euskaraz, Haur/Lehen Hezkuntza: euskara B2; Biomedical Engineering: ingelesa B2; Logopedia: ingelesa + euskara B2; JFKZ: proba espezifikoa). Urtero berrikusi.
- "Zer gertatuko litzateke…?": graduatzaileak (BN, SF eta onarpen-faseko ikasgaiak) notetaren kopia simulatu baten gainean; benetako notak ez dira aldatzen (`WI`, `withView`). Ikasgairik aukeratu ez bada, gomendioaren konbinazioa erabiltzen da.
- Plazak: azken bi ikasturteen artean ±15 % edo gehiago aldatzen badira, oharra txartelean. Joera: ebaki-nota errealen (*/E gabe, gutxienez 3) erregresio-malda, |malda| ≥ 0,2/urte.
- Inprimatzeko orria: `@media print` (inprimakia eta botoiak ezkutatuta, sartutako notak goian). Artifact-ean ez dago inprimatzerik; web-orrira estekatzen du.
- LHtik (goi-mailako zikloa): `S.via = 'fp'`. NAU = zikloaren nota; ez dago sarbide-faserik; NAG = NAU + a·M1 + b·M2. Onarpen-fasean gehienez 3 ikasgai (komunak barne) + atzerriko hizkuntza bat. Ebaki-notak berberak (kupo orokorra: Batxilergoa + LH). Lehentasuna: lanbide-familiari lotutako jakintza-adarra; graduen adarra (`rama`) haztapen-PDFaren orritik dator (1 Arte eta Humanitateak … 5 Ingeniaritza eta Arkitektura).
- LH lehentasuna: `iturriak/fp/familiak_adarrak_2018.pdf` (EHU, "Ciclos Formativos de Grado Superior y Ramas de Conocimiento", 2018-11-28) → `python3 tresnak/fp_familiak.py` → `iturriak/fp/zikloak.json` (236 ziklo: LH, Arte Plastikoak eta Diseinua, Kirol Teknikaria) → `datuak.js` (`cycles`). Ikasleak zikloa aukeratuz gero, gradu bakoitzean lehentasuna duen ala ez esaten da. EHUk zerrenda berria argitaratzen badu, ordeztu PDFa eta berriz exekutatu.
- Lehen esleipena (uztaila): EHUk ez du gradu guztien zerrenda argitaratzen (prentsak 5 altuenak bakarrik). 2026: Medikuntza 12,651 / Odontologia 12,550 / Biomedical Eng. 12,523 / Biokimika 12,36 lehen zerrendan, behin betikoak baino 0,03–0,41 altuago. Azalpenean (`how2`) adibide gisa.
- Egiaztapena (2026-12-01): iturriko PDFak EHUk gaur argitaratzen dituenen berdinak dira (byte bera). Ebaki-notak errenkadaz errenkada alderatu dira gaztelaniazko zerrendekin (2026: testu-geruza; 2022-2025: OCR + begiz): 4 gelaxkatan EHUren bi zerrendek ez datoz bat → altuena hartzen da eta ≠ oharra erakusten da (`DISAGREE`, `build_data.py`). Haztapenak: 69 errenkadak bat datoz EHUren sarbide-gidarekin (`gida_cast.pdf`, testua).
- Zikloen izenak euskaraz: `tresnak/zikloak_eu.py` → `iturriak/fp/zikloak_eu.json` (`ne`, `fe` datuetan). LOE zikloak Eusko Jaurlaritzaren zerrendatik (ciclos_LOE, 2014-12-19), izen-sintagma bihurtuta; LOGSE, arte eta kirol zikloak terminologia berarekin euskaratuta. EHUk zerrenda berria argitaratzen badu, kode berriei izena gehitu (scriptak kode falta bada huts egiten du).
- Batxilergoko ikasgaiak (ikasgaiz ikasgai): goitibeherako zerrenda, 76/2023 Dekretuko izen ofizialekin (11.–15. art.: komunak eta modalitatekoak; II. eranskina: aukerakoak), EUS/CAS. "Beste bat" aukerarekin ikastetxearen ikasgaia idatz daiteke. Errenkadek `s` (ikasgaiaren id-a, `BS` txantiloian) gordetzen dute; testu librean gordetako datu zaharrak `migrateRows()`-ek bihurtzen ditu.
- Beste unibertsitateak (2026-12-01, 0. eta 1. faseak):
  - **Eskuzko modua**: "Beste unibertsitate batzuk (eskuz)" atala. Ikasleak gradua, unibertsitatea, ebaki-notak (azken ikasturtekoa derrigorrezkoa, 5–14) eta haztapenak sartzen ditu; `S.custom`-en gordetzen da (id-ak `x1`, `x2`…, haztapenak `D.weights['x:<id>']`). Gehienez 8.
  - **Datu-paketeak**: unibertsitate bakoitza `iturriak/unis/<kodea>/pack.json` (formatua: `iturriak/unis/README.md`), `tresnak/check_pack.py`-rekin egiaztatua; `build_data.py`-k automatikoki gehitzen ditu (`D.unis`, graduen `uni` eremua). Paketeak daudenean bakarrik agertzen dira unibertsitate-iragazkia eta zerrenda bereiziak (unibertsitate bakoitzak bere aurre-matrikulako ordena eta muga, `max`). Paketeak: UPNA (Nafarroa, 41 gradu, `iturriak/unis/upna/`) Madril (barruti bakarra: UCM, UAM, UAH, UC3M, UPM, URJC; 557 gradu, `iturriak/unis/madrid/`) Errioxa (UR, 21 gradu, `iturriak/unis/ur/`), Katalunia (aurre-matrikula bakarra: UB, UAB, UPC, UPF, UdL, UdG, URV; 414 gradu, `iturriak/unis/cat/`) Aragoi (Zaragozako Unibertsitatea: Zaragoza, Huesca, Teruel, La Almunia; 77 gradu, `iturriak/unis/unizar/`), Valentzia (aurre-matrikula bakarra: UA, UJI, UMH, UPV, UV; 290 gradu, 1. adjudikazioko notak, `iturriak/unis/valencia/`) Gaztela eta Leon (aurre-matrikula bakarra: UBU, ULE, USAL, UVa; 288 gradu, `iturriak/unis/cyl/`) Kantabria (UC, 36 gradu, `iturriak/unis/uc/`), Asturias (Uniovi, 65 gradu, `iturriak/unis/uniovi/`), Galizia (CiUG, aurre-matrikula bakarra: UDC, USC, UVigo; 194 gradu, `iturriak/unis/ciug/`) Gaztela-Mantxa (UCLM, 105 gradu, notak Power BI paneletik, `iturriak/unis/uclm/`) Extremadura (UEx, 80 gradu, 2023-2026, plazarik gabe, `iturriak/unis/uex/`), Murtzia (barruti bakarra: UM eta UPCT; 91 gradu; UPCT lehen zerrendako notak; LHko lehentasuna eta S/P banderak, `iturriak/unis/murcia/`), Andaluzia (DUA, barruti bakarra: UAL, UCA, UCO, UGR, UHU, UJA, UMA, UPO, US; 629 gradu; haztapenak BOJAtik posizioz + OCR; LHko lehentasuna DUAren lotura-taulatik; matematika-araua `mathOne`, `iturriak/unis/andalucia/`), Balear Uharteak (UIB: Palma, Eivissa, Menorca eta hiru zentro atxiki; 60 gradu; ohiko deialdiko azken prozesua, 2022-2023 Wayback kopietatik; LHko lehentasuna UIBren adar-taulatik, `iturriak/unis/uib/`) eta Kanariak, bi aurre-matrikula bereizirekin: ULL (La Laguna, 57 gradu, 2024-2026; ebaki-notak eta haztapenak irudi-PDFetatik, OCR eta pixel-irakurketa; `iturriak/unis/ull/`) eta ULPGC (52 gradu, 2022-2026, plazak 2026; www.ulpgc.es-k curl blokeatzen du, PDFen testua nabigatzailean irakurria; `iturriak/unis/ulpgc/`). Ikus bakoitzaren README-a. Erkidego autonomo guztiak daude (17, Euskadi barne; 2026-12-03).
  - Logika: ikaslearen sarbide-nota (BN, SF / LHko nota) bera da leku guztietan; helmugako haztapenak eta ebaki-notak bakarrik aldatzen dira.
