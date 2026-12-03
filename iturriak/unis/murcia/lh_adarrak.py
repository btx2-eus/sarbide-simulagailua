#!/usr/bin/env python3
"""Murtzia (UM/UPCT, DURM): LHko zikloen adarrak, EHUren taularekiko aldeak → lh_adarrak.json {zikloaren kodea: [adarrak]}.

Erabilera: python3 lh_adarrak.py

Iturria: "Relaciones entre títulos de Formación Profesional Superior y ramas de conocimiento de enseñanzas universitarias
de grado" (UM, pdf/adscripcion_familias_ramas.pdf, 14 orri). Taula horrek ziklo-taldeak eta haien adarrak ditu, baina
diseinua (adar-zerrenda taldearen erdian, lerro-jauziak) ez da segurua automatikoki irakurtzeko; beraz, taula eskuz
erkatu zen EHUren taularekin (iturriak/fp/zikloak.json, 2018-11-28) eta aldeak hemen daude, familiaka.
Gainerako ziklo guztiak (arte plastikoak eta kirol-teknikariak barne) EHUren taulako adar berberekin daude.
1 Arte eta Humanitateak, 2 Zientziak, 3 Osasun Zientziak, 4 Gizarte eta Lege Zientziak, 5 Ingeniaritza eta Arkitektura.
Egiaztatua 2026-12-03.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
UM = {
    # Electricidad y Electrónica: talde osoa → Ingeniería y Arquitectura (EHU: Electromedicina [2, 5])
    '783': [5],
    # Fabricación Mecánica: Moldeo de Metales eta Polímeros → IyA (EHU [2, 5])
    '758': [5],
    # Imagen Personal: talde osoa → Ciencias, Ciencias de la Salud (EHU: Caracterización [3, 4])
    '766': [2, 3],
    # Instalación y Mantenimiento: Mantenimiento de Equipo Industrial / Mecatrónica → IyA (EHU 545 [2, 5])
    '545': [5],
    # Seguridad y Medio Ambiente: Coordinación de Emergencias eta Educación y Control Ambiental → Ciencias;
    # Química Ambiental / Química y Salud Ambiental → Ciencias, Ciencias de la Salud
    '779': [2], '551': [2, 3], '784': [2, 3],
    # Servicios Socioculturales: Mediación Comunicativa eta Promoción de Igualdad de Género → CC. Sociales y Jurídicas
    '781': [4], '782': [4],
    # Transporte y Mantenimiento de Vehículos: talde osoa → Ciencias, IyA (EHU: Automoción, Aeromecánico, Aviónica LOGSE [5])
    '541': [2, 5], '740': [2, 5], '542': [2, 5], '543': [2, 5],
}


def main():
    Z = {str(z['code']): z for z in json.load(open(os.path.join(HERE, '..', '..', 'fp', 'zikloak.json')))}
    for c, r in UM.items():
        assert c in Z, c
        assert sorted(Z[c]['r']) != r, (c, 'EHUren berdina')
        print(f"  {c} {Z[c]['plan'] or '':5} {Z[c]['name'][:60]:60} EHU {Z[c]['r']} → UM {r}")
    json.dump(UM, open(os.path.join(HERE, 'lh_adarrak.json'), 'w'), indent=0)
    print(len(UM), 'ziklo')


if __name__ == '__main__':
    main()
