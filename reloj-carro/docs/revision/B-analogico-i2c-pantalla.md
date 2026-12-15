# Revisión B — entradas analógicas, ADS1115, I²C y enlace con la pantalla

Revisión previa a fabricación del `reloj-carro` (rama `separate-boards`, 15 dic 2026). Solo lectura: se trabajó con copias en el scratchpad. Se usó el estado **actual** del esquemático (`reloj-carro.kicad_sch`, 10 dic) y del PCB (`reloj-carro.kicad_pcb`, con los cambios sin commit del 15 dic).

Convenciones: **HECHO** = comprobado en el netlist, en el PCB o en una hoja de datos (se cita). **INFERENCIA** = cálculo o criterio propio. **POR VERIFICAR** = no confirmado.

Fuentes usadas:
- TI ADS1115, SBAS444E (dic 2024): tablas 5.1, 5.3, 5.5, 5.6, 6-1 y 7-1, y secciones 7.3.1–7.3.4, 9.1.3–9.1.5, 10.1 y 10.2.
- onsemi BAT54L (BAT54LT1/D rev 18). Es la versión de un solo diodo; el BAT54S de Nexperia no se pudo descargar (error 403). Los valores de VF e IR son los mismos de toda la familia BAT54, pero aplicarlos al BAT54S queda **POR VERIFICAR**.
- Diodes Inc. BZT52C2V0–C51 (ds18004).
- Diodes Inc. AP2112.
- Espressif ESP32-C3 Series Datasheet v2.5: tablas 2-2, 3-1 a 3-4, 5-1 y 5-4.
- [ESP-IDF I2C ESP32-C3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/i2c.html).
- Hoja de producto Murata PKLCS1212E4001-R1 (copia de 2020).
- Pinout de la pantalla: [espboards.dev](https://www.espboards.dev/esp32/cyd-esp32-2424s012/), [rzeldent/platformio-espressif32-sunton](https://github.com/rzeldent/platformio-espressif32-sunton/blob/main/esp32-2424S012C.json) y [desmontaje de CircuitDigest](https://circuitdigest.com/review/inside-the-esp32-2424s012c-development-board-teardown).

Archivos de trabajo, fuera del repo: `/tmp/claude-1000/s/511708350061/scratchpad/revB/` (netlist `n.net`, `erc.txt`, `drc2.txt`, cálculos en `calc/calc.py` y `calc/out.md`).

---

## 1. Resumen ejecutivo

**Veredicto: el circuito funciona y se puede fabricar, con condiciones.** El cableado del ADS1115 es correcto pin a pin. La conectividad del PCB es completa en todas las redes analógicas e I²C. El pin 2 (3V3) de `J7` **no está conectado a nada en el PCB**, así que no hay dos fuentes de 3,3 V unidas.

Sí hay problemas que conviene resolver o decidir antes de pedir las placas:

1. **Las sondas de coche de baja resistencia no se miden bien con `Rup` = 10 kΩ.** Se trata del NTC de agua (≈ 190 Ω a 100 °C) y del sensor de presión VDO (10–184 Ω). La señal queda en decenas de mV, y la fuga de los BAT54S a 70–85 °C, que circula por `Rs`, produce errores de 5–18 °C o de hasta 3,5 bar. Para esas sondas hace falta una `Rup` de 0,47–2,2 kΩ. Pero con una `Rup` baja, un cable en corto a la batería mete decenas de mA en el riel de 3,3 V.
2. **Cualquier sobretensión en un borne sube el riel de 3,3 V**, porque el AP2112K no absorbe corriente. Con eso se desplazan las lecturas de los cuatro canales, y el riel alto llega a los GPIO del ESP32 a través de los pull-ups I²C. Con 12 V en un solo canal (≈ 1,5 mA) el riel ya sube hasta el codo del zener (≈ 3,5–3,9 V). Una carga fija de ≈ 1 kΩ en el riel lo evita casi gratis.
3. **El ESP32-C3 tiene un solo controlador I²C** y el táctil ya lo usa en GPIO4/5. El ADS1115 en GPIO20/21 obliga a usar I²C por software, o a conmutar los pines, en el firmware. No requiere cambio de placa, pero hay que decidirlo ya.
4. **La exactitud absoluta está limitada por el AP2112K (±1,5 %)**, porque la medida no es ratiométrica: ≈ ±0,7 °C en una NTC de 10 kΩ a 25 °C y hasta ±3 °C en los extremos. Se corrige calibrando un punto, o dejando un canal con `Rup` y sin sonda como monitor de la excitación.
5. **Tensiones mayores de 3,3 V:** la placa actual puede medirlas sin rediseño montando una resistencia en el lugar del condensador de 100 nF (`C12`–`C15`) y subiendo `Rs`. Para la revisión siguiente conviene una huella `Rdn` propia.

---

## 2. Tabla de hallazgos

| ID | Sev. | Hallazgo | Evidencia | Recomendación |
|---|---|---|---|---|
| B-01 | **ALTO** | **`Rup` = 10 kΩ no sirve para las sondas automotrices de baja resistencia** (NTC de agua, presión VDO). La señal es pequeña y la fuga de los clamps domina | Tabla §3.3: con `Rup` 10k, NTC de agua a 100 °C da V_AD = 62 mV y 1,5 mV/°C. Una fuga de 2 µA × (10k + 0,19k) = 20 mV equivale a **−11 °C** (−18 °C a 120 °C). En presión VDO, 0–10 bar = 3–60 mV, y la misma fuga da **+3,5 bar**. Fuga BAT54: 2 µA máx a 25 V y 25 °C, y crece con la temperatura (onsemi, fig. 3) | Elegir `Rup` por sonda: ≈ 1–2,2 kΩ para el NTC de agua y 220–470 Ω para la presión VDO, con la potencia de la tabla de B-03. Mantener 10k solo para NTC de 10 kΩ |
| B-02 | **ALTO** | **Una sobretensión en un borne sube el riel de +3,3 V y falsea los 4 canales.** El AP2112K no puede absorber corriente | Netlist: `R12`–`R15` (pin 1) y `D4`–`D7` pin 2 (K) a `+3.3V`. Inyección por canal (cálculo §3.5): 12 V → 1,5 mA y 32 V → 5,5 mA; 4 canales a 32 V → 22 mA. Carga propia del riel ≈ 0,2 mA (ADS1115, 150–200 µA según la tabla 5.5) más los pull-ups de las sondas. El riel sube hasta que el zener `D3` conduce: 3,7–4,1 V a 5 mA (BZT52C3V9) y ≈ 4,1–5 V a 22 mA (ZZT ≤ 90 Ω; INFERENCIA). Las lecturas de los demás canales suben ≈ 10–40 % | Añadir una carga fija en +3,3 V (huella 0805): **1 kΩ** (3,3 mA, 11 mW, ≈ 6 mW más en el LDO) mantiene el riel regulado con hasta 2 canales en 12 V; 150 Ω cubre el peor caso de 22 mA. En firmware, marcar como "abierto o en corto a batería" todo canal que lea ≥ 0,97·3,3 V e invalidar los demás mientras dure |
| B-03 | **ALTO** (si se baja `Rup`) | **Una `Rup` baja hace peligrosa la falla "sensor en corto a batería"** | §3.5: `Rup` 1k a 32 V → 27,7 mA y **0,77 W** en `Rup` (122 mA con 4 canales); 470 Ω → 59 mA y 1,6 W. El zener SOD-123 está especificado a 500 mW con TL = 75 °C y 370 mW con TA = 25 °C (ds18004). Con 4 × 30 mA × 4,5 V ≈ 0,55 W se supera | Si se usan `Rup` < 4,7k: (a) en coche de 12 V, `Rup` ≥ 1k de ≥ 1 W; (b) en camión de 24 V, en serie con `Rup` un Schottky de bloqueo (ánodo al riel), aceptando su VF dependiente de la temperatura, o alimentar los pull-ups desde una referencia shunt (TLV431) separada del VDD del ADC. Ver §4 |
| B-04 | **MEDIO** | **El ESP32-C3 tiene 1 solo controlador I²C** y el táctil CST816 ya está en GPIO4/5. El ADS1115 va en GPIO20/21 | ESP-IDF: "ESP32-C3 has 1 I2C controller(s)". Pines del táctil: SDA = 4 y SCL = 5 (rzeldent; espboards: GPIO4/5 "not free"). Netlist: `J7`.3 `/I2C_SDA` → `U3`.9 y `J7`.4 `/I2C_SCL` → `U3`.10 | Firmware: I²C por software (bit-bang) para el ADS1115, que basta a 100 kHz, o reconfigurar el puerto entre transacciones. Verificar en el banco antes de cerrar el diseño. Avisar al cliente |
| B-05 | **MEDIO** | **Medida no ratiométrica: el riel del AP2112K (±1,5 %, ±100 ppm/°C típ.) entra directo en la medida** | AP2112: "output accuracy of ±1.5%" y (ΔVOUT/VOUT)/ΔT ±100 ppm/°C típ. El ADS1115 usa referencia interna y no admite externa (§7.3.4). Error en NTC 10k: −20 °C → ±3,0 °C, 25 °C → ±0,67 °C, 100 °C → ±0,56 °C (§3.3) | Calibrar un punto por placa (medir `TP3` o una resistencia patrón y guardar el factor en NVS). Si el cliente usa ≤ 3 sondas, dejar el 4.º canal con `Rup` y sin sonda: lee directamente V_exc (monitor ratiométrico) |
| B-06 | **MEDIO** | **Error por la impedancia de entrada del ADS1115 con `Rs` 10k** | Tabla 5.5: ZCM = 6 MΩ y ZDIFF = 15 MΩ (±4,096 V); 6 / 4,9 MΩ (±2,048); 100 MΩ / 710 kΩ (±0,256/0,512). El ejemplo de TI pide "Limit the filter resistor values to below 1kΩ" (§9.2.2). Cálculo §3.2: con 0–3 V directos, 1,2 mV a 1 V y 5,8 mV a 3 V (0,19 %); en ±0,256 V con 60 mV, ≈ 0,9 mV (1,5 %) | Aceptable para temperatura. Para señales pequeñas (presión) bajar `Rs` a 1–2,2 kΩ solo si se acepta más corriente de falla, o mejor subir la señal con `Rup` baja (B-01) y usar PGA ≥ ±1,024 V |
| B-07 | **MEDIO** | **Fuga de los BAT54S a temperatura alta** | onsemi BAT54L: IR ≤ 2 µA a 25 V y 25 °C (típ. 0,2 µA). La fig. 3 sube unas 1–2 décadas a 85 °C. A ≈ 3 V se estima 0,05 µA (25 °C) y ≈ 1–2 µA (70–85 °C) (**POR VERIFICAR**). El error es I × (`Rs` + `Rup`‖R): con NTC 10k a 25 °C y 85 °C, −0,8 °C; a 120 °C, −6 °C | Reduce la necesidad de `Rs` grande en canales de sonda de baja R (B-01). Para mejorar sin rediseño: elegir un Schottky de baja fuga. Medir la fuga real de la placa en horno (canal con R conocida de 25 a 85 °C) |
| B-08 | **MEDIO** | **Referencia de masa de las sondas de un solo hilo** (VDO, NTC de agua a bloque motor). La medida es single-ended contra la masa de `J2`. La diferencia de masa motor–chasis va completa a la lectura | INFERENCIA: 50 mV de offset de masa (típico con carga o arranque, **POR VERIFICAR** en el vehículo) dan, con `Rup` 1k y NTC de agua a 100 °C (11,2 mV/°C), **≈ 4,5 °C**. Con `Rup` 10k (1,54 mV/°C), **≈ 32 °C** | Llevar `J2` (GND) a la culata o junto al sensor, o usar sondas de 2 hilos con el retorno a nuestra masa. Documentarlo en la instalación |
| B-09 | **MEDIO** | **Riel de 3,3 V alto → pines del ESP32 por encima de su máximo** | ESP32-C3 tabla 5-4: VIH máx = VDD + 0,3 V = 3,6 V. Con el riel en 4,1–5 V (B-02), `R10`/`R11` 4,7k inyectan (4,6 − 3,3 − 0,6)/4,7k ≈ 0,15–0,3 mA por pin. Espressif no da un límite de inyección (**POR VERIFICAR**) | Lo resuelve B-02 (carga fija). Opcional: 100–220 Ω en serie en SDA/SCL junto a `J7` (requiere huellas) |
| B-10 | **MEDIO** | **`C10`/`C11` intercambiados** (pendiente P18, sigue sin hacerse). El AP2112K tiene solo 100 nF cerca y el ADS1115 un 1 µF a 4,9 mm, pero no el 0,1 µF junto al pin | PCB: `U2`–`C11` (100 nF) = 3,1 mm, `U2`–`C10` (1 µF) = 22,6 mm, `U3`–`C10` = 4,9 mm, `U3`–`C11` = 29,6 mm. AP2112 nota 4: 1 µF X7R/X5R. ADS1115 §10.2: "at least a 0.1µF capacitor … as close to the power-supply pin … as possible" | Intercambiar sus posiciones (misma red). Ideal: 1 µF junto a `U2` y otro 100 nF a < 2 mm de `U3`.8 |
| B-11 | **MEDIO** | **Pistas analógicas junto a la conmutación y a la entrada** | DRC con relleno (`drc2.txt`): pad 1 de `J4` (`/A2`) a 0,20 mm de una pista `/SW` (B.Cu; regla de 0,25). Pista `/A1` a 0,375 mm del pad de `VIN_BORNE` (regla de 0,5; P22). `/A2` (F.Cu) cruza `/SW` (B.Cu) en (95,6; 97,2) y pasa sobre `L1`. `/AD4` queda a 1,6 mm de `/SW` | Separar `A1` de `VIN_BORNE` (un corto pondría la batería en el canal de forma permanente) y `J4`/`A2` de `SW`. El acoplamiento en sí es inocuo: el filtro de 106 Hz atenúa ≈ 71 dB a 396 kHz. El problema es la separación y la seguridad |
| B-12 | **BAJO** | **`R9` (0 Ω) no está marcado DNP en el esquemático** | `R9`: `dnp no`, `in_bom yes`, valor "0R (no montar)". No existe en el PCB (DRC: "Missing footprint R9"). `J7`.2 (`/DISP_3V3`) no tiene pistas en el PCB: es un pad aislado | Borrar `R9` y la red `DISP_3V3` del esquemático, con una marca de no conexión en `J7`.2. Así se limpian también la paridad y el BOM (evita que el ensamblador lo coloque o reclame) |
| B-13 | **BAJO** | **Arranque del ESP32: log de la ROM por GPIO21 (SDA)** y pico de 5 ns en U0RXD (GPIO20 = SCL) | ESP32-C3 tabla 3-4: con el eFuse por defecto (0), la ROM imprime siempre por UART0, sea cual sea GPIO8. Tabla 2-2: U0RXD tiene un pico bajo de 5 ns. Con SCL en alto y SDA cambiando solo se generan START/STOP sin relojes, y el ADS1115 no puede reconocer su dirección (INFERENCIA) | Inofensivo. En firmware: consola por USB-CDC (`ARDUINO_USB_CDC_ON_BOOT=1` ya lo hace), sin consola UART0 en 20/21, recuperación de bus (9 pulsos de SCL) al iniciar, y 100 kHz |
| B-14 | **BAJO** | **Alimentación cruzada por los pull-ups I²C** cuando la pantalla está apagada y la placa encendida (o si el IP5306 corta la salida) | (3,3 − 0,6)/4,7k ≈ 0,57 mA por línea hacia el ESP32 sin alimentar. El ADS1115 no tiene diodo a VDD en SDA/SCL (máx. digital 5,5 V independiente de VDD, tabla 5.1). Al revés (USB conectado, placa apagada), GPIO21 en alto alimenta nuestro riel a ≈ 1,5–2 V a través de `R10` (INFERENCIA) | Aceptado antes (hallazgo 19 del recorrido). Probar en el banco que la pantalla arranca bien con la placa ya encendida. Depende de que el IP5306 arranque solo (ver revisión A) |
| B-15 | **BAJO** | **Piezo directo en GPIO8: picos de corriente y DC permanente** | Murata: SPL 84 dB típ. y 75 dB mín. a ±1,5 Vo-p, onda cuadrada de 4 kHz, 10 cm; entrada máx. ±12,5 Vo-p; operación de −20 a 70 °C. Capacitancia 19,5 nF (Farnell, **POR VERIFICAR**). Corriente media = C·V·f = 19,5 nF × 3,3 V × 4 kHz = 0,26 mA. El pico se limita por la impedancia del pin (≈ 15–35 Ω; ESP32-C3 IOH = 40 mA con drive 3) a decenas de mA durante < 1 µs | Funciona. Opcional: 100–220 Ω en serie (τ = 2–4 µs ≪ 125 µs, no baja el volumen) para recortar picos y EMI del cable suelto. En firmware, dejar GPIO8 en **bajo** en reposo: evita DC sobre el piezo (precaución habitual de Murata, **POR VERIFICAR**) |
| B-16 | **BAJO** | **GPIO8 es pin de arranque (strapping) con 19,5 nF a GND** | ESP32-C3 tabla 3-3: en SPI boot GPIO8 = "Any value"; en descarga debe valer 1. La pantalla tiene un pull-up de 10 k en IO8 (espboards: R14, más 0 Ω R3). τ = 10k × 19,5 nF = 0,2 ms y llega a 0,75·VDD en 0,27 ms. tH = 3 ms (tabla 3-2). El cliente ya probó que arranca | Sin cambios. Solo podría afectar al modo descarga si `CHIP_EN` subiera en < 0,3 ms (el RC del módulo es mayor; **POR VERIFICAR**) |
| B-17 | **BAJO** | **Clamps `D4`–`D7` a 25–29 mm del ADS1115**, junto a `U2`/`J8`. Las pistas `AD1`–`AD4` miden 37–51 mm | PCB: `U3`–`D4` = 25,1 mm y `U3`–`D7` = 28,8 mm. `C12`–`C15` están junto a `U3` (bien) | En DC no importa (detrás de `Rs`). Para ESD conviene acercarlos a `U3` en la próxima revisión |
| B-18 | **BAJO** | **ESD en los bornes:** el nodo `Ak` no tiene capacitancia ni TVS. Un pulso entra por `Rup` al riel y por `Rs` (0805) | INFERENCIA: 8 kV / 150 pF = 1,2 µC hacia ≈ 1,1 µF del riel → salto de ≈ 1 V. `Rs` 0805 de capa gruesa ve kV durante ns (resistencia a pulsos **POR VERIFICAR**) | Pendiente P27: valorar 1–10 nF 100 V en `Ak` o un TVS de VRWM ≥ 33 V por canal |
| B-19 | **BAJO** | **El zener `D3` no tiene número de parte** y su fuga a 3,3 V no se controla | Valor "zener 3.9V", huella SOD-123. BZT52C3V9: VZ 3,7–4,1 V a 5 mA, ZZK 600 Ω a 1 mA, IR 3 µA a 1 V. A 3,35 V un ejemplar del extremo bajo puede consumir 0,1–1 mA (**POR VERIFICAR**). No afecta a la medida (el LDO lo alimenta) | Fijar el MPN (p. ej. BZT52C3V9, 500 mW). Con la carga fija de B-02 el zener queda como respaldo |
| B-20 | **INFO** | **Pinout del ADS1115 correcto; aviso `lib_symbol_mismatch` sin efecto** | Netlist: `U3`.1 ADDR→GND (0x48, tabla 7-2), .2 ALERT/RDY sin conexión (permitido, §9.1.4), .3 GND, .4–.7 AIN0–3 ← `AD1`–`AD4`, .8 VDD ← +3.3V, .9 SDA, .10 SCL. Coincide con la tabla de pines de SBAS444E. A1→AIN0 … A4→AIN3 (`J3`…`J6`) | Ninguna. Opcional: actualizar el símbolo desde la biblioteca para quitar el aviso del ERC |
| B-21 | **INFO** | **Orientación de los BAT54S y del zener: correcta** | `Dk`.1 (A) → GND, .2 (K) → +3.3V, .3 (común) → `ADk`, conforme al BAT54S (pin 1 ánodo, 2 cátodo, 3 común). `D3`.1 (K) → +3.3V y .2 (A) → GND | — |
| B-22 | **INFO** | **I²C: niveles y tiempos con margen** | ADS1115: VIL ≤ 0,3·VDD y VIH ≥ 0,7·VDD; fSCL ≤ 400 kHz; tR ≤ 300 ns. ESP32-C3: VIH ≥ 0,75·VDD = 2,48 V, Cin = 2 pF. C_bus estimada en 20–50 pF → tR = 0,847·4,7k·50 pF ≈ 0,2 µs. Corriente de bajada 0,7 mA ≤ 3 mA | 400 kHz es posible; se recomiendan **100 kHz** por robustez en el vehículo |
| B-23 | **INFO** | **Filtro anti-alias y asentamiento correctos** | `Rs` 10k + 100 nF: fc = 1/(2π·(10k + `Rup`‖R)·100 nF) ≈ 106–160 Hz, ≈ −64 dB a fMOD = 250 kHz. Retroceso de carga por muestra: C_in ≈ 1/(250 kHz·6 MΩ) = 0,67 pF → 3,3 V·0,67 pF/100 nF = 22 µV < 1 LSB (125 µV). Cada canal tiene su condensador, así que no hay asentamiento al cambiar de canal | Cualquier tasa sirve. Usar 128 SPS o menos (ruido 125 µVRMS = 1 LSB en ±4,096 V, tabla 6-1) y promediar |
| B-24 | **INFO** | **Fuera de alcance pero visto:** `C16`.2 (GND) queda aislado del resto de la masa con las zonas rellenadas | Conectividad BFS con pcbnew: GND en 2 grupos, uno de ellos solo `C16`.2. El DRC marca 4 conexiones abiertas | Ver revisión A / P1b |
| B-25 | **INFO** | **Temperatura del piezo y de la pantalla** | Murata: operación de −20 a 70 °C y almacenamiento de −30 a 80 °C. Un salpicadero al sol puede superarlo | Avisar al cliente |

---

## 3. Cálculos detallados

### 3.1 Topología confirmada (HECHO, netlist)

```
+3.3V ─ Rup (R12..R15, THT 10k "cambiar") ─┬─ Ak (J3..J6, tornillo)
                                           └─ Rs (R16..R19, 10k 0805) ─┬─ ADk ─ AINx (U3)
                                                                       ├─ C12..C15 100 nF ─ GND
                                                                       └─ BAT54S D4..D7: GND ─|>─ ADk ─|>─ +3.3V
+3.3V ─ D3 (zener 3,9 V) ─ GND        sensor: Ak ─ R_sensor ─ GND (chasis)
```

V_AD = V_exc·R/(`Rup` + R), con V_exc = riel del AP2112K (3,3 V ±1,5 %). En reposo no circula corriente por `Rs`, salvo las de fuga y la entrada del ADC.

### 3.2 Error por la impedancia de entrada del ADS1115

Modelo (INFERENCIA a partir de la fig. 7-5; AINN = GND interno): I_in ≈ (V − 0,7)/ZCM + V/ZDIFF. Error = I_in·(`Rs` + `Rup`‖R).

- **±4,096 V** (6 MΩ / 15 MΩ), modo tensión (`Rup` sin montar, fuente ideal):
  - V = 1 V: I = 0,05 + 0,067 = 0,117 µA → 1,2 mV (0,12 %).
  - V = 3 V: I = 0,383 + 0,2 = 0,583 µA → **5,8 mV (0,19 %)**.
- **±0,256 V** (100 MΩ / 710 kΩ), V = 60 mV: I ≈ 0,085 µA → 0,86 mV (1,4 %).

Es casi un error de ganancia: se calibra si la impedancia de la fuente es fija. Si no lo es (NTC), cambia con R.

### 3.3 Tablas por sonda

Cálculo exacto de `calc.py`.

Columnas de error, en unidades de la magnitud medida:
- `Rup` +1 %.
- Riel +1,5 % (el firmware supone 3,30 V).
- Entrada del ADS (modelo §3.2).
- Fuga de los clamps hacia `ADk`: 0,05 µA a 25 °C y 2 µA a 85 °C (estimaciones **POR VERIFICAR**).

PGA: el menor rango que contiene la señal. LSB = FSR/2¹⁵ (tabla 7-1).

**NTC 10 kΩ, B = 3950, `Rup` 10k, PGA ±4,096 V (LSB 125 µV)**

| T (°C) | R (Ω) | V_AD (mV) | mV/°C | °C/LSB | `Rup` 1 % | riel 1,5 % | Zin | fuga 25 °C | fuga 85 °C |
|---|---|---|---|---|---|---|---|---|---|
| −20 | 105 385 | 3014 | −16,1 | 0,008 | −0,16 | −3,00 | +0,69 | −0,06 | −2,5 |
| 0 | 33 621 | 2544 | −30,9 | 0,004 | −0,19 | −1,25 | +0,27 | −0,03 | −1,2 |
| 25 | 10 000 | 1650 | −36,7 | 0,003 | −0,22 | −0,67 | +0,11 | −0,02 | −0,8 |
| 50 | 3 588 | 871 | −24,2 | 0,005 | −0,26 | −0,54 | +0,05 | −0,03 | −1,0 |
| 80 | 1 270 | 372 | −10,4 | 0,012 | −0,31 | −0,53 | −0,03 | −0,05 | −2,1 |
| 100 | 698 | 215 | −5,7 | 0,022 | −0,35 | −0,56 | −0,12 | −0,09 | −3,5 |
| 120 | 407 | 129 | −3,2 | 0,040 | −0,39 | −0,61 | −0,28 | −0,16 | −6,0 |

Conclusión: sirve bien entre −10 y 90 °C. La resolución (milésimas de °C por LSB) nunca limita; limitan la referencia y la fuga.

**NTC de agua de coche** (modelo β ajustado a ≈ 2,5 kΩ a 20 °C y 0,33 kΩ a 80 °C, β ≈ 3509; valores típicos de sondas M12 de 2 hilos, **POR VERIFICAR** con la sonda real)

| T (°C) | R (Ω) | `Rup` 10k: V (mV) / mV/°C / fuga 85 °C | `Rup` 2,2k: V / mV/°C / fuga 85 °C | `Rup` 1k: V / mV/°C / fuga 85 °C | `Rup` 1k: riel 1,5 % |
|---|---|---|---|---|---|
| 20 | 2 500 | 660 / 21,6 / −1,1 °C | 1755 / 33,5 / −0,7 °C | 2357 / 27,5 / −0,8 °C | −1,3 °C |
| 50 | 823 | 251 / 7,8 / −2,6 °C | 898 / 22,0 / −1,0 °C | 1490 / 27,5 / −0,8 °C | −0,8 °C |
| 80 | 327 | 105 / 2,8 / −6,5 °C | 427 / 10,5 / −1,9 °C | 813 / 17,2 / −1,2 °C | −0,7 °C |
| 100 | 192 | 62 / 1,5 / **−11 °C** | 265 / 6,1 / −3,2 °C | 532 / 11,2 / −1,8 °C | −0,7 °C |
| 120 | 119 | 39 / 0,9 / **−18 °C** | 169 / 3,6 / −5,2 °C | 351 / 7,1 / −2,8 °C | −0,7 °C |

La `Rup` óptima para 60–120 °C es ≈ √(R60·R120) ≈ √(500·119) ≈ 250 Ω. Con 1 kΩ se pierde algo de pendiente a cambio de 4× menos corriente de falla. **Recomendación: 1 kΩ** (coche de 12 V).

**Presión de aceite VDO 0–10 bar (10–184 Ω, lineal; POR VERIFICAR con la curva real)**

| `Rup` | PGA | V a 0 / 10 bar | mV/bar | bar/LSB | fuga 85 °C | riel 1,5 % a 10 bar | Corriente de sonda |
|---|---|---|---|---|---|---|---|
| 10k | ±0,256 | 3 / 60 mV | 5,6 | 0,0014 | **+3,5 bar** | +0,16 | 0,33 mA |
| 1k | ±1,024 | 33 / 513 mV | 41–56 | 0,0008 | +0,4–0,5 | +0,19 | 3,3 mA |
| 470 Ω | ±1,024 | 69 / 928 mV | 63–117 | 0,0005 | +0,2–0,3 | +0,22 | 6,9 mA |
| 220 Ω | ±2,048 | 144 / 1503 mV | 77–239 | 0,0008 | +0,1–0,3 | +0,29 | 14 mA |

**Recomendación: 470 Ω**, solo si la falla a batería se trata como en B-03. El offset de masa (B-08) sigue dominando: 50 mV / 63–117 mV/bar ≈ 0,4–0,8 bar.

### 3.4 Presupuesto de exactitud: NTC 10k a 25 °C, `Rup` 10k (INFERENCIA)

| Fuente | Valor | Error (°C) |
|---|---|---|
| Riel AP2112K inicial | ±1,5 % | ±0,67 |
| Riel, deriva térmica | ±100 ppm/°C × 60 °C = ±0,6 % | ±0,27 |
| `Rup` | ±1 % (el BOM no fija la tolerancia) | ±0,22 |
| NTC | ±1 % típico | ±0,22 |
| ADS1115 ganancia + deriva | 0,15 % + 40 ppm/°C·60 °C | ±0,1 |
| Fuga BAT54S a 70 °C | ≈ 1 µA × 15 kΩ = 15 mV | −0,4 |
| **RSS / suma en el peor caso** | | **≈ ±0,9 / ±1,9 °C** |

Con un punto de calibración del riel: RSS ≈ ±0,6 °C. Con el monitor de excitación en un canal libre (`Rup` sin sonda: lee V_exc, menos 15 kΩ × I_in ≈ 4 mV, que es corregible) se eliminan las dos primeras filas. El ADS1115 no tiene entrada de referencia externa (§7.3.4) ni puede medir su propio VDD, así que esa es la única forma de hacerla ratiométrica sin hardware nuevo.

### 3.5 Sobretensión en un borne

Riel limitado por `D3` a ≈ 4,3 V y VF del BAT54S ≈ 0,3 V (onsemi: 0,29 V típ. y 0,32 V máx. a 1 mA; 0,40 V máx. a 10 mA).

| `Rup` | V borne | I por `Rup` | P `Rup` | I por `Rs` | P `Rs` (0805) | Total por canal | × 4 canales |
|---|---|---|---|---|---|---|---|
| no montada | 12 V | — | — | 0,74 mA | 5 mW | 0,7 mA | 3 mA |
| no montada | 32 V | — | — | 2,74 mA | 75 mW | 2,7 mA | 11 mA |
| 10k | 12 V | 0,8 mA | 6 mW | 0,74 mA | 5 mW | 1,5 mA | 6 mA |
| 10k | 32 V | 2,8 mA | 77 mW | 2,74 mA | 75 mW | 5,5 mA | **22 mA** |
| 4,7k | 32 V | 5,9 mA | 163 mW | 2,74 mA | 75 mW | 8,6 mA | 35 mA |
| 2,2k | 32 V | 12,6 mA | 349 mW | 2,74 mA | 75 mW | 15,3 mA | 61 mA |
| 1k | 12 V | 7,7 mA | 59 mW | 0,74 mA | 5 mW | 8,4 mA | 34 mA |
| 1k | 32 V | 27,7 mA | **767 mW** | 2,74 mA | 75 mW | 30,4 mA | **122 mA** |
| 470 Ω | 32 V | 58,9 mA | **1,6 W** | 2,74 mA | 75 mW | 61,7 mA | 247 mA |

- **Pin AINx durante la falla:** V_AIN = V_riel + VF(BAT54S a 2,7 mA) ≈ V_riel + 0,30–0,35 V. Puede superar ligeramente el máximo "VDD + 0,3 V" (tabla 5.1). Pero el diodo ESD interno (de silicio) apenas conduce a 0,35 V, y la corriente queda muy por debajo de los 10 mA (§9.1.3). Riesgo bajo. El máximo relevante es relativo al VDD del propio chip, que también sube.
- **VDD del ADS1115 en la falla:** 4,1–5 V (estimado). Sin daño: VDD recomendado ≤ 5,5 V y absoluto 7 V.
- **Potencia del zener:** 22 mA × ≈ 4,5 V ≈ 0,1 W, aceptable en SOD-123 (500 mW). Con `Rup` 1k: 122 mA × ≈ 5 V ≈ 0,6 W, **se supera**.
- **`Rs` 0805:** 75 mW con 32 V. Una 0805 típica es de 125 mW hasta 70 °C (**POR VERIFICAR** con la pieza). Margen corto pero válido.
- **AP2112K:** si el riel pasara de 5,6 V (+5 V + 0,6), conduciría el diodo de cuerpo hacia +5 V. No ocurre con `Rup` ≥ 10k.

### 3.6 Bus I²C (INFERENCIA)

| Elemento | C estimada |
|---|---|
| Pin ESP32-C3 (tabla 5-4) | 2 pF |
| Pin ADS1115 | ≈ 3–10 pF (**POR VERIFICAR**; no está en SBAS444E) |
| Pistas `I2C_SDA` 35,4 mm y `I2C_SCL` 33,3 mm, 0,25 mm, 3 vías | ≈ 3–5 pF |
| Cable SH de 4 hilos, ≈ 10 cm | ≈ 5 pF |
| PCB de la pantalla y su conector | ≈ 5–10 pF (**POR VERIFICAR**) |
| **Total** | **≈ 20–35 pF (50 pF pesimista)** |

tR(30→70 %) = 0,847·R·C:
- 4,7 kΩ y 50 pF → **0,20 µs** < 0,3 µs (Fast mode).
- Con los pull-ups internos de 45 kΩ en paralelo: 4,26 kΩ.
- 100 kHz es holgado y 400 kHz también es posible.

**Secuencia de encendido:** +5 V alimenta a la vez `U2` y `J8`. El ADS1115 está listo 50 µs después de tener VDD (§10.1), mucho antes de que el ESP32 arranque (cientos de ms), así que no hay riesgo de comunicar demasiado pronto. Mientras el IP5306 no dé salida, R10/R11 inyectan ≈ 0,57 mA por línea en el ESP32 apagado (B-14).

### 3.7 Ruido del buck en el riel analógico (INFERENCIA)

- Ondulación de corriente: ΔIL ≈ (14 − 5)·(5/14)/(22 µH·396 kHz) ≈ 0,37 A p-p.
- Ondulación en +5 V con `C8` ≈ 10 µF efectivos: ΔV ≈ ΔIL/(8·f·C) ≈ 12 mV p-p, más la inyección de rizado del COT (≈ 10–20 mV p-p).
- El AP2112K solo especifica PSRR a 100 Hz y 1 kHz (65 dB). A 400 kHz cabe esperar 20–30 dB (**POR VERIFICAR**), es decir ≈ 1 mV p-p en +3,3 V.
- Ese rizado entra por `Rup` al divisor, pero el filtro `Rs`·C (≈ 106 Hz) lo atenúa ≈ 70 dB, y el sinc digital no alinea 396 kHz con múltiplos de fMOD (250 kHz). Efecto despreciable.

---

## 4. Opciones para medir tensión y resistencia

**Situación actual (HECHO):** con `Rup` montada, el canal mide resistencia a masa. Sin `Rup`, es una entrada de 0–3,3 V a través de 10 kΩ. Error (§3.2 y §3.3):
- ≤ 0,2 % por la impedancia de entrada.
- Hasta ±20 mV a 85 °C por la fuga (2 µA × 10 kΩ, **POR VERIFICAR**).
- Más la impedancia de la fuente.

No hay divisor para tensiones > 3,3 V.

**Qué pasa si se aplican 12 V a un canal con `Rup` montada (10k):**
- Circulan 0,8 mA por `Rup` y 0,74 mA por `Rs` → 1,5 mA hacia el riel.
- El riel sube a ≈ 3,5–3,9 V y todas las lecturas se desplazan (B-02).
- El canal lee "riel": la lectura no tiene sentido.
- **`Rup` no puede servir como resistencia superior de un divisor**, porque está entre el borne y +3,3 V, no en serie con la señal.

| Opción | Cambio | Medición | Pros | Contras |
|---|---|---|---|---|
| **V1 (sin rediseño)** | Canal de tensión: `Rup` sin montar, `Rs` = 100 k (0805) y **una resistencia de 0805 en lugar de `C1x`** (p. ej. 10 k) | 32 V → 32·10/110 = 2,91 V. Error por ZIN: fuente de 9,1 kΩ → < 0,2 %. Fuga 85 °C: 2 µA·9,1k = 18 mV ≈ 0,2 V en el borne | Sirve en la placa actual | Se pierde el condensador de filtro: anti-alias solo digital. Promediar en firmware |
| **V2 (recomendada para la revisión B)** | Añadir **`Rdn` 0805 DNP por canal** de `ADk` a GND junto a `C1x`, y dejar `Rs` como resistencia superior | Igual que V1, conservando los 100 nF (τ = 0,9 ms) | Cada canal se configura con 3 piezas: resistencia (`Rup`, `Rs` 10k, sin `Rdn`) o tensión (sin `Rup`, `Rs` 100k, `Rdn` 10k) | +4 huellas 0805 |
| V3 | Divisor fijo en todos los canales (p. ej. `Rs` 33k / `Rdn` 100k) | Resistencia y tensión a la vez | Universal | Carga el divisor de la sonda y empeora la NTC. No se recomienda |
| R1 (resistencia, robustez) | Carga fija de 1 kΩ en +3,3 V | — | Riel estable ante fallas de hasta ≈ 3 mA | 3,3 mA permanentes |
| R2 (resistencia, `Rup` baja segura) | Schottky en serie con `Rup` (ánodo a +3,3 V) | La VF (≈ 0,2–0,3 V, −1 mV/°C) entra en V_exc; se compensa con el monitor de excitación | Bloquea la inyección por `Rup` con 24/32 V | Un diodo más por canal; error si no hay monitor |
| R3 | Pull-ups desde una referencia shunt (TLV431, ±0,5 %), separada del VDD del ADC | Excitación precisa que puede absorber la corriente de falla | Mejor exactitud y aísla el ADC de las fallas | Rediseño; potencia del shunt con `Rup` bajas |

**Recomendación:**
1. **Para esta tirada:** fabricar como está, con dos cambios baratos si hay sitio: la carga fija de 1 kΩ en +3,3 V (B-02) y el intercambio `C10`/`C11` (B-10). Corregir las separaciones de B-11.
2. **Elegir `Rup` por canal según la sonda:**
   - 10k para NTC de 10 kΩ.
   - 1k de 1 W para el NTC de agua de coche de 12 V.
   - 470 Ω solo en un 12 V con el riesgo asumido.
3. **Medir tensión con la opción V1** si el cliente lo necesita antes de la revisión B.
4. **En la revisión B:** `Rdn` por canal (V2) y valorar R2 o R3 si el cliente confirma sondas de baja resistencia en camiones de 24 V.

---

## 5. Lo que no se pudo verificar

- **Hoja del BAT54S de Nexperia** (error 403). Se usó la del BAT54L de onsemi. La fuga a 3 V y a 70–85 °C es una estimación a partir de su fig. 3: medirla.
- **Hoja de Murata PKLCS1212E4001-R1:** solo la ficha de producto de 2020. No se obtuvo la capacitancia (19,5 nF es dato de distribuidor) ni el patrón de pads recomendado. La huella de KiCad (pads de 1,2 × 4,0 mm a ±5,6 mm) dice basarse en el catálogo de Murata, pero no se confirmó.
- **Orden de pines del conector de 4 pines de la pantalla.** espboards da P1 pin 1 = GND, 2 = 3V3, 3 = TX/GPIO21 y 4 = RX/GPIO20, que coincide con `J7`. Pero su propia tabla se contradice (lista "pin 1 = 3V3"), y CircuitDigest no da el orden. También falta saber si el cable SH es directo o cruzado: con uno cruzado, `J7`.4 (SCL) quedaría a GND de la pantalla y `J7`.3 (SDA) al 3V3 de la pantalla. Medir con el multímetro (P16).
- **Componentes en GPIO20/21 dentro de la pantalla** (resistencias serie, ESD, pull-ups): no documentados.
- **Límite de corriente de inyección en los GPIO del ESP32-C3:** Espressif no lo especifica.
- **PSRR del AP2112K a 400 kHz:** la hoja solo lo da a 100 Hz y 1 kHz. Tampoco hay un dato de protección contra corriente inversa.
- **Capacitancia de los pines del ADS1115:** no está en SBAS444E.
- **Curvas reales de las sondas del cliente** (NTC de agua, presión VDO): los valores usados son típicos y hay que confirmarlos. El cliente aún no ha definido los sensores.
- **Codo real del BZT52C3V9 a 3,3 V** y su tensión con 20–30 mA. Solo se tienen VZ/ZZT a 5 mA y ZZK a 1 mA.
- **Offset de masa motor–chasis** del vehículo concreto (B-08).
- **Comportamiento del IP5306** (arranque automático y corte con carga ligera): afecta a B-14. Lo trata la revisión A.
