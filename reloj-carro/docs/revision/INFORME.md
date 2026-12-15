# Revisión profunda del reloj-carro — informe unificado

Fecha: 2026-12-15. Estado revisado: `reloj-carro.kicad_pcb` del 15-dic 16:17 (sin commit) y esquemático del 10-dic (commit `03c4977`).
Tres auditorías independientes (agentes Opus, solo lectura): [A potencia](A-potencia-proteccion.md), [B analógico/I²C/pantalla](B-analogico-i2c-pantalla.md), [C layout/DRC/fabricación](C-layout-drc-fabricacion.md).

**Verificado por mí (no solo reportado):** el DRC sobre una copia da 44 violaciones con el relleno guardado y 36 con zonas rellenadas, **4 conexiones abiertas** y 7 errores de huellas (5 faltantes, 2 sobrantes). Coincide con C (45/37). El resto de cifras (cálculos de hoja de datos, medidas de pistas, errores en °C) son de los agentes y se marcan como tales; lo "POR VERIFICAR" sigue pendiente.

## 1. Veredicto

| Aspecto | Resultado |
|---|---|
| **Esquemático de potencia** (buck LM5164, 3,3 V, protección) | **Correcto.** Pines, frecuencia (395,6 kHz), Vout (4,99 V), ton (401 ns ≫ 50 ns mínimo), umbrales EN (arranca 6,50 V / apaga 6,07 V en `VIN_D`). Sin componentes faltantes. |
| **ADS1115 e I²C** | **Correcto pin a pin** (0x48, `ALERT/RDY` libre admitido, A1–A4 → AIN0–AIN3). Niveles y tiempos con margen. No hay dos fuentes de 3,3 V unidas (`J7` pin 2 es un pad aislado y `R9` no está en el PCB). |
| **Medida de resistencias (Rup 10 k)** | **Funciona para NTC de 10 k, NO para sondas de coche de baja resistencia** (agua, presión VDO) → hay que cambiar `Rup` por canal. Depende de qué sensores use el cliente. |
| **Robustez automotriz** | **Cubre 12 V y 24 V normales; no cubre load dump de 24 V** (ni el suprimido de 58 V). Consumo permanente ≈ 50 mA. |
| **PCB enrutado** | **No fabricable hoy**: 4 conexiones abiertas (3 piezas sin masa), relleno guardado desactualizado con `SDA` pisada, masa del tornillo por una pista de 0,25 mm, lazo del buck largo. |

Los agentes difieren en el titular (B: "se puede fabricar con condiciones"; C: "no"). No hay contradicción: B habla del circuito, C del PCB enrutado. **Hoy no se debe mandar a fabricar.**

## 2. Lo que impide fabricar (bloqueantes)

| ID | Hallazgo | Fuentes |
|---|---|---|
| **R-01** | `C16` (220 µF) sin GND: el parche `GND_B_C16` no tiene ninguna vía. Sin reserva de energía. | A-01, C-01, B-24 |
| **R-02** | `BZ1` sin GND: la vía (106,7; 104,0) solo conecta en F; la pista B no llega. | C-02 |
| **R-03** | `C9` (entrada del AP2112K) sin GND: pad en isla `GND_F` (108,12; 91,4). Nuevo. | A-02, C-04 |
| **R-04** | `D4` pad 2 (+3,3 V) aislado: `AD1` sin fijación superior. | A-03, C-05 |
| **R-05** | Relleno guardado obsoleto: `GND_F` pisa 5 tramos de `I2C_SDA` a 0,000 mm. Si se exportan gerbers sin rellenar, `SDA` queda en corto con GND. **Siempre `B` antes de guardar/exportar.** | C-06 (P21) |
| **R-06** | Toda la masa del tornillo `GND` entra por una pista de 0,25 mm (95,2; 118) → (97,2; 114): puede abrirse antes que `F1`. | C-03 |
| **R-07** | Lazo del buck largo: `SW` 26,4 mm a 0,25 mm; `VIN`→`C4` 10,8 mm (1 vía), →`C2` 13,5 mm (2 vías); bootstrap 8,4 mm con 2 vías; `U1` sin vías térmicas. | C-07, C-13, C-16 |
| **R-08** | Cobre de otras redes bajo las arandelas M3 de 7 mm: `SW` (B) a 3,40 mm de `A2`/`J4`; +3,3 V a 3,5 mm del tornillo `GND`. La regla del `.kicad_dru` solo cubre zonas, no pistas. | C-08, B-11 |

## 3. Hallazgos de diseño (ordenados por prioridad)

| ID | Sev. | Hallazgo | Acción propuesta | Fuentes |
|---|---|---|---|---|
| **D-01** | ALTO | `Rup` 10 k no mide NTC de agua ni presión VDO (decenas de mV; la fuga de los BAT54S a 85 °C da −11…−18 °C o +3,5 bar). Hace falta `Rup` ≈ 1 k (agua) o ≈ 470 Ω (presión). | Decidir sensores (pregunta 1). `Rup` es THT: se cambia por canal sin tocar la placa, pero ver D-03. | B-01 |
| **D-02** | ALTO | El AP2112K no absorbe corriente: una sonda a 12 V mete ≈ 1,5 mA al riel de 3,3 V (32 V ×4 canales: 22 mA), sube hasta el zener y falsea los 4 canales; además supera VIH de los GPIO del ESP32 vía R10/R11. | Carga fija de 1 kΩ en +3,3 V (casi gratis). | B-02, B-09, A-21 |
| **D-03** | ALTO | Si se baja `Rup`, una sonda en corto a 32 V da 0,77 W en 1 k (1,6 W en 470 Ω) y 122 mA con 4 canales: supera el zener SOD-123. | Zener de mayor potencia / TVS al riel, `Rup` con potencia suficiente, y ver D-02. | B-03 |
| **D-04** | ALTO | No aguanta load dump de 24 V (ISO 16750-2 B, 58 V): el SMAJ33A de 400 W se destruye y se abre `F1`. Con 12 V suprimido (35 V) sí. `D1` sin protección ante pulso ISO 7637 nº 1. | Depende de la norma exigida (pregunta 3): TVS mayor (SMCJ/SM8S) o aceptar el riesgo documentado. | A-04, A-09 |
| **D-05** | ALTO | Conexión en caliente a 28–32 V: I²t de `C16`+`C1` ≈ 0,2–0,55 A²s vs ≈ 0,5 A²s de `F1` (por verificar). | 1–2,2 Ω en serie con `C16` o fusible mayor. | A-05 |
| **D-06** | ALTO | Consumo permanente ≈ 50 mA ≈ 1,2 Ah/día: ≈ 3 semanas estacionado descarga la batería. | Entrada de llave (IGN) o sueño por firmware (pregunta 2). | A-06 |
| **D-07** | MEDIO | `L1` satura a 1,2 A, bajo el pico del LM5164 (1,25–1,75 A). Huella provisional. | Inductor con Isat ≥ 1,8 A y su huella real. | A-07 |
| **D-08** | MEDIO | `C1` 47 µF/63 V en 6,3×7,7 mm casi no existe (lo habitual 8×10,2 mm); además 7,7 mm de alto en la cara de la pantalla. | Elegir pieza concreta o quitar `C1` (con `C16` aporta poco). | A-10, C-10 |
| **D-09** | MEDIO | Arranque del motor: reserva de 5–24 ms; con meseta de 6,5 V la pantalla se reinicia. | Opcional: `R2` 287 kΩ (apaga a 6,05 V); aceptar o ampliar capacidad. | A-08, A-13 |
| **D-10** | MEDIO | ESP32-C3 con 1 solo I²C, ya usado por el táctil (GPIO4/5): el ADS1115 (GPIO20/21) necesita I²C por software. | Avisar al cliente (firmware). | B-04 |
| **D-11** | MEDIO | Medida no ratiométrica: ±1,5 % del AP2112K → ±0,7 °C a 25 °C, hasta ±3 °C a −20 °C. | Calibración de un punto o un canal que mida la excitación. | B-05 |
| **D-12** | MEDIO | Sondas de un solo hilo miden contra la masa de la placa: 50 mV de diferencia ≈ 4,5 °C (Rup 1 k). | Documentar: cablear la masa de la sonda al borne GND de la placa. | B-08 |
| **D-13** | MEDIO | `C10`/`C11` intercambiados (confirmado por A, B y C). | Intercambiar posiciones. | A-16, B-10, C (P18) |
| **D-14** | MEDIO | Fusible de 50 A de poder de corte; `C2`/`C3` 1210 junto a tornillos pueden agrietarse. | Fusible de arnés en instalación; alejar los 1210 de los tornillos. | A-11, A-12 |
| **D-15** | MEDIO | Piezas pesadas en ambas caras (`C16` en B; `BZ1`, `C1` en F): una cae en el 2.º reflujo. `BZ1` mira a la pantalla (agujero acústico en la tapa). | Pegamento o mover; valorar `BZ1` en B. | C-09, C-26 |
| **D-16** | MEDIO | Huella de `U1` es de ST (pad 2,41×3,1 mm); el paquete DDA de TI llega a 2,71×3,4 mm; sin vías térmicas. | Cambiar a `TI_SO-PowerPAD-8` y añadir vías. | C-16 |
| **D-17** | MEDIO | Anchos de pista 0,25 mm en `SW`, `VIN_D`, `VIN_F`, `+5V`; el DRC no lo vigila. | Ensanchar y añadir regla de ancho en `.kicad_dru`. | C-11, C-15 |
| **D-18** | MEDIO | Pistas de `SW`/`VIN_D` a 0,72–0,85 mm de señales analógicas e I²C; analógicas a 25–29 mm del `U3`. | Al rerutear el buck. | C-12, B-17 |
| **D-19** | MEDIO | Cobre llega a 0,3 mm del borde en todo el círculo; sin fiduciales; panelizado de placa redonda sin definir. | Retirar cobre del borde, 2–3 fiduciales por cara, pestañas/panel. | C-17, C-18 |
| **D-20** | MEDIO | 17 vías en 20 pads SMD (P14); térmicos de un solo radio. | Mover vías fuera de pads. | C-14, C-23 |
| **D-21** | MEDIO | Aislamiento de entrada: pad de `F1` a 0,35 mm de GND; pista `A1` a 0,375 mm del pad `+V`; arandelas `+V`–`GND` a 3,0 mm (mínimo). | Revisar al rerutear. | C-20 |
| **D-22** | BAJO | `R9` sin DNP en esquemático y ausente del PCB; `TP2`/`TP3` faltan; `J1`/`J2` se llaman `+V`/`GND`. | Borrar `R9` (y dejar `J7.2` libre al hacer el USB-C); decidir P11/P12. | A-18, B-12, C-25 |
| **D-23** | BAJO | `D3` (zener 3,9 V) sin número de parte; fuga a 3,3 V no controlada. Dieléctricos de `C6`/`C9`/`C10` sin fijar. | Fijar partes (BZT52C3V9, X7R). | B-19, A-15 |
| **D-24** | BAJO | Otros: ESD en bornes sin TVS, log de la ROM en GPIO21, alimentación cruzada por pull-ups con la pantalla apagada, GPIO8 con piezo directo (strapping), temperatura del piezo (−20…70 °C), `C8` 22 µF 16 V con DC-bias, serigrafía incompleta, clase `Potencia_12V` sin uso. | Ver informes. | B-13…B-18, B-25, A-14, C-19, C-24, C-27 |

## 4. Alimentación de la pantalla por USB-C (decidido)
Recomendación del agente A (por verificar a dónde va el VBUS dentro de la pantalla y su consumo real): cable con enchufe USB-C de solo potencia con 56 kΩ en CC, diodo ideal (p. ej. `LM66100`) para evitar retorno cuando también se conecta un USB de programación, y TVS de 5 V. `J8` (batería) se elimina y el conector de batería de la pantalla queda sin usar.

## 5. Lo que ya está bien (confirmado)
`C16` tiene el patrón de Panasonic; `J8` 53398 es la versión vertical; pinout del LM5164, polaridades de diodos SMA/SOD-123/BAT54S, `U2` y `C16`/`C1` correctos; ADS1115 pin a pin; filtro anti-alias y asentamiento correctos; I²C con margen.

## 6. No se pudo verificar
I²t real de `F1` 0468002.NR; hoja del `FNR5040S`/pieza final de `L1`; a dónde va el VBUS interno y el consumo real de la pantalla; patrón de pads y capacitancia del piezo Murata; orden de pines de `J7` (medir con multímetro) y si el cable es directo o cruzado; dimensiones acotadas de la pantalla; reglas actuales de PCBWay; fuga del BAT54S de Nexperia (403; se usó el equivalente de onsemi); límite de inyección en GPIO del ESP32-C3.

## 7. Plan de corrección propuesto
1. **Decisiones** (preguntas 1–4 abajo).
2. **Esquemático/BOM** (sin tocar el enrutado): `C10`/`C11`, `L1`, `C1`, `D3`, dieléctricos, carga de 1 kΩ, resistencia en serie de `C16`, TVS, `R9`, `J8`→USB-C, `U1` huella.
3. **PCB, conectividad primero:** R-01…R-04, luego R-05 (refill), R-06.
4. **PCB, rerruteo del buck** (R-07, D-16, D-17, D-18, D-20) y holguras de tornillos (R-08, D-21), cobre al borde y fiduciales (D-19).
5. **Cierre:** DRC limpio con paridad, gerbers/BOM/centroid con MPN verificados, cotización y panel.

Cada paso se muestra con opciones y se aplica solo con tu aprobación, con KiCad cerrado y commit previo.
