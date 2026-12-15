# Revisión A — Potencia y protección del reloj-carro

Fecha: 15 dic 2026. Alcance: etapa de entrada (J1, F1, D1, D2, C1–C4, C16), buck LM5164 (U1), LDO AP2112K (U2), riel de 3,3 V, presupuesto de potencia, arranque del motor y plan "5 V al USB-C de la pantalla". No incluye el layout físico, salvo los defectos de conectividad que cambian el comportamiento eléctrico.

**Estado revisado:** `reloj-carro.kicad_sch` (10 dic) y `reloj-carro.kicad_pcb` (15 dic, con cambios sin commit). Se trabajó sobre copias en un directorio temporal. No se modificó ningún archivo de KiCad.

**Fuentes:**
- TI LM5164, SNVSAU4D (rev. feb 2026), leída completa.
- Diodes AP2112, DS39724 Rev. 2-2, leída completa.
- Listados de distribuidores para SMAJ33A, SS26, Littelfuse 468, Panasonic EEE-FK1J221AQ y ESP32-C3-MINI-1.
- Teardown de CircuitDigest del ESP32-2424S012C.
- Notas de aplicación de ADI, Littelfuse y Vishay sobre ISO 16750-2.

Marco como **POR VERIFICAR** todo lo que no confirmé en la hoja del fabricante.

---

## 1. Resumen ejecutivo

**Veredicto:** el esquemático de potencia **es correcto en lo esencial y funcionará** en un 12 V y en un 24 V en condiciones normales.

- Los pines del LM5164 coinciden con la hoja.
- La frecuencia (396 kHz), la salida (4,99 V), la red de rizado tipo 3, el condensador de bootstrap, el UVLO y el tiempo mínimo de encendido están dentro de lo que pide TI.
- No hay dos fuentes de 3,3 V en paralelo: `R9` está sin montar y no está en el PCB.

Antes de fabricar hay que resolver estos problemas:

1. **PCB de hoy: tres pads de potencia aislados.** Tras rellenar las zonas en una copia:
   - `C16` pad 2 (GND) queda en una isla: **no hay condensador de reserva**.
   - `C9` pad 2 (GND) queda en una isla: **el LDO no tiene condensador de entrada**.
   - `D4` pad 2 (+3,3 V) queda en una isla: la fijación superior del canal 1 no existe.
2. **No sobrevive a un load dump de 24 V,** ni siquiera al suprimido (58 V, ISO 16750-2 prueba B). El SMAJ33A (400 W) se destruye y se funde F1. Para 12 V con alternador con supresión (35 V) sí aguanta.
3. **El fusible F1 de 2 A queda corto de I²t en la conexión en caliente a 24–32 V.** La carga de C16 + C1 da ≈ 0,2–0,55 A²s. El I²t de fusión del 2 A se estima en ≈ 0,5 A²s (POR VERIFICAR). Además, su poder de corte de 50 A DC no basta frente a una batería: hace falta un fusible en el arnés.
4. **Consumo continuo de la batería.** La placa va "siempre conectada" y la pantalla nunca se apaga. Son ≈ 45–60 mA a 12 V, es decir, ≈ 1,1–1,4 Ah/día. En 2–3 semanas estacionado descarga la batería de un auto. Es un requisito de sistema a decidir.
5. **Inductor con I_sat (1,2 A) por debajo del límite de corriente del LM5164 (1,25–1,75 A).** Ante un corto en el cable de 5 V el inductor satura.
6. **Margen del arranque del motor:** se mantiene ≈ 5–24 ms según la carga. Con la batería en la meseta de 6,5 V el buck se apaga (umbral de apagado 5,85–6,24 V en `VIN_D`).

El plan de llevar 5 V al USB-C de la pantalla es **mejor que el conector de batería**: el IP5306 apaga su salida con carga < 45 mA durante 32 s. Pide limitar el retorno de corriente y definir el conector (sección 3.7).

---

## 2. Tabla de hallazgos

Severidad: **CRÍTICO** = no funciona o se daña; **ALTO**; **MEDIO**; **BAJO**; **INFO**.

| ID | Sev. | Hallazgo | Evidencia | Recomendación |
|---|---|---|---|---|
| A-01 | **CRÍTICO** (PCB) | `C16` (220 µF) sin GND: no hay condensador de reserva | Conectividad del PCB con las zonas rellenadas (pcbnew 10.0.8, sobre copia): el grupo GND principal no contiene `C16.2`, que queda solo. El DRC con `--refill-zones` da "Missing connection" entre `GND_F` y `GND_B_C16` en (112,0; 96,5) | Unir la zona `GND_B_C16` a la masa principal con vías y pista ancha hacia `D2`/`C1`/`J2`. Rellenar las zonas (`B`) antes de guardar (P21) |
| A-02 | **ALTO** (PCB) | `C9` (entrada del AP2112K) sin GND | Mismo análisis: `C9.2` está aislado en un trozo de `GND_F` ("GND_F ↔ GND_F missing connection"). La hoja del AP2112 especifica C_IN = 1 µF cerámico (circuito típico, nota 4). La única capacidad en +5V es `C8`, a ≈ 13,7 mm de `U2` (estimado con las posiciones de `C8` y `U2`) | Conectar `C9.2` a GND con una vía junto al pad |
| A-03 | **ALTO** (PCB) | Fijación superior del canal 1 (`D4` pad 2, +3,3 V) aislada | `D4.2` queda en una isla de la zona +3,3 V de la cara B (`GND_B`, red +3.3V): el DRC marca "Missing connection" en esa zona. Sin ella, una sonda A1 a 32 V mete ≈ 2,8 mA por `R16` directo a los diodos ESD del ADS1115 (máx. VDD + 0,3 V) | Unir la isla. Lo revisa también quien vea el bloque analógico |
| A-04 | **ALTO** | Load dump de 24 V (ISO 16750-2 prueba B, U_S* = 58 V, R_i 1–8 Ω, t_d 100–350 ms) y de 12 V sin supresión (prueba A, 79–101 V) | `D2` SMAJ33A: V_BR 36,7–40,6 V, V_C 53,3 V a I_PP 7,5 A, 400 W 10/1000 µs. Con 58 V y R_i = 1 Ω pasarían ≈ (58 − 45)/1 ≈ 13 A durante 100–350 ms, ≈ 600 W × 0,2 s ≈ 120 J, frente a ≈ 0,4 J de su capacidad. El TVS falla en corto y F1 se abre: la placa queda muerta pero sin fuego. `U1` aguanta 100 V (hoja, máximos absolutos); `C1`/`C16` son de 63 V | Decidir con el cliente si el 24 V debe sobrevivir al load dump (sección 3.3). Opción recomendada para 24 V: TVS de 58–64 V con V_BR > 58 V (p. ej. SMBJ58A/SMCJ58A, POR VERIFICAR) más electrolíticos de 100 V, apoyándose en los 100 V del LM5164; o un supresor de sobretensión (LTC4380, LM5060 o similar, con MOSFET) |
| A-05 | **ALTO** | El I²t de `F1` 2 A queda justo frente a la carga de C16 + C1 | Pico ≈ V/R ≈ 50–130 A con τ ≈ 70–160 µs. I²t = V²·C/(2R) con C = 267 µF: 0,23–0,55 A²s a 32 V; 0,17–0,42 a 28 V; 0,04–0,09 a 12–14 V. Littelfuse 468: 1 A = 0,127 A²s y 1,5 A = 0,288 A²s (listados); escalando con I², el 2 A daría ≈ 0,5 A²s (**POR VERIFICAR**). Para pulsos repetidos Littelfuse suele pedir un margen de 3–5× (POR VERIFICAR) | Opción 1: resistencia de 1–2,2 Ω en serie solo con `C16`, tipo pulso en 1206/2010; con 0,4 A la caída es de 0,4–0,9 V y el I²t baja 3–5×. Opción 2: fusible de 3–4 A con I²t ≥ 1,5 A²s (POR VERIFICAR). Opción 3: NTC o MOSFET de arranque suave. Medir en banco con la sonda de corriente |
| A-06 | **ALTO** (sistema) | Consumo continuo desde la batería | La pantalla consume ≈ 0,5 W (100 mA a 5 V, sin confirmar). Con η ≈ 85 % y D1 son ≈ 50 mA a 12,6 V, ≈ 1,2 Ah/día. Una batería de 45–60 Ah que no debe bajar del 50 % aguanta ≈ 20 días estacionado (menos en invierno). En 24 V ≈ 25 mA | Confirmar con el cliente. Opciones: entrada de contacto (IGN) a un divisor en `EN` o a un pin de la pantalla; usar uno de A1–A4 para leer la llave y que el firmware apague la retroiluminación o entre en sueño profundo; o alimentar desde 12 V con llave |
| A-07 | **MEDIO** | `L1` "22 µH 1,2 A": su I_sat está por debajo del límite de pico del LM5164 | Hoja de TI: I_PEAK 1,25/1,5/1,75 A e I_VALLEY 0,95–1,4 A; "Check ... saturation current ... well above the current limit". En operación normal el pico es 0,24–0,64 A (sección 3.1), así que solo afecta a cortos o sobrecargas (cable de 5 V aplastado). FNR5040S: no encontré la hoja de Changjiang (POR VERIFICAR); los 22 µH 5040 equivalentes dan I_sat ≈ 1,4–1,7 A (Taiyo Yuden NR5040T220M, 1,6 A) | Elegir un 22 µH con I_sat ≥ 1,8 A (formato 6045/6050/6060, DCR ≤ 0,15 Ω). Alternativa: 15 µH (ΔI_L 0,71 A a 32 V) con I_sat ≥ 1,8 A en 5040 |
| A-08 | **MEDIO** | Margen del arranque del motor | UVLO (hoja: 1,45/1,5/1,55 V subiendo; 1,35/1,4/1,44 V bajando): arranca a 6,50 V (6,28–6,72) y se apaga a 6,07 V (5,85–6,24) en `VIN_D`, más ≈ 0,4 V de D1. Reserva hasta el apagado desde 12,2 V (C16 + C1 = 267 µF): 24 ms a 0,63 W, 12 ms a 1,25 W y 6 ms a 2,5 W (pico de WiFi). Con −20 % de tolerancia: 19, 9,6 y 4,8 ms. Una meseta de batería en 6,5 V deja `VIN_D` ≈ 6,1 V, en el umbral | Aceptar el reinicio en arranques severos o subir C16. Bajar el umbral queda limitado por el V_IN mínimo recomendado de 6 V. Firmware: guardar el estado y evitar WiFi durante el arranque. Medir en el carro (pendiente existente) |
| A-09 | **MEDIO** | Pulso negativo ISO 7637-2 nº 1 sobre `D1` | El pulso 1 llega a −150 V (12 V, R_i 10 Ω) y a −600 V (24 V, R_i 50 Ω), de ≈ 1–2 ms. `D1` (SS26, 60 V) queda en inversa sin protección: `D2` está detrás. Corriente posible ≈ 9–12 A en avalancha, y la SS26 no tiene especificación de avalancha (POR VERIFICAR) | Opciones: (a) TVS bidireccional de ≈ 36–40 V (SMAJ36CA o similar) antes de `D1`, en `VIN_F`, que no conduce con −32 V de batería invertida; (b) `D1` de 100–200 V (p. ej. SS1H10/ES2D, POR VERIFICAR la caída). Recomiendo (a) |
| A-10 | **MEDIO** | `C1` 47 µF 63 V con huella `CP_Elec_6.3x7.7` | No encontré 47 µF/63 V en 6,3 × 7,7 mm: los listados son de 8 × 10 mm o más (búsqueda; POR VERIFICAR con una pieza concreta). Con `C16` de 220 µF, `C1` aporta poco | Elegir la pieza (con su número de parte) o cambiar a 22 µF 63 V en 6,3 × 7,7 (habitual). También se puede quitar `C1` y dejar C16 más los cerámicos |
| A-11 | **MEDIO** | Poder de corte de `F1` | La serie 468 corta 50 A DC (listados de Element14/Farnell). Un corto franco de `D2` o de un 1210 agrietado sobre la batería puede superar los 100 A | Exigir en la instalación un fusible de arnés (mini blade de 2–3 A) junto a la toma. Documentarlo |
| A-12 | **MEDIO** | Cerámicos 1210 de 100 V (`C2`, `C3`) cerca de los tornillos M3: riesgo de grieta por flexión, que es un corto directo a la batería | Grieta típica por el par de apriete del tornillo y por la flexión de la placa (inferencia de buena práctica) | Usar terminación blanda (Murata GCJ/GCM soft-termination, TDK CGA "soft", POR VERIFICAR la pieza) o alejarlos de los tornillos |
| A-13 | **BAJO** | El umbral de apagado mínimo (5,85 V) queda bajo el V_IN mínimo recomendado (6 V) | Ec. 14 de la hoja con R1 = 1 M y R2 = 300 k: 1,35 × 4,333 = 5,85 V | Aceptable (el UVLO interno protege). Si se quiere garantizar: R2 = 287 k, que da 6,05–6,51 V de apagado y 6,51–6,96 V de arranque, a costa de ≈ 0,2 V menos de margen al arrancar el motor |
| A-14 | **BAJO** | `C8`: un solo 22 µF 16 V X7R 1206 | Ec. 21 de la hoja: C_OUT ≥ ΔI_L/(8·f·ΔV) = 0,483/(8·396k·25 mV) ≈ 6,1 µF efectivos. Con el DC-bias a 5 V, un 22 µF 16 V 1206 retiene ≈ 40–60 % (≈ 9–13 µF, POR VERIFICAR con la curva de la pieza): margen ≈ 2×. El ejemplo de TI usa 2 × 22 µF 25 V | Añadir un segundo 22 µF o pasar a 1210 de 25 V, sobre todo si la pantalla mete escalones de 300 mA (WiFi). Fijar el número de parte (16 V X7R en 1206 no es común) |
| A-15 | **BAJO** | `C6` (1 nF) y `C9`/`C10` (1 µF) sin dieléctrico ni tensión en el esquemático | AP2112, nota 4: "X7R or X5R" para 1 µF. `C6` ve ≈ 0 V DC (el nodo RIPPLE promedia V_OUT) | Fijar: `C9`/`C10` 1 µF X7R de 16 V o más; `C6` 1 nF X7R de 50 V |
| A-16 | **BAJO** | `C11` (100 nF) junto a `U2` y `C10` (1 µF) junto a `U3`, intercambiados (P18) | PCB: `U2`–`C11` 3,1 mm, `U2`–`C10` 22,6 mm, `U3`–`C10` 4,9 mm. El AP2112 pide C_OUT = 1 µF; 100 nF más 1 µF a 22 mm probablemente es estable, pero está fuera de la condición de la hoja | Intercambiar posiciones (misma red). Confirmado el hallazgo previo |
| A-17 | **BAJO** | Temperatura nominal del AP2112: T_A −40 a +85 °C (condiciones recomendadas de la hoja) | Es el componente con menor techo de temperatura (LM5164: T_J de 150 °C; C16: 105 °C). Un habitáculo estacionado al sol puede pasar de 85 °C | Aceptable si la placa va detrás de la pantalla (que solo opera de −20 a 70 °C). Alternativa: un LDO de 125 °C en SOT-23-5 (p. ej. TLV755P, POR VERIFICAR la pieza) |
| A-18 | **BAJO** | `R9` y `J7` pin 2 (`DISP_3V3`) | Netlist: `DISP_3V3` = `J7.2` + `R9.2`; `R9` sin montar y ausente del PCB. **No hay dos fuentes de 3,3 V en paralelo** | Con el plan USB-C, borrar `R9` del esquemático y dejar `J7.2` sin conectar, para que nadie lo monte |
| A-19 | **INFO** | Pines del LM5164 verificados | Netlist: 1 GND, 2 `VIN_D`, 3 `EN` (R1/R2), 4 `RON` (R6 a GND), 5 `FB` (R4/R5/C7), 6 PGOOD sin conectar (drenador abierto, opcional), 7 `BST`–`C5`–8 `SW`, 9 EP a GND. No tiene pines VCC ni SS: el VCC es interno ("eliminating the need for an external capacitor") y el arranque suave es interno de 3 ms (1,75–4,75). **No falta ningún componente** | — |
| A-20 | **INFO** | Polaridades verificadas en la netlist | `D1`: A = `VIN_F`, K = `VIN_D`. `D2`: K = `VIN_D`, A = GND (detrás de D1: no conduce con la polaridad invertida). `C16`/`C1`: pin 1 (+) = `VIN_D`. `U2` SOT-25: 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT, igual que la hoja. BAT54S: 1 = A a GND, 2 = K a +3,3 V, 3 = común | Comprobar en la huella `fusilera:CP_Elec_12.5x13.5` que el pad 1 es el + de la serigrafía (POR VERIFICAR, revisión de layout) |
| A-21 | **INFO** | Retorno de corriente del riel de 3,3 V | Con una sonda tocando 32 V, el riel sube a ≈ 3,9–4,1 V (zener `D3`). El AP2112 deja de suministrar, pero no recibe corriente inversa mientras V_IN = 5 V. Si la placa está sin alimentar y la sonda tiene tensión, el riel alimenta +5V por el diodo interno del LDO (la hoja no declara protección inversa) | Aceptable: la placa siempre está alimentada. Ya figura en los hallazgos 12 y 23 de `recorrido-circuito.md` |

---

## 3. Cálculos detallados

### 3.1 LM5164 (U1)

Datos de la hoja SNVSAU4D:
- V_IN: 6–100 V (recomendado); máximo absoluto de VIN y EN: 100 V.
- V_REF: 1,181 / 1,2 / 1,218 V.
- t_ON(min): 50 ns.
- R_DSON: 0,725 Ω (lado alto) y 0,33 Ω (lado bajo).
- I_Q activo: 600 µA; en sueño: 10,5 µA.
- R_θJA: 43,4 °C/W (placa JEDEC).
- C_BST: 2,2 nF 50 V X7R, obligatorio (rango absoluto 1,5–2,5 nF).

**Frecuencia (Ec. 1):** f = V_OUT·2500/R_RON = 5·2500/31,6 = **395,6 kHz**. ✔

**Tiempo de encendido (Ec. 11):** t_ON = R_RON/(2,5·V_IN) µs = 12,64/V_IN µs.

| V_IN (`VIN_D`) | D | t_ON | ΔI_L (Ec. 18) | Pico con 0,4 A | Rizado en FB (tipo 3) |
|---|---|---|---|---|---|
| 8,5 V | 0,59 | 1487 ns | 237 mA | 518 mA | 13,3 mV |
| 12 V | 0,42 | 1053 ns | 335 mA | 568 mA | 18,9 mV |
| 24 V | 0,21 | 527 ns | 455 mA | 627 mA | 25,7 mV |
| 31,5 V | 0,16 | 401 ns | 483 mA | 642 mA | 27,3 mV |

- **t_ON a 31,5 V = 401 ns ≫ 50 ns.** La V_IN máxima antes de bajar la frecuencia (Ec. 17) es 5/(50 ns·396 kHz) = 252 V: no aplica. Tampoco se activa el t_OFF forzado de 250 ns, que solo entra con t_ON < 300 ns. ✔
- **Relación de trabajo máxima a V_IN baja:** t_OFF(min) es de 50 ns típico. A 6,1 V, t_ON = 2,07 µs y D_max = 2,07/2,12 = 0,976. La caída con 0,3 A es ≈ 0,3·(0,725 + DCR 0,16) ≈ 0,27 V, así que V_OUT(max) ≈ 0,976·6,1 − 0,27 ≈ **5,7 V > 5 V**. Regula hasta el UVLO. ✔ (El rizado en FB cae a ≈ 6 mV cerca de 6,1 V, por debajo de los 12 mV que pide TI; es una inferencia de jitter, no de pérdida de regulación.)

**Salida:** V_OUT = 1,2·(1 + 301/95,3) = **4,990 V**.
- Por la tolerancia de V_REF: 4,91–5,07 V; con resistencias del 1 %, ≈ 4,87–5,11 V.
- El tipo 3 añade ≈ +½ del rizado en FB × 4,16, es decir **≈ +40–55 mV** (texto de la sección 7.2.2.6). Queda ≈ 5,03–5,05 V típico. ✔ Compatible con el máximo de 6 V del AP2112.

**Red de rizado tipo 3** (Ec. 24–26; misma topología que la figura 7-1: R_A de SW a RIPPLE, C_A de RIPPLE a V_OUT, C_B de RIPPLE a FB):
- C_A ≥ 10/(f·(R_FB1 ∥ R_FB2)) = 10/(395,6k·72,4k) = **349 pF** ≤ 1 nF ✔
- R_A·C_A = 390 k·1 nF = 390 µs. Rizado en FB ≈ (V_IN − V_OUT)·t_ON/(R_A·C_A): 13–27 mV. TI pide ≈ 20 mV típico y ≥ 12 mV a V_IN mínima ✔
- C_B ≥ t_settling/(3·R_FB1): 82 pF da t_settling ≈ 74 µs (TI usa 56 pF para 75 µs). C0G ✔
- R3 disipa < 0,4 mW ✔

**UVLO (Ec. 13/14):** relación 1 + 1 M/300 k = 4,333.
- Arranque: 6,50 V (6,28–6,72).
- Apagado: 6,07 V (5,85–6,24).
- Histéresis ≈ 0,43 V.
- EN a 32 V: 32·300/1300 = 7,4 V (máximo 100 V) ✔
- Consumo del divisor: 9,7 µA a 12,6 V y 24,6 µA a 32 V.
- La entrada en el borne es ≈ 0,4 V más alta (D1 con 50–250 mA; VF de la SS26 ≈ 0,35–0,5 V, POR VERIFICAR con la curva).

**Inductor:** 22 µH da ΔI_L de 34 % (12 V) a 48 % (32 V) de 1 A, dentro del 30–50 % que recomienda TI ✔. I_sat: ver A-07.

**Modo con carga ligera:** con 100 mA la carga es menor que ΔI_L/2 en todo el rango, así que opera en **DEM** (emulación de diodo, salto de pulsos).
- Modelo idealizado: con 100 mA, f_eff ≈ 160–330 kHz; con 20 mA, ≈ 33–67 kHz. Siempre por encima de lo audible ✔
- Por debajo de ≈ 15 µs sin pulsos entra en sueño (I_Q 10,5 µA).

**Pérdidas y temperatura** (estimación con R_DSON de la hoja, DCR 0,16 Ω supuesto y conmutación de ≈ 20 ns supuesta, POR VERIFICAR):
- Con 0,4 A: P_loss ≈ 140–180 mW, η ≈ 88–92 % (modelo optimista; es real esperar ≈ 85–90 %).
- Con 0,1 A: P_loss ≈ 30–55 mW.
- ΔT_J ≈ 0,18 W × 43,4 °C/W ≈ 8 °C. Con una placa pequeña de 2 capas sin vías bajo el EP (P20), R_θJA puede ser de 60–80 °C/W: ≈ 15 °C. Con ambiente de 85 °C, T_J ≈ 100 °C, lejos de los 175 °C del apagado térmico ✔
- L1: 0,4²·0,16 ≈ 26 mW ✔

**Bootstrap:** `C5` = 2,2 nF 50 V X7R, exactamente lo que pide la hoja ✔

**Condensadores de entrada:**
- TI pide ≥ 2,2 µF cerámico de alta frecuencia y tensión nominal ≥ 2 × V_IN máx = 64 V. `C2`/`C3` (2,2 µF 100 V 1210) y `C4` (1 µF 100 V 0805) lo cumplen.
- Con DC-bias a 32 V, un 1210 de 100 V retiene ≈ 60–80 % y un 0805 1 µF 100 V ≈ 40–60 % (POR VERIFICAR con las curvas de la pieza elegida). Efectivos: ≈ 3–4,5 µF.
- Rizado de entrada (Ec. 22) con 0,4 A y D = 0,42: 0,4·0,243/(4 µF·396k) ≈ 61 mV ✔
- Corriente RMS en la entrada: ≤ 0,4·√(D(1−D)) ≈ 0,2 A. C16 admite 0,8 A ✔
- La colocación de `C4` (cara opuesta, P15) es tema del layout.

### 3.2 Protección de entrada

| Pieza | Dato | Fuente | Evaluación |
|---|---|---|---|
| `F1` 468, 2 A, 63 V | 63 V DC; 50 A DC de corte; I²t de fusión del 2 A **sin confirmar** (1 A: 0,127; 1,5 A: 0,288 A²s) | Listados de Littelfuse, Element14 y Farnell | A-05, A-11. Ante un corto en +5V **no se funde**, porque el LM5164 limita a 1,5 A de pico en la salida, lo que son ≈ 0,3 A en la entrada: correcto. Protege solo contra cortos en la entrada |
| `D1` SS26 | 60 V, 2 A, VF ≈ 0,7 V a 2 A, I_FSM 50 A (8,3 ms), I_R 0,1–0,4 mA a 60 V según el fabricante | Listados (Multicomp, Vishay) | Con 50–250 mA disipa < 0,1 W ✔. I²t de la sobrecorriente: 50²·8,3 ms/2 ≈ 10 A²s ≫ 0,5 A²s del arranque ✔. Con la batería invertida bloquea ✔. Ante el pulso ISO 1 no está protegido (A-09). A temperatura alta, la fuga inversa descarga algo C16 hacia la batería durante el arranque del motor (despreciable frente a la carga) |
| `D2` SMAJ33A | V_RWM 33 V, V_BR 36,7–40,6 V, V_C 53,3 V a 7,5 A, 400 W 10/1000 µs, I_R ≤ 5 µA | Listados (Littelfuse, Bourns, Diodes) | 32 V continuos < 33 V ✔. Sobretensión ISO 16750-2 de 24 V (36 V, según mi recuerdo, POR VERIFICAR): por debajo de V_BR(min) a 25 °C, que sube ≈ +0,1 %/°C en caliente; margen justo pero conduce poco. Pulsos ISO 7637-2 2a (+50 V/2 Ω) y 3a/3b (±150–200 V/50 Ω, ns): energía pequeña, los cubre ✔. Load dump: A-04. La potencia de pico se reduce con la temperatura (≈ 50–60 % a 85 °C, típico de la familia, POR VERIFICAR) |
| `C16` EEE-FK1J221AQ | 220 µF 63 V; 0,8 A de rizado; 0,16 Ω; 5000 h a 105 °C; AEC-Q200; −55 a 105 °C | Listados (RS, DigiKey) | 63 V frente a 32 V continuos, ≈ 51 % ✔. Vida (regla de 2× cada 10 °C): 5000·2^((105−T)/10). A 85 °C, 20 000 h; a 65 °C, 80 000 h ✔. Fuga ≈ 0,01·C·V = 139 µA tras 2 min (fórmula típica de la serie, POR VERIFICAR), irrelevante frente a la carga |

**Cuadro de cobertura de transitorios (inferencia; consultar ISO 16750-2/7637-2 vigentes):**

| Evento | 12 V | 24 V |
|---|---|---|
| Polaridad invertida (−14 / −28 V) | ✔ D1 | ✔ D1 |
| Arranque con pinzas (12 V: 24 V 60 s; 24 V: ≈ 48 V de campo) | ✔ | ✘ D2 se destruye, F1 se abre (placa muerta sin incendio) |
| Pulso 1 negativo | ⚠ D1 en avalancha (A-09) | ⚠/✘ −600 V |
| Pulsos 2a, 3a, 3b | ✔ | ✔ |
| Load dump con supresión (35 V / 58 V) | ✔ (35 V < V_BR) | ✘ (A-04) |
| Load dump sin supresión (79–101 V / 151–202 V) | ✘ | ✘ |

Con "grado robusto, no AEC-Q" y sin una norma exigida por el cliente, lo de 12 V es razonable. **Para camiones de 24 V** no es suficiente: en camiones el load dump suprimido a 58 V es realista (desconexión de batería con el motor en marcha).

### 3.3 Alternativas para 24 V (sin aplicar)

1. **TVS más alto y electrolíticos de 100 V (recomendada por sencillez).** TVS con V_BR(min) > 58 V, p. ej. SMBJ58A/SMCJ58A: V_C ≈ 93 V, por debajo de los 100 V de U1 (POR VERIFICAR los datos). C16 pasa a 100 V. SS26 → 100 V. El buck debe tolerar 58 V: sí (100 V).
   Contra: el V_C con picos grandes queda muy cerca de 100 V; el electrolítico de 100 V y 220 µF es más grande.
2. **Supresor de sobretensión con MOSFET** (LTC4380, LM5060 o LM74800 con recorte, POR VERIFICAR la pieza). Corta o recorta a ≈ 40 V y permite mantener los condensadores de 63 V. Además da protección inversa ideal (sin caída de D1) y limita la corriente de arranque (resuelve A-05).
   Contra: área y coste.
3. **Mantener el diseño** y declarar que no soporta load dump de 24 V ni arranque con 48 V. Ante el fallo, F1 deja la placa abierta.

### 3.4 AP2112K (U2) y riel de 3,3 V

- Se alimenta de **+5V (≈ 5,0 V)**. Hoja: V_IN de 2,5–6,0 V recomendado y 6,5 V absoluto → margen de 1 V ✔. El buck tiene arranque suave interno monotónico y no hay fuente de sobreimpulso visible.
- **EN (pin 3) unido a VIN (pin 1)** en la netlist; V_IH máximo 6,0 V; se cumple EN ≤ V_IN ✔.
- Pinout SOT-25 ✔ (A-20).
- **C_IN y C_OUT de 1 µF X7R/X5R** (nota 4): `C9` en la entrada (pero sin GND en el PCB, A-02) y `C10` en la salida (lejos, A-16).
- Carga: ADS1115 (≈ 0,2 mA) + pull-ups de I²C (2 × 0,7 mA con la línea en bajo) + 4 × 0,33 mA (sondas en corto) + fuga del zener `D3` + I_Q de 55 µA, ≈ 3–4 mA. Disipa (5 − 3,3)·4 mA ≈ 7 mW, con R_θJA de 184 °C/W: ΔT ≈ 1,3 °C ✔.
- Caída de 125 mV a 300 mA (hoja de 3,3 V): con la entrada en 5 V sobra.
- Precisión de ±1,5 % y ±100 ppm/°C (hoja): pasa directo a la lectura de las NTC (no ratiométrica, hallazgo 29 de `recorrido-circuito.md`).
- Falla con una sonda a 32 V: el riel sube a ≈ 3,9–4,1 V por el zener, todos los consumidores siguen dentro de sus máximos (ADS1115 VDD ≤ 7 V, POR VERIFICAR) y el ESP32 recibe ≈ 0,1 mA por cada pull-up de 4,7 k a través de sus diodos ESD (inferencia).
- **No hay 3,3 V en paralelo** (A-18).
- Rizado: el PSRR de la hoja es de −65 dB solo a 100 Hz/1 kHz (nada a 400 kHz; probablemente 20–30 dB, inferencia). El RC de 10 k/100 nF de cada canal (fc ≈ 160 Hz) y el filtro digital del ADS1115 lo eliminan. Sin riesgo práctico.

### 3.5 Presupuesto de potencia

| Consumidor | Típico | Pico | Fuente |
|---|---|---|---|
| Pantalla (ESP32-C3, GC9A01, retroiluminación, LDO A6165P) | ≈ 100 mA a 5 V (dato del proyecto, POR VERIFICAR) | ESP32-C3: 350 mA en TX 802.11b a 21 dBm (tabla de corrientes del datasheet en una copia de terceros, POR VERIFICAR en la oficial). Con la retroiluminación y la caída del LDO lineal, ≈ 0,4–0,45 A a 5 V | Listado de Espressif |
| Riel propio de 3,3 V | ≈ 4 mA | ≈ 25 mA (falla en los 4 canales) | — |
| **Total en +5V** | ≈ 0,1 A (0,5 W) | ≈ 0,45 A (2,3 W) | < 1 A del LM5164 ✔ |
| Entrada a 12,6 V | ≈ 45–55 mA | ≈ 0,22 A | η ≈ 85 %, más D1 |
| Entrada a 28 V | ≈ 22–25 mA | ≈ 0,1 A | — |

### 3.6 Reserva y arranque del motor

t = C·(V1² − V_off²)/(2·P_in), con V_off = 6,07 V:

| C | P_in | Desde 12,2 V | Desde 11,6 V |
|---|---|---|---|
| 267 µF | 0,63 W | 23,7 ms | 20,7 ms |
| 267 µF | 1,25 W | 12,0 ms | 10,4 ms |
| 267 µF | 2,5 W | 6,0 ms | 5,2 ms |
| 214 µF (−20 %) | 0,63 W | 19,0 ms | 16,6 ms |
| 214 µF | 2,5 W | 4,8 ms | 4,2 ms |

- Perfil típico de arranque de 12 V (ISO 16750-2, de memoria, POR VERIFICAR): caída inicial a 4,5–6 V durante ≈ 15–50 ms y meseta de 6,5–8 V durante 0,5–10 s.
  - Caída inicial: se cubre solo si dura menos de ≈ 15–20 ms y sin WiFi.
  - Meseta de 6,5 V: `VIN_D` ≈ 6,1 V, en el borde del umbral (5,85–6,24). Puede apagarse y vuelve a arrancar a ≈ 6,9–7,1 V de batería.
  - Meseta de 7–8 V: sigue funcionando (D1 por medio, la reserva no se gasta).
- Con la histéresis de 0,43 V frente a la caída por la corriente de entrada (0,1–0,4 A × (R de cableado + D1) ≈ 0,05–0,15 V) **no hay oscilación** de encendido y apagado ✔. Con una batería muy descargada y R_i alta podría ciclar (inferencia).
- Con 24 V el arranque rara vez baja de ≈ 12–16 V: sin problema.
- Con el pin 3V3 de la pantalla por el A6165P, la pantalla aguanta hasta que su VBUS baja a ≈ 3,6–4 V. El LM5164, por su parte, corta la salida de golpe al llegar al UVLO (el apagado de EN detiene la conmutación). Brownout del ESP32: reinicio limpio.

### 3.7 Plan "5 V al USB-C de la pantalla"

**Lo confirmado:**
- Según el teardown, la pantalla tiene el IP5306 (cargador más elevador a 5 V) con el KEY para encender y apagar, un LDO A6165P a 3,3 V y "a Schottky diode ... at VOUT".
- No se pudo confirmar a dónde va el VBUS (si entra al IP5306 o directo al riel de 5 V por la Schottky). **POR VERIFICAR con el multímetro.**
- IP5306: se pone en espera con carga < 45 mA durante 32 s (dos copias de la hoja). Alimentar por el conector de batería (`J8` actual) es frágil por esto y porque obliga a pulsar KEY. **El USB-C es la vía correcta.**

**Riesgos y requisitos:**
1. **CC:** la pantalla es un sumidero pasivo (Rd de 5,1 kΩ, sin PD, POR VERIFICAR). Una fuente "tonta" con VBUS y GND funciona. Para cumplir la norma, el enchufe debe llevar Rp de 56 kΩ de CC a VBUS (como un cable A→C). Sin Rp funciona igual con este sumidero.
2. **Enchufe C "caliente":** si alguien conecta ese cable a un teléfono o portátil, nuestro VBUS choca con el suyo. Con Rp y una fuente que solo entrega VBUS cuando ve Rd (carga controlada), se evita; con la opción B de abajo, el diodo ideal también bloquea.
3. **Retorno con el PC:** la pantalla tiene **un solo** USB-C. Con nuestro cable puesto no se puede enchufar el PC, así que no hay choque, salvo que se use un cable en Y o un adaptador de datos. Si se quiere programar sin desenchufar, hace falta bloquear la corriente inversa en nuestra placa.
4. **IP5306 cargando:** si alguien conecta una celda al conector de batería de la pantalla, el IP5306 puede tomar hasta ≈ 2 A del VBUS (POR VERIFICAR) y el LM5164 entra en límite de corriente (1,5 A). **Dejar el conector de batería vacío** (anotarlo en la etiqueta o el manual).
5. **Corriente de conexión:** la pantalla trae ≈ 10–22 µF en VBUS (inferencia). Conectada en caliente, el reparto de carga con `C8` hunde un instante el +5V (y el 3,3 V propio). Con el arranque suave de 3 ms en el encendido normal no hay problema.
6. **ESD:** el cable es interno, riesgo bajo. Si el conector queda accesible, poner un TVS de 5 V (SOD-323/523) en VBUS junto al conector.
7. **Caída:** con una Schottky en serie en nuestro lado (≈ 0,3–0,4 V) más la Schottky de la pantalla, VBUS ≈ 4,6 V y el riel interno ≈ 4,3 V. El A6165P sigue dando 3,3 V (caída POR VERIFICAR).

**Alternativas** (sin aplicar):

| Opción | Descripción | Pros | Contras |
|---|---|---|---|
| A | Conector de 2 pines en la placa (+5V y GND, reutilizando `J8`) y cable con enchufe USB-C macho "DIY" (VBUS y GND, Rp de 56 kΩ en el enchufe) | Mínimo cambio; sin piezas nuevas | Sin bloqueo inverso ni límite propio; un cable C-C mal usado choca con otra fuente |
| **B (recomendada)** | Opción A más un **diodo ideal** (p. ej. TI LM66100, 5,5 V/1,5 A, SC-70, POR VERIFICAR) de +5V a la salida, más TVS de 5 V y Rp | Bloquea el retorno (PC en Y, otra fuente) con ≈ 0,1 V de caída; protege nuestro 5 V y el LDO | 2–3 piezas pequeñas |
| C | Interruptor de carga USB con límite de corriente y bloqueo inverso (familias TPS2553/TPS25200/AP22802, POR VERIFICAR) | Además limita la corriente (cable aplastado sin saturar L1), con salida de fallo | Más área; algunas no bloquean la inversa (eFuse) |

---

## 4. Lo que no se pudo verificar

- **I²t de fusión del Littelfuse 0468002.NR:** el sitio de Littelfuse bloquea la descarga. Estimado ≈ 0,5 A²s por escala con el 1 A y el 1,5 A.
- **Hoja del inductor Changjiang FNR5040S220MT:** no encontrada; I_sat y DCR sin confirmar.
- **Hojas oficiales del SMAJ33A, SS26 y EEE-FK1J221AQ:** solo listados de distribuidores. Falta la fuga del FK (fórmula) y la reducción de potencia del TVS con la temperatura.
- **Curvas de DC-bias** de `C2`/`C3`/`C4`/`C8`: no hay número de parte en el esquemático.
- **ESP32-2424S012C:** consumo real a 5 V, destino del VBUS, presencia de Rd en CC, valor de las capacidades en VBUS y caída del A6165P.
- **Corriente pico del ESP32-C3:** 350 mA tomado de una copia de terceros del datasheet.
- **Valores exactos de ISO 16750-2** (sobretensión de 24 V de 36 V, perfil de arranque, R_i del load dump: las fuentes secundarias no coinciden) e **ISO 7637-2** (pulso 1).
- **Comportamiento de la SS26** en avalancha inversa (pulso 1).
- **Eficiencia real del LM5164** a 5 V de salida: la hoja solo da curvas para 12 V de salida; el modelo de pérdidas usa tiempos de conmutación supuestos.
- **Polaridad del pad 1** de la huella `fusilera:CP_Elec_12.5x13.5` frente a la serigrafía (+).
- **Comprobación en banco:** arranque en el carro, pico de conexión con sonda de corriente a 28–32 V, y 5 V por USB-C con la pantalla real.

---

## Fuentes consultadas

- [TI LM5164, SNVSAU4D](https://www.ti.com/lit/ds/symlink/lm5164.pdf)
- [Diodes AP2112, DS39724](https://www.diodes.com/assets/Datasheets/AP2112.pdf)
- [Littelfuse 468 (Element14, 0468002.NR)](https://nz.element14.com/littelfuse/0468002-nr/smd-fuse-slow-blow-2a-63vdc-1206/dp/2452903) · [Littelfuse 468001](https://www.littelfuse.com/products/fuses/surface-mount-fuses/thin-film-chip-fuses/468/468001.aspx)
- [SMAJ33A (DigiKey, Bourns)](https://www.digikey.ca/en/products/detail/bourns-inc/SMAJ33A/2254211) · [Diodes SMAJ33A](https://diodes.com/part/view/SMAJ33A)
- [SS26 (Multicomp)](https://www.datasheets.com/multicomp/ss26) · [Vishay SS26](https://www.digikey.com/en/products/detail/vishay-general-semiconductor-diodes-division/SS26SHE3-B-H/6621955)
- [Panasonic EEE-FK1J221AQ (DigiKey)](https://www.digikey.co.uk/en/products/detail/panasonic-industry/EEE-FK1J221AQ/1879884) · [RS](https://uk.rs-online.com/web/p/aluminium-capacitors/7083970P)
- [Taiyo Yuden NR5040T220M (referencia de 22 µH 5040)](https://www.datasheets.com/taiyo-yuden/nr5040t220m)
- [Teardown del ESP32-2424S012C (CircuitDigest)](https://circuitdigest.com/review/inside-the-esp32-2424s012c-development-board-teardown)
- [IP5306, hoja (copia de electrokit)](https://electrokit.com/upload/quick/12/91/662c_IP5306.pdf)
- [ESP32-C3-MINI-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf)
- [ADI, load dump de 24 V](https://www.analog.com/en/resources/technical-articles/loaddump-protection-for-24v-automotive-applications.html) · [ADI LTC4380 e ISO 16750-2](https://www.analog.com/en/resources/technical-articles/low-quiescent-current-surge-stopper-robust-automotive-supply-protection.html) · [Littelfuse, nota de aplicación sobre load dump](https://m.littelfuse.com/~/media/electronics/application_notes/littelfuse_tvs_diode_meet_automotive_load_dump_standard_application_note.pdf.pdf?la=en) · [Vishay XClampR (58 V)](https://www.digikey.ca/en/ptm/v/vishay-semiconductor-diodes-division/xclampr-tvs-in-operation/tutorial?slide=9)
