#!/usr/bin/env python3
"""Genera los archivos de fabricación y montaje de `reloj-carro` para PCBWay.

Uso:  python3 herramientas/exportar_pcbway_reloj_carro.py [carpeta_de_salida]

No modifica el proyecto: trabaja sobre una copia temporal, rellena las zonas con `kicad-cli` (que carga el
`.kicad_dru`, a diferencia de pcbnew por script), comprueba que el DRC sin y con relleno coincide y exporta de
esa copia: gerbers de 2 capas y taladros (zip), BOM y posiciones (CSV). La carpeta de salida debe ser nueva
(por defecto reloj-carro/fabricacion/pcbway-AAAA-MM-DD, ignorada por git).

Solo entran en la BOM y en las posiciones los componentes SMD que se montan: no los THT (`R12`–`R15`, los
tornillos y `TP1` se sueldan o no se montan) ni los marcados "excluir del BOM" (fiduciales) ni los DNP.
"""
import collections
import csv
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pcbnew

REPO = Path(__file__).resolve().parent.parent
PROYECTO = REPO / "reloj-carro"
CAPAS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"

# (valor, huella) -> (fabricante, referencia, descripción, encapsulado, verificación)
# "hoja" = comprobado en la hoja de datos; "listado" = comprobado en un listado de distribuidor;
# "por verificar" = referencia habitual o citada en la documentación sin comprobar.
R = "R_0805_2012Metric"
C = "C_0805_2012Metric"


def _r(codigo, texto):
    ver = "listado (LCSC C84376)" if codigo == "10K" else "por verificar (misma serie que el de 10k)"
    return ("Yageo", f"RC0805FR-07{codigo}L", f"Resistor {texto} 1% 1/8W", "0805", ver)


PIEZAS = {
    ("1M", R): _r("1M", "1M"),
    ("4.7k", R): _r("4K7", "4.7k"),
    ("10k", R): _r("10K", "10k"),
    ("300k", R): _r("300K", "300k"),
    ("301k", R): _r("301K", "301k"),
    ("95.3k", R): _r("95K3", "95.3k"),
    ("31.6k", R): _r("31K6", "31.6k"),
    ("390k", R): _r("390K", "390k"),
    ("100nF X7R 50V", C): ("Yageo", "CC0805KRX7R9BB104", "MLCC 100nF 50V X7R 10%", "0805",
                           "listado (LCSC C49678, pieza básica de JLCPCB)"),
    ("1uF X7R 16V", C): ("Samsung", "CL21B105KOFNNNE", "MLCC 1uF 16V X7R 10%", "0805", "listado"),
    ("1uF 100V X7R", C): ("Murata", "GRM21BR72A105KA01L", "MLCC 1uF 100V X7R 10%", "0805",
                          "por verificar (sin listado; el Murata GRM21BC72A105KE01L, 1 uF 100 V 0805, "
                          "figura como X7S, no X7R)"),
    ("2.2nF 50V X7R", C): ("Samsung", "CL21B222KBANNNC", "MLCC 2.2nF 50V X7R 10%", "0805", "listado"),
    ("1nF X7R 50V", C): ("Samsung", "CL21B102KBANNNC", "MLCC 1nF 50V X7R 10%", "0805", "listado"),
    ("82pF C0G", C): ("Samsung", "CL21C820JBANNNC", "MLCC 82pF 50V C0G 5%", "0805",
                      "por verificar (sin listado; tensión sin confirmar)"),
    ("22uF 16V X7R", "C_1206_3216Metric"): ("Murata", "GRM31CZ71C226ME15L", "MLCC 22uF 16V X7R 20%", "1206",
                                            "listado (ojo al DC-bias, D-24)"),
    ("2.2uF 100V X7R", "C_1210_3225Metric"): ("Murata", "GRM32ER72A225KA35L", "MLCC 2.2uF 100V X7R 10%", "1210",
                                              "listado (algunas fuentes lo marcan NRND)"),
    ("22uF 63V", "CP_Elec_6.3x7.7"): ("Panasonic", "EEE-FK1J220XP", "Alum. electrolytic 22uF 63V 105C",
                                      "SMD 6.3x7.7", "listado (2000 h a 105 C)"),
    ("220uF 63V", "CP_Elec_12.5x13.5"): ("Panasonic", "EEE-FK1J221AQ", "Alum. electrolytic 220uF 63V 105C",
                                         "SMD 12.5x13.5", "listado (5000 h a 105 C)"),
    ("B260A-13-F", "D_SMA"): ("Diodes Inc.", "B260A-13-F", "Schottky 60V 2A", "SMA (DO-214AC)",
                               "listado; sustituye al SS26 de Vishay, que es SMB y no cabe en la huella D_SMA"),
    ("SMAJ33A", "D_SMA"): ("Littelfuse", "SMAJ33A", "TVS unidirectional 33V 400W", "SMA",
                           "listado (página de Littelfuse)"),
    ("BZT52C3V9", "D_SOD-123"): ("Diodes Inc.", "BZT52C3V9-7-F", "Zener 3.9V 500mW", "SOD-123", "listado"),
    ("BAT54S", "SOT-23"): ("Nexperia", "BAT54S,215", "Dual Schottky in series 30V 200mA", "SOT-23", "listado"),
    ("2A lento 63V", "Fuse_1206_3216Metric"): ("Littelfuse", "0468002.NR", "Fuse 2A 63V time-lag 1206", "1206",
                                               "por verificar (I²t, ver pruebas-banco #2)"),
    ("22uH 1.9A", "L_Changjiang_FNR5040S"): ("Sunlord", "SWPA5040S220MT", "Power inductor 22uH Isat 1.6A",
                                             "5.0x5.0x4.0mm", "hoja"),
    ("Enlace_pantalla", "JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical"):
        ("JST", "BM04B-SRSS-TB(LF)(SN)", "Header SH 4 pos 1.00mm vertical SMD", "SMD",
                "listado (LCSC C160390; entrada superior, como la huella vertical)"),
    ("Salida_5V_USB-C", "Molex_PicoBlade_53398-0271_1x02-1MP_P1.25mm_Vertical"):
        ("Molex", "53398-0271", "PicoBlade header 2 pos 1.25mm vertical SMD", "SMD",
                "listado (los distribuidores describen la orientación de forma distinta: cotejar el plano)"),
    ("PKLCS1212E4001-R1", "Buzzer_Murata_PKLCS1212E"): ("Murata", "PKLCS1212E4001-R1", "Piezo sounder 12x12x3mm",
                                                         "SMD 12x12", "hoja"),
    ("LM5164DDA", "LM5164DDA_DDA0008B"): ("Texas Instruments", "LM5164DDAR", "100V 1A buck converter", "HSOIC-8 EP",
                                          "listado (página de TI)"),
    ("AP2112K-3.3", "SOT-23-5"): ("Diodes Inc.", "AP2112K-3.3TRG1", "LDO 3.3V 600mA", "SOT-23-5", "listado"),
    ("ADS1115IDGS", "MSOP-10_3x3mm_P0.5mm"): ("Texas Instruments", "ADS1115IDGSR", "16-bit 4-ch I2C ADC", "VSSOP-10",
                                              "listado (JLCPCB C37593, pieza extendida)"),
}


def cli(*args, check=True):
    return subprocess.run(["kicad-cli", *args], check=check, capture_output=True, text=True)


def drc(pcb, informe, refill):
    args = ["pcb", "drc", "--schematic-parity", "--severity-all", "--format", "report", "-o", str(informe)]
    if refill:
        args += ["--refill-zones", "--save-board"]
    cli(*args, str(pcb), check=False)
    texto = informe.read_text()
    return texto, int(re.search(r"Found (\d+) DRC violations", texto).group(1)), \
        int(re.search(r"Found (\d+) unconnected pads", texto).group(1)), \
        int(re.search(r"Found (\d+) Footprint errors", texto).group(1))


def main():
    hoy = datetime.date.today().isoformat()
    sal = Path(sys.argv[1]) if len(sys.argv) > 1 else PROYECTO / "fabricacion" / f"pcbway-{hoy}"
    if sal.exists():
        sys.exit(f"{sal} ya existe: indica una carpeta nueva")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "libs").symlink_to(REPO / "libs")
        trabajo = tmp / "reloj-carro"
        trabajo.mkdir()
        for nombre in ("kicad_pro", "kicad_dru", "kicad_sch", "kicad_pcb"):
            shutil.copy(PROYECTO / f"reloj-carro.{nombre}", trabajo / f"reloj-carro.{nombre}")
        for nombre in ("fp-lib-table", "sym-lib-table"):
            shutil.copy(PROYECTO / nombre, trabajo / nombre)
        pcb = trabajo / "reloj-carro.kicad_pcb"

        # 1. DRC sin relleno y con relleno (kicad-cli carga el .kicad_dru); deben coincidir
        _, v_sin, u_sin, p_sin = drc(pcb, tmp / "drc_sin.txt", refill=False)
        texto, v_con, u_con, p_con = drc(pcb, tmp / "drc_con.txt", refill=True)  # guarda el relleno en la copia
        _, v_con2, _, _ = drc(pcb, tmp / "drc_con2.txt", refill=False)
        if (v_con, u_con, p_con) != (v_con2, u_con, p_con) or u_con or p_con:
            sys.exit(f"DRC no limpio tras el relleno: {v_con} violaciones, {u_con} abiertas, {p_con} de paridad")
        otras = [m for m in re.findall(r"^\[(\w+)\]", texto, re.M) if m != "courtyards_overlap"]
        if otras:
            sys.exit(f"Hay violaciones que no son solapes de contorno aceptados: {sorted(set(otras))}")

        # 2. componentes SMD que se montan
        board = pcbnew.LoadBoard(str(pcb))
        grupos = collections.defaultdict(list)
        for f in board.GetFootprints():
            a = f.GetAttributes()
            if f.IsDNP() or a & pcbnew.FP_EXCLUDE_FROM_BOM or not a & pcbnew.FP_SMD:
                continue
            grupos[(f.GetValue(), str(f.GetFPID().GetLibItemName()))].append(f.GetReference())
        faltan = sorted(k for k in grupos if k not in PIEZAS)
        if faltan:
            sys.exit(f"Sin referencia de fabricante: {faltan}")

        # 3. gerbers y taladros
        gerb = sal / "gerbers"
        gerb.mkdir(parents=True)
        cli("pcb", "export", "gerbers", "--check-zones", "--subtract-soldermask", "-l", CAPAS, "-o", f"{gerb}/",
            str(pcb))
        cli("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th",
            "--generate-map", "--map-format", "gerberx2", "-o", f"{gerb}/", str(pcb))
        # el taladro no pasante (NPTH) sale vacío en esta placa (los tornillos son PTH): se quita para no confundir
        npth = gerb / "reloj-carro-NPTH.drl"
        if npth.exists() and not any(l.startswith("X") for l in npth.read_text().splitlines()):
            npth.unlink()
            (gerb / "reloj-carro-NPTH-drl_map.gbr").unlink(missing_ok=True)
        with zipfile.ZipFile(sal / "reloj-carro-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for a in sorted(gerb.iterdir()):
                z.write(a, a.name)

        def orden(ref):
            pref = ref.rstrip("0123456789")
            return pref, int(ref[len(pref):] or 0)

        filas = sorted(grupos.items(), key=lambda kv: orden(min(kv[1], key=orden)))
        with open(sal / "reloj-carro-BOM.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["Line#", "Quantity", "Reference Designator", "Manufacturers Name",
                        "Manufacturers Part Number", "Part Description", "Package", "Type"])
            for i, (clave, refs) in enumerate(filas, 1):
                fab, ref, desc, enc, _ = PIEZAS[clave]
                w.writerow([i, len(refs), ",".join(sorted(refs, key=orden)), fab, ref, desc, enc, "Surface mount"])
        with open(sal / "reloj-carro-referencias.md", "w") as fh:
            fh.write(f"# Referencias propuestas, reloj-carro ({hoy})\n\n"
                     "| Referencias | Valor | Cant. | Fabricante | Referencia | Verificación |\n|---|---|---|---|---|---|\n")
            for clave, refs in filas:
                fab, ref, _, _, ver = PIEZAS[clave]
                fh.write(f"| {', '.join(sorted(refs, key=orden))} | {clave[0]} | {len(refs)} | {fab} | `{ref}` "
                         f"| {ver} |\n")

        crudo = sal / "pos-kicad.csv"
        cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--smd-only",
            "--exclude-dnp", "-o", str(crudo), str(pcb))
        with open(crudo, newline="") as fh:
            pos = list(csv.DictReader(fh))
        crudo.unlink()
        en_bom = {r for refs in grupos.values() for r in refs}
        pos = [p for p in pos if p["Ref"] in en_bom]
        with open(sal / "reloj-carro-posiciones.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["Designator", "Value", "Package", "Mid X (mm)", "Mid Y (mm)", "Rotation", "Layer"])
            for p in sorted(pos, key=lambda p: orden(p["Ref"])):
                w.writerow([p["Ref"], p["Val"], p["Package"], p["PosX"], p["PosY"], p["Rot"],
                            {"top": "Top", "bottom": "Bottom"}[p["Side"]]])
        if en_bom != {p["Ref"] for p in pos}:
            sys.exit("BOM y posiciones no coinciden")
        caras = collections.Counter(p["Side"] for p in pos)
        print(f"{sal}\nDRC: {v_con} violaciones (solo solapes de contorno), 0 abiertas, 0 de paridad; "
              f"sin y con relleno coinciden\n{len(grupos)} líneas de BOM, {len(en_bom)} componentes SMD "
              f"({caras['top']} arriba, {caras['bottom']} abajo)")


if __name__ == "__main__":
    main()
