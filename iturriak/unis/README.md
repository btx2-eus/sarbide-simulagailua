# Beste unibertsitateak: datu-paketeak

Unibertsitate bakoitzak karpeta bat: `iturriak/unis/<kodea>/`, barruan:

- `pack.json` (behean formatua). `build_data.py`-k automatikoki irakurtzen du.
- Jatorrizko PDFak / CSVak (ebaki-notak urteka, haztapen-taula), eta nola transkribatu ziren azaltzen duen `README.md` laburra.

Ikaslearen BN eta SF Euskadin ateratzen dira eta Espainia osoan balio dute. Unibertsitate bakoitzetik behar dena:
haztapenak (a·M1 + b·M2), ebaki-notak (kupo orokorra, azken 5 urteak ahal bada) eta aurre-matrikularen arauak.

## Egiaztatu

```
python3 tresnak/check_pack.py iturriak/unis/<kodea>/pack.json
```

`build_data.py`-k ere egiaztapen berak egiten ditu eta huts egiten du paketeren batek akatsak baditu.
Azken urteko ebaki-notak QEDUrekin alderatu (Ministerioa, unibertsitate publikoak, xlsx/csv deskarga): https://www.ciencia.gob.es/Universidades/QEDU.html

## pack.json formatua

```json
{
  "uni": {
    "code": "upna",
    "short": "UPNA",
    "name": {"eus": "Nafarroako Unibertsitate Publikoa", "cas": "Universidad Pública de Navarra"},
    "comm": {"eus": "Nafarroa", "cas": "Navarra"},
    "max": 8,
    "src": {"cuts": "https://…", "weights": "https://…", "prein": "https://…"},
    "checked": "2027-07-20"
  },
  "weights": {
    "ENFERMERIA": {"biologia": 0.2, "kimika": 0.2, "matematika": 0.1}
  },
  "degrees": [
    {
      "key": "erizaintza",
      "campus": {"eus": "Iruñea", "cas": "Pamplona"},
      "eus": "Erizaintza", "cas": "Enfermería",
      "w": ["ENFERMERIA"],
      "rama": [3],
      "req": null,
      "h": {"2025": {"p": 120, "c": 11.534, "f": ""}, "2026": {"p": 120, "c": 11.602, "f": ""}}
    }
  ]
}
```

- `code`: letra xeheak eta zenbakiak (ez `ehu`, ez `x`). Graduen id-ak `<code>_<key>` izango dira.
- `max`: zenbat gradu eska daitezkeen unibertsitate horren aurre-matrikulan (1–30; mugarik ez badago, 30).
- `weights`: ikasgaien id-ak `build_data.py`-ko `SUBJ` zerrendakoak; koefizienteak 0.1 edo 0.2.
  Gradu bikoitzetan, `w`-n bi errenkada (altuena hartzen da).
- `rama`: jakintza-adarra(k), 1 Arte eta Humanitateak, 2 Zientziak, 3 Osasun Zientziak, 4 Gizarte eta Lege Zientziak, 5 Ingeniaritza eta Arkitektura (LHko lehentasunerako).
- `h`: urtea → `p` plazak (ezezaguna bada `null`), `c` ebaki-nota (5–14), `f`: `""`, `"*"` (plazak bete gabe, `c: null`), `"E"` (ohiko deialdian plazak bete gabe; `c` ezohikoko nota), `"S"` (lehen epean plazak bete gabe; `c` bigarren epeko nota) edo `"P"` (lehentasuna zuten guztiak sartu ziren; `c` = lehentasunik gabeko LHko azken onartua; `fpPrio: true` behar du). Banderadun urteetan ebakia 5 da, `"P"`-n izan ezik lehentasunik gabeko LHko ikaslearentzat (orduan `c`). Azken urtea derrigorrezkoa.
- LHko lehentasuna (aukerakoa, `uni`-n): `fpPrio: true` unibertsitateak lanbide-familia → adar lehentasuna badu (EHUren antzera); orduan gradu guztiek `rama` behar dute. `fpR` = `{zikloaren kodea: [adarrak]}`, EHUren taularekiko (`iturriak/fp/zikloak.json`) aldeak bakarrik. Graduan `fpC` = gradu horretan lehentasuna duten ziklo gehigarrien kodeak (adib. Murtzia: Ganadería → Veterinaria). `fpR`-n `[]` = zikloak ez du lehentasunik inon. Graduan `fpAll: true` (2+ adar): zikloak adar guztiei lotuta egon behar du (Andaluziako "sin área" gradu bikoitzak). `fpPrio: false` + `fpSrc`: lehentasunik ez (iturriarekin).
- `mathOne: true` (aukerakoa, `uni`-n): Matemáticas II eta Matemáticas Aplicadas a las CC. SS. II biek 0,2 haztatzen badute, onena bakarrik kontatzen da beste ikasgai batekin (Andaluzia).
- `short`: testua edo `{"eus", "cas"}` (adib. Madril / Madrid). `pub` (aukerakoa, `{"eus", "cas"}`): nork argitaratzen dituen notak, taularen oharrerako ("Madrilgo Erkidegoak" / "la Comunidad de Madrid"); bestela `<short>k` / `la <short>`.
- Haztapen-gakoa `<id>@adm`: ikasgaia onarpen-fasean egiten bada bakarrik haztatzen du (adib. Madril: Filosofiaren / Espainiako Historia).
- Eskaera bakarra unibertsitate batzuentzat (Madrilgo barruti bakarra): pakete bakarra, eta unibertsitatea campusean.
- `req` / `note` (aukerakoak): `{"eus": "…", "cas": "…"}` testua, txartelean agertzen da.
