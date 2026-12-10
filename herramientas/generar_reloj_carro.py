#!/usr/bin/env python3
"""Genera el proyecto `reloj-carro/`: PCB circular (44 mm) detrás de una pantalla redonda táctil de 1,28".

Uso: generar_reloj_carro.py [directorio_salida]   (por defecto `reloj-carro/` en la raíz del repositorio)

Entrada de 9-32 V de la batería por un tornillo M3 -> fusible -> diodo de polaridad inversa -> TVS (SMAJ33A) ->
condensadores de entrada -> buck LM5164 de 5 V -> LDO AP2112K de 3,3 V. Los 5 V salen por un conector JST SH de 2
pines hacia el conector de batería de la pantalla; un puente de 0 Ω (sin montar) lleva los 3,3 V al conector de
enlace de 4 pines (GND, 3V3, TX, RX; TX/RX se usan como I2C). Un ADS1115 lee 4 entradas analógicas, cada una con
una resistencia THT `Rup` a 3,3 V (para sondas tipo NTC), una resistencia en serie, un condensador y diodos de
fijación. Un buzzer activo de 5 V se maneja con un NPN desde el pad `IO8` de la pantalla.

Reutiliza el motor de `generar_modulo_poder.py` (cableado solo por etiquetas). El PCB (2 capas) trae el contorno
circular de 44 mm, los 6 tornillos M3 en las posiciones que fijó el usuario y el resto de huellas aparcadas
fuera del contorno, SIN pistas y SIN planos. Si el PCB ya existe no lo sobrescribe (usa --forzar).
"""
import math
import os
import json
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_modulo_poder as M  # noqa: E402

g = M.g
PROJ = "reloj-carro"
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "fusilera/" + PROJ))
SOT = "Package_TO_SOT_SMD"
TORN = "MountingHole:MountingHole_3.2mm_M3_Pad"
# conectores verticales hacia la pantalla: datos JST SH de 1,0 mm; batería PicoBlade / MX1.25 de 1,25 mm
CON_DATOS = "Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical"
CON_BATERIA = "Connector_Molex:Molex_PicoBlade_53398-0271_1x02-1MP_P1.25mm_Vertical"

# Centro del PCB y rejilla de tornillos (mm): columnas en x-12 y x-2, filas en y-10, y, y+10 (corrida a un lado)
CX, CY, RADIO = 100.0, 100.0, 22.0
TORNILLOS = {"J1": (CX - 17.5, CY - 5.2), "J2": (CX - 17.5, CY + 4.8), "J3": (CX, CY - 17.5),
             "J4": (CX, CY - 5.67), "J5": (CX, CY + 6.17), "J6": (CX, CY + 18.0)}

PARTES = [
    # entrada y protecciones
    ("J1", "Connector:Screw_Terminal_01x01", "tornillo M3 +12V", TORN, 25.4, 50.8, {1: "VIN_BORNE"}),
    ("J2", "Connector:Screw_Terminal_01x01", "tornillo M3 GND", TORN, 25.4, 76.2, {1: "GND"}),
    ("F1", "Device:Fuse", "2A lento 63V", "Fuse:Fuse_1206_3216Metric", 88.9, 50.8, {1: "VIN_BORNE", 2: "VIN_F"}),
    ("D1", "Device:D_Schottky", "SS26", "Diode_SMD:D_SMA", 139.7, 50.8, {2: "VIN_F", 1: "VIN_D"}),
    ("D2", "Device:D_Zener", "SMAJ33A", "Diode_SMD:D_SMA", 165.1, 50.8, {1: "VIN_D", 2: "GND"}),
    ("C1", "Device:C_Polarized", "47uF 63V", "Capacitor_SMD:CP_Elec_6.3x7.7", 215.9, 50.8, {1: "VIN_D", 2: "GND"}),
    ("C2", "Device:C", "2.2uF 100V X7R", "Capacitor_SMD:C_1210_3225Metric", 241.3, 50.8, {1: "VIN_D", 2: "GND"}),
    ("C3", "Device:C", "2.2uF 100V X7R", "Capacitor_SMD:C_1210_3225Metric", 266.7, 50.8, {1: "VIN_D", 2: "GND"}),
    # cerámico pegado a VIN y GND del LM5164 (lazo de conmutación corto, hoja del LM5164 7.4.1.1)
    ("C4", "Device:C", "1uF 100V X7R", "Capacitor_SMD:C_0805_2012Metric", 292.1, 50.8, {1: "VIN_D", 2: "GND"}),
    # reserva para el arranque del motor: Panasonic EEE-FK1J221AQ (D12,5 x 13,5 mm), cara trasera
    ("C16", "Device:C_Polarized", "220uF 63V", "fusilera:CP_Elec_12.5x13.5", 193.04, 55.88, {1: "VIN_D", 2: "GND"}),
    # buck de 5 V (misma red que el módulo de poder)
    ("R1", "Device:R", "1M", "Resistor_SMD:R_0805_2012Metric", 25.4, 114.3, {1: "VIN_D", 2: "EN"}),
    ("R2", "Device:R", "300k", "Resistor_SMD:R_0805_2012Metric", 50.8, 114.3, {1: "EN", 2: "GND"}),
    ("C5", "Device:C", "2.2nF 50V X7R", "Capacitor_SMD:C_0805_2012Metric", 76.2, 114.3, {1: "BST", 2: "SW"}),
    ("R3", "Device:R", "390k", "Resistor_SMD:R_0805_2012Metric", 101.6, 114.3, {1: "SW", 2: "RIPPLE"}),
    ("C6", "Device:C", "1nF", "Capacitor_SMD:C_0805_2012Metric", 127.0, 114.3, {1: "RIPPLE", 2: "+5V"}),
    ("C7", "Device:C", "82pF C0G", "Capacitor_SMD:C_0805_2012Metric", 152.4, 114.3, {1: "RIPPLE", 2: "FB"}),
    ("R4", "Device:R", "301k", "Resistor_SMD:R_0805_2012Metric", 177.8, 114.3, {1: "+5V", 2: "FB"}),
    ("R5", "Device:R", "95.3k", "Resistor_SMD:R_0805_2012Metric", 203.2, 114.3, {1: "FB", 2: "GND"}),
    ("R6", "Device:R", "31.6k", "Resistor_SMD:R_0805_2012Metric", 228.6, 114.3, {1: "RON", 2: "GND"}),
    ("L1", "Device:L", "22uH 1.2A", "Inductor_SMD:L_Changjiang_FNR5040S", 254.0, 114.3, {1: "SW", 2: "+5V"}),
    ("U1", "Regulator_Switching:LM5164DDA", "LM5164DDA", "Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm", 63.5, 177.8,
     {1: "GND", 9: "GND", 2: "VIN_D", 3: "EN", 4: "RON", 5: "FB", 7: "BST", 8: "SW"}),
    ("C8", "Device:C", "22uF 16V X7R", "Capacitor_SMD:C_1206_3216Metric", 127.0, 177.8, {1: "+5V", 2: "GND"}),
    # LDO de 3,3 V (solo ADC y pull-ups de I2C y de sondas)
    ("U2", "Regulator_Linear:AP2112K-3.3", "AP2112K-3.3", SOT + ":SOT-23-5", 165.1, 177.8,
     {1: "+5V", 3: "+5V", 2: "GND", 5: "+3.3V"}),
    ("C9", "Device:C", "1uF", "Capacitor_SMD:C_0805_2012Metric", 190.5, 177.8, {1: "+5V", 2: "GND"}),
    ("C10", "Device:C", "1uF", "Capacitor_SMD:C_0805_2012Metric", 215.9, 177.8, {1: "+3.3V", 2: "GND"}),
    # buzzer activo de 5 V manejado desde IO8 de la pantalla (huella provisional de 9 x 9 mm)
    ("BZ1", "Device:Buzzer", "activo 5V 9x9", "Buzzer_Beeper:Buzzer_Murata_PKMCS0909E", 25.4, 241.3, {1: "+5V", 2: "BZ_N"}),
    ("Q1", "Transistor_BJT:MMBT2222A", "MMBT2222A", SOT + ":SOT-23", 63.5, 241.3, {1: "BZ_B", 2: "GND", 3: "BZ_N"}),
    ("R7", "Device:R", "1k", "Resistor_SMD:R_0805_2012Metric", 101.6, 241.3, {1: "IO8", 2: "BZ_B"}),
    ("R8", "Device:R", "100k", "Resistor_SMD:R_0805_2012Metric", 139.7, 241.3, {1: "BZ_B", 2: "GND"}),
    # enlace con la pantalla: 3V3 por un puente de 0 ohm sin montar (decidir en el banco), 5 V por el conector de batería
    ("R9", "Device:R", "0R (no montar)", "Resistor_SMD:R_0805_2012Metric", 177.8, 241.3, {1: "+3.3V", 2: "DISP_3V3"}),
    ("J7", "Connector_Generic:Conn_01x04", "Enlace_pantalla", CON_DATOS, 215.9, 241.3,
     {1: "GND", 2: "DISP_3V3", 3: "I2C_SDA", 4: "I2C_SCL"}),
    ("J8", "Connector_Generic:Conn_01x02", "Bateria_pantalla_5V", CON_BATERIA, 254.0, 241.3, {1: "GND", 2: "+5V"}),
    ("TP1", "Connector:TestPoint", "IO8", "TestPoint:TestPoint_Pad_D1.5mm", 292.1, 241.3, {1: "IO8"}),
    ("TP2", "Connector:TestPoint", "+5V", "TestPoint:TestPoint_Pad_D1.5mm", 304.8, 241.3, {1: "+5V"}),
    ("TP3", "Connector:TestPoint", "+3V3", "TestPoint:TestPoint_Pad_D1.5mm", 317.5, 241.3, {1: "+3.3V"}),
    # ADC y entradas analógicas
    ("U3", "Analog_ADC:ADS1115IDGS", "ADS1115IDGS", "Package_SO:MSOP-10_3x3mm_P0.5mm", 340.0, 50.8,
     {1: "GND", 3: "GND", 4: "AD1", 5: "AD2", 6: "AD3", 7: "AD4", 8: "+3.3V", 9: "I2C_SDA", 10: "I2C_SCL"}),
    ("R10", "Device:R", "4.7k", "Resistor_SMD:R_0805_2012Metric", 380.0, 50.8, {1: "+3.3V", 2: "I2C_SDA"}),
    ("R11", "Device:R", "4.7k", "Resistor_SMD:R_0805_2012Metric", 400.0, 50.8, {1: "+3.3V", 2: "I2C_SCL"}),
    ("C11", "Device:C", "100nF", "Capacitor_SMD:C_0805_2012Metric", 330.0, 76.2, {1: "+3.3V", 2: "GND"}),
    # zener que absorbe en el riel de 3,3 V la corriente de los diodos de fijación de las entradas
    ("D3", "Device:D_Zener", "zener 3.9V", "Diode_SMD:D_SOD-123", 355.0, 76.2, {1: "+3.3V", 2: "GND"}),
]
for k in range(1, 5):   # un canal: tornillo Ak, Rup THT a 3,3 V, Rs en serie, C de filtro y fijación BAT54S
    x = 305.0 + 25.0 * k
    PARTES += [
        (f"R{11 + k}", "Device:R", "10k (cambiar)", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", x, 114.3,
         {1: "+3.3V", 2: f"A{k}"}),
        (f"R{15 + k}", "Device:R", "10k", "Resistor_SMD:R_0805_2012Metric", x, 150.0, {1: f"A{k}", 2: f"AD{k}"}),
        (f"C{11 + k}", "Device:C", "100nF", "Capacitor_SMD:C_0805_2012Metric", x, 178.0, {1: f"AD{k}", 2: "GND"}),
        (f"D{3 + k}", "Diode:BAT54S", "BAT54S", SOT + ":SOT-23", x, 210.0, {1: "GND", 2: "+3.3V", 3: f"AD{k}"}),
        (f"J{2 + k}", "Connector:Screw_Terminal_01x01", f"tornillo M3 A{k}", TORN, x, 255.0, {1: f"A{k}"}),
    ]


def _snap(v):
    """Ajusta a la cuadrícula de 2,54 mm del esquemático (si no, los cables quedan fuera de rejilla)."""
    return round(round(v / 2.54) * 2.54, 3)


PARTES = [(r, s_, v, f, _snap(x), _snap(y), m) for (r, s_, v, f, x, y, m) in PARTES]
NC = {"U2": [4], "U1": [6], "U3": [2]}
FLAGS = [("VIN_D", 190.5, 76.2, True), ("+5V", 127.0, 139.7, True), ("GND", 76.2, 76.2, False)]
STOCK = [("Connector_Generic", "Conn_01x02"), ("Connector_Generic", "Conn_01x04"), ("Connector", "TestPoint"),
         ("Diode", "BAT54S"), ("Device", "Buzzer"), ("Analog_ADC", "ADS1115IDGS")]


def crear_pcb(outdir, forzar=False):
    """PCB de 2 capas: contorno circular de 44 mm, 6 tornillos M3 en su rejilla y el resto de huellas aparcadas."""
    import pcbnew
    import replicar_celdas_pcb as R
    out = f"{outdir}/{PROJ}.kicad_pcb"
    if os.path.exists(out) and not forzar:
        print(f"{out} ya existe: no se sobrescribe (usa --forzar)")
        return
    sch = f"{outdir}/{PROJ}.kicad_sch"
    pin2net = R.read_pin2net(sch)
    b = pcbnew.CreateEmptyBoard()
    b.SetCopperLayerCount(2)
    nets = {}

    def get_net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(b, name)
            b.Add(n)
            nets[name] = n
        return nets[name]

    mm = pcbnew.FromMM
    # aparcadas a la derecha del contorno (el contorno ocupa x 80..120)
    x0, y0, x, y, rowh, ancho = CX + 40.0, 40.0, CX + 40.0, 40.0, 0.0, 150.0
    for ref, val, fpid, suid, extra in sorted(R.read_root_parts(sch), key=lambda q: q[0]):
        fp = R.load_footprint(fpid)
        fp.SetReference(ref)
        fp.SetValue(val)
        for f in fp.GetFields():
            if f.GetName() in extra:
                f.SetText(extra[f.GetName()])
        fp.SetExcludedFromBOM(not extra["in_bom"])
        fp.SetPath(pcbnew.KIID_PATH("/%s/%s" % (ROOT, suid)))
        for p in fp.Pads():
            k = (ref, p.GetNumber())
            p.SetNet(get_net(pin2net[k]) if k in pin2net else get_net(""))
        if ref in TORNILLOS:                     # los 6 tornillos van ya en su sitio
            tx, ty = TORNILLOS[ref]
            fp.SetPosition(pcbnew.VECTOR2I(mm(tx), mm(ty)))
            b.Add(fp)
            continue
        r = fp.GetBoundingBox(False)
        w, h = pcbnew.ToMM(r.GetWidth()), pcbnew.ToMM(r.GetHeight())
        if x > x0 and x + w > x0 + ancho:
            x, y, rowh = x0, y + rowh + 6.0, 0.0
        fp.Move(pcbnew.VECTOR2I(mm(x - pcbnew.ToMM(r.GetX())), mm(y - pcbnew.ToMM(r.GetY()))))
        x, rowh = x + w + 6.0, max(rowh, h)
        b.Add(fp)
    c = pcbnew.PCB_SHAPE(b)
    c.SetShape(pcbnew.SHAPE_T_CIRCLE)
    c.SetLayer(pcbnew.Edge_Cuts)
    c.SetCenter(pcbnew.VECTOR2I(mm(CX), mm(CY)))
    c.SetEnd(pcbnew.VECTOR2I(mm(CX + RADIO), mm(CY)))
    c.SetWidth(mm(0.1))
    b.Add(c)
    b.Save(out)
    print(f"{out}: {len(b.GetFootprints())} huellas, 2 capas, contorno circular de {2 * RADIO:.0f} mm, sin pistas ni planos")


def clases_de_red(pro_path):
    """Clases de red del reloj (el .kicad_pro se copia de la celda, cuyos patrones no casan con estas redes)."""
    pro = json.load(open(pro_path))
    red = pro["net_settings"]
    clases = {c["name"]: c for c in red["classes"]}
    clases["Conmutacion"]["track_width"] = 1.0
    clases["Entrada_Logica"]["clearance"] = 0.5
    red["netclass_patterns"] = [{"netclass": c, "pattern": p} for c, p in (
        ("Entrada_Logica", "/VIN_BORNE"), ("Entrada_Logica", "/VIN_F"), ("Entrada_Logica", "/VIN_D"),
        ("Conmutacion", "/SW"), ("Potencia_5V_3V3", "/+5V"), ("Potencia_5V_3V3", "+3.3V"))]
    json.dump(pro, open(pro_path, "w"), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    outdir = args[0] if args else f"{g.REPO}/{PROJ}"
    # el motor de esquemático de generar_modulo_poder lee estas globales al ejecutarse
    M.PROJ, M.ROOT, M.PARTES, M.NC, M.FLAGS, M.STOCK = PROJ, ROOT, PARTES, NC, FLAGS, STOCK
    M.build(outdir)
    clases_de_red(f"{outdir}/{PROJ}.kicad_pro")
    # el ADS1115 (MSOP-10, paso 0,5 mm) deja 0,15 mm entre pads, menos que los 0,2 mm de la clase por defecto;
    # JLCPCB admite 0,127 mm, así que se acepta 0,15 mm entre pads
    # no se sobrescribe un .kicad_dru existente: puede tener reglas añadidas a mano (zonas)
    if "--forzar" in sys.argv or not os.path.exists(f"{outdir}/{PROJ}.kicad_dru"):
        open(f"{outdir}/{PROJ}.kicad_dru", "w").write(
            '(version 1)\n(rule "pads_paso_fino"\n\t(constraint clearance (min 0.15mm))\n'
            '\t(condition "A.Type == \'Pad\' && B.Type == \'Pad\'"))\n')
    crear_pcb(outdir, "--forzar" in sys.argv)
