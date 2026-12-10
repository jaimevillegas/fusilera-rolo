# Recorrido del circuito del reloj-carro

Anotaciones de la revisión del esquemático por bloques (24 nov 2026). Cada bloque trae: qué hace, cómo funciona y los hallazgos o pendientes que salieron al revisarlo. Lo marcado "por verificar" no se confirmó contra hoja de datos. El diseño general está en [concepto.md](concepto.md).

Orden de revisión: 1 entrada y protección · 2 buck a 5 V · 3 LDO a 3,3 V · 4 conexión a la pantalla · 5 ADS1115 y entradas analógicas · 6 buzzer. (Los 6 bloques están revisados.)

## Decisiones diferidas

- **Reinicio al arrancar el motor (bloque 2, hallazgo 6): decidido y aplicado el 1 dic.** Se añade un condensador de reserva en `VIN_D`.
  - **Pieza:** `C16`, Panasonic `EEE-FK1J221AQ`, 220 µF 63 V, H13 (12,5 × 13,5 mm), 800 mA, 0,16 Ω a 100 kHz, 105 °C 5000 h, AEC-Q200 (hoja aportada por el usuario). La cara B admite 13,5 mm.
  - **Huella:** `fusilera:CP_Elec_12.5x13.5`, con los pads recomendados por Panasonic (separación 4,0, largo 5,7, ancho 2,0 mm); el chaflán del cuerpo es aproximado.
  - **Cambios:** `C16` sin cablear y aparcado fuera del contorno; `F1` 2 A lento; `R2` 300 k.
  - **Colocación propuesta** (cara B): `C16` en (110,5; 95,2) con el + arriba; mover `D4` a ≈ (110,8; 104,8), `D5` a ≈ (114,7; 103,9) y `D7` a ≈ (110,5; 108,4). El + queda a ≈ 16 mm del cobre de `VIN_D`: pista de 1 mm o más.
  - **Descartadas:** FOLLON `EFVM063ADA221M10B0` y `EFVZ063ADA221M10B0`: las hojas de las series FVM y FVZ cubren solo 6,3 a 50 V.
  - **Pendientes:** conectar y colocar `C16`; verificar el I²t de `F1`, el mínimo de entrada del LM5164 y el arranque en el carro.

---

## Bloque 1: entrada y protección

Cadena: `J1` (+12 V, red `VIN_BORNE`) → `F1` (fusible) → `VIN_F` → `D1` (SS26) → `VIN_D`, con `D2` (TVS) y los condensadores de entrada colgando de `VIN_D`.

| Pieza | Función |
|---|---|
| `F1` fusible 1206, 2 A lento, 63 V | Se abre ante un cortocircuito aguas abajo. Lento para soportar el pico de carga de `C16` (propuesta: Littelfuse `0468002.NR`, I²t por verificar) |
| `D1` SS26 (60 V) | Polaridad invertida: bloquea si se cruzan los cables. Cae ≈ 0,4–0,5 V |
| `D2` SMAJ33A | Recorta picos del carro. VWM 33 V > 32 V continuos. Va **después** de `D1` para que en polaridad invertida no conduzca hacia el fusible |
| `C16` 220 µF 63 V | Reserva para el arranque del motor: Panasonic `EEE-FK1J221AQ`, 12,5 × 13,5 mm, cara B |
| `C1` 47 µF 63 V | Reserva de energía (electrolítico) |
| `C2`, `C3` 2,2 µF 100 V (1210) | Filtrado de entrada |
| `C4` 1 µF 100 V (0805) | Lazo rápido del LM5164: pegado a sus pines `VIN`/GND |

### Hallazgos

1. **El TVS del módulo de poder (SMBJ24A) no sirve aquí**: conduciría con 32 V continuos. Se usa SMAJ33A (recorta ≈ 53 V a 7,5 A, dato de listados, por verificar), por debajo de los 100 V del LM5164 y de los condensadores de 63/100 V.
2. **Con la batería en 9 V, el buck recibe ≈ 8,5 V** por la caída de `D1`.
3. **Pendiente: capacidad para el arranque del motor** (ver el hallazgo 6 del bloque 2: la cifra concreta sale de ahí).
4. **Fusible (1 dic):** 2 A lento, 63 V, porque `C16` carga sin limitador; el pico a 32 V se estima en ≈ 0,35 A²s. **Por verificar** el I²t de `0468002.NR` en su hoja (Littelfuse bloqueó la descarga) y medir la conexión en banco.
5. **Por verificar:** un TVS de 400 W puede quedarse corto en un *load dump* severo de 24 V.

---

## Bloque 2: buck a 5 V (LM5164)

Convierte `VIN_D` (≈ 8,5–31,5 V) en **+5 V** con `U1` (LM5164DDA, 100 V, 1 A, síncrono) e `L1` (22 µH). Es la misma red que el módulo de poder, ya verificada contra la hoja del LM5164 (ver [docs/modulo-poder.md](../../docs/modulo-poder.md)).

| Función | Piezas | Valor / efecto |
|---|---|---|
| Salida | `R4` 301 k (+5V→FB), `R5` 95,3 k (FB→GND) | 1,2 × (1 + 301/95,3) ≈ **4,99 V** |
| Frecuencia | `R6` 31,6 k (RON→GND) | ≈ **396 kHz** a 5 V |
| Arranque / apagado por subtensión | `R1` 1 M (VIN_D→EN), `R2` 300 k (EN→GND) | Arranca a ≈ 6,5 V de entrada y se apaga a ≈ 6,1 V (umbral de `EN` 1,5 V subiendo, 1,4 V bajando) |
| Arranque del interruptor superior | `C5` 2,2 nF (BST→SW) | Condensador de bootstrap |
| Ondulación para el lazo | `R3` 390 k (SW→RIPPLE), `C6` 1 nF (RIPPLE→+5V), `C7` 82 pF (RIPPLE→FB) | El control es de tiempo de encendido constante y necesita una ondulación en `FB`; esta red la inyecta desde `SW` |
| Filtro de salida | `L1` 22 µH, `C8` 22 µF 16 V | Inductor provisional `FNR5040S`: corriente de saturación ≥ 1,2 A |

El pin `PGOOD` (`U1` pin 6) queda sin conectar, igual que en el módulo.

La red +5 V alimenta: `L1`, `C8`, `R4`, `C6`, la entrada del LDO (`U2`, `C9`), el pin 2 de `J8` (conector de batería de la pantalla), el buzzer `BZ1` y el punto de prueba `TP2`.

### Hallazgos

6. **Caída del arranque del motor.** El umbral de apagado es ≈ 6,6 V en `VIN_D`; como `D1` resta ≈ 0,45 V, el reloj se apaga cuando la batería baja de ≈ 7,1 V. Con ≈ 55 µF de entrada (`C1`…`C4`), de 11,5 V a 6,6 V se entregan ≈ 2,5 mJ: unos **3–4 ms** con ≈ 0,6–0,7 W de entrada (estimación). Un arranque de 12 V suele bajar a 6–9 V durante decenas de ms, así que **el reloj se reiniciará al arrancar el motor** salvo que se aumente la capacidad o se acepte el reinicio. Es la pregunta abierta nº 2 del concepto; sigue sin decidir. En un camión de 24 V el hundimiento rara vez baja de ≈ 12 V y no debería afectar.
    **Actualización 1 dic:** con `R2` = 300 k el apagado baja a ≈ 6,1 V en `VIN_D` (≈ 6,5 V de batería) y el arranque a ≈ 6,5 V (≈ 7,0 V de batería); con `C16` hay ≈ 275 µF y el aguante estimado sube a ≈ 20 ms. El LM5164 admite desde 6 V: **por verificar** que a 6,1 V siga dando 5 V con la carga real, y medir el arranque en el carro.
7. **El módulo de poder se verificó hasta 24 V; este diseño llega a 32 V.** Por verificar contra la hoja del LM5164: tensión máxima del pin `EN` (con 32 V en `VIN_D`, el divisor lo deja en ≈ 7,3 V) y tiempo mínimo de encendido (a 32 V el tiempo de encendido es ≈ 0,4 µs).
8. **Inductor provisional.** `L_Changjiang_FNR5040S` es la huella del módulo (6,3 × 6,3 mm); para ganar espacio se puede buscar uno más pequeño con corriente de saturación ≥ 1,2 A.
9. **Carga real baja.** La pantalla consume ≈ 100 mA a 5 V, muy por debajo del 1 A del buck. Comportamiento a carga ligera y eficiencia: por verificar con la hoja.
10. **Por verificar en banco:** la pantalla, alimentada por su conector de batería, pasa por el IP5306 (cargador de Li-ion con boost). Que acepte 5 V ahí y no se apague con carga ligera está sin confirmar; ese es el motivo del puente `R9` (0 Ω, **no montar**) hacia el pin 3V3 de `J7`, que es la vía alternativa para probar en banco. Con `R9` montado se puentean dos reguladores sobre el mismo riel y el LDO (`U2`) se calentaría alimentando la pantalla (≈ 0,25 A a 5 → 3,3 V). Si el pin 3V3 de la pantalla es una salida o una entrada también está por confirmar.

---

## Bloque 3: LDO a 3,3 V (AP2112K)

Genera el riel **+3,3 V propio de la placa** a partir de los 5 V del buck. Es independiente del 3,3 V interno de la pantalla.

| Pieza | Función |
|---|---|
| `U2` AP2112K-3.3 (SOT-23-5) | Regulador lineal de 3,3 V. Pines: 1 `VIN` y 3 `EN` a +5 V (siempre encendido), 2 GND, 5 `VOUT` a +3,3 V, 4 sin conectar |
| `C9` 1 µF | Entrada del LDO, sobre +5 V |
| `C10` 1 µF | Salida del LDO, sobre +3,3 V |
| `TP3` | Punto de prueba de +3,3 V |

**Qué cuelga del riel +3,3 V** (todo de baja corriente):
- `U3` ADS1115 (pin 8) con su condensador `C11` de 100 nF.
- `R10`, `R11`: pull-ups de I2C (4,7 kΩ).
- `R12`…`R15`: pull-ups THT de las 4 sondas (10 kΩ, a cambiar).
- Diodos de fijación `D4`…`D7` (BAT54S) y el zener `D3` de 3,9 V (el LDO no puede absorber corriente; ver el bloque 5).
- `R9` (0 Ω, no montar) hacia el pin 3V3 de la pantalla.

**Carga estimada:** el ADS1115 ≈ 0,15–0,2 mA (por verificar); cada pull-up I2C ≈ 0,7 mA con la línea en bajo; cada sonda ≈ 0,3 mA como máximo (pull-up de 10 kΩ con la sonda en cortocircuito). Total en el peor caso ≈ 3–4 mA. Con 1,7 V de caída (5 → 3,3 V) el LDO disipa ≈ 7 mW.

### Hallazgos

11. **Datos del AP2112K-3.3** (consulta de listados el 24 nov; confirmar en la hoja de Diodes): entrada máxima **6 V** (se alimenta con 5 V, queda 1 V de margen), mínima 2,5 V; 600 mA garantizados; caída ≈ 250 mV a 600 mA (típico; un listado da 0,4 V máximo); corriente en reposo ≈ 55–80 µA; empaquetado SOT-25 (= SOT-23-5). El margen de 1 V sobre los 6 V obliga a vigilar que el buck no tenga sobreimpulso al arrancar (por verificar).
12. **Sin protección contra corriente inversa** (tabla paramétrica de Diodes; por verificar en la hoja). Si el riel de 3,3 V se levantara por encima de los 5 V de entrada, circularía corriente hacia atrás. Caso a vigilar: placa sin alimentar y una sonda tocando la batería; las fijaciones del bloque 5 empujarían el riel hasta los 3,9 V del zener.
13. **Imprecisión en el concepto, ya corregida:** el concepto y un comentario del generador decían que el LDO alimentaba también el "driver del buzzer". No es así: `BZ1` va a +5 V y la base de `Q1` la maneja `IO8` de la pantalla. Se corrigieron `concepto.md` y el comentario de `herramientas/generar_reloj_carro.py` (sin cambio en la salida generada).
14. **Margen de corriente muy grande** (600 mA frente a ≈ 4 mA). Se eligió por tamaño (SOT-23-5) y por su entrada de hasta 6 V, no por corriente. Se podría usar uno más pequeño, pero no ahorra espacio relevante.
15. **El LDO no sirve para alimentar la pantalla** (por eso `R9` queda sin montar): ≈ 0,25 A × 1,7 V ≈ 0,43 W en un SOT-23-5, con resistencia térmica del orden de 250 °C/W (por verificar), sube del orden de 100 °C sobre el ambiente.
16. **Condensador de salida:** `C10` de 1 µF; confirmar en la hoja el mínimo para estabilidad y su tipo (cerámico X7R/X5R).

---

## Bloque 4: conexión a la pantalla

Tres enlaces entre la placa y la pantalla ESP32-2424S012C. Los dos conectores van con cable 1:1 (el pin 1 de la placa va al pin 1 de la pantalla).

| Enlace | Pieza | Conexión |
|---|---|---|
| Alimentación | `J8`, PicoBlade / MX1.25 vertical de 2 pines, paso 1,25 mm (`53398-0271`) | Pin 1 = GND, pin 2 = +5 V, al conector de batería de la pantalla (serigrafía `BAT+`, el positivo está a la derecha viendo el conector desde arriba) |
| Datos y GND | `J7`, JST SH vertical de 4 pines, paso 1,0 mm (`BM04B-SRSS-TB`; paso por confirmar en la pantalla) | Pin 1 = GND, 2 = `DISP_3V3` (solo hacia `R9`), 3 = `I2C_SDA` (TX de la pantalla), 4 = `I2C_SCL` (RX de la pantalla) |
| Buzzer | `TP1`, pad de 1,5 mm (red `IO8`) | Se suelda un cable desde el pad `IO8` de la pantalla; sigue a `R7` y la base de `Q1` |

- Los pines TX y RX de la pantalla se reutilizan como I2C hacia el ADS1115. No hace falta UART: la pantalla tiene USB nativo.
- En el ESP32-C3, TX es GPIO21 y RX es GPIO20 (por verificar en el esquema de la pantalla). El I2C se asigna por software a cualquier pin; solo hay que fijar SDA/SCL en el firmware.
- `DISP_3V3` (pin 2 de `J7`) solo toca `R9`. Con `R9` sin montar, ese pin del cable no lleva nada de nuestro lado.
- Los 5 V entran por la batería de la pantalla: el IP5306 los eleva/regula y la pantalla genera su propio 3,3 V.

### Hallazgos

17. **Polaridad del conector de batería: `J8` está invertido (error de diseño, **corregido el 24 nov**).** La foto de la pantalla (24 nov) muestra el conector con los dos pines soldados arriba y la apertura hacia el borde de la placa (abajo); la serigrafía `BAT+` queda a la derecha, y hay un punto a la izquierda. Con esa orientación, la huella JST SH de KiCad (`SM02B-SRSS-TB`) tiene el **pin 1 a la izquierda y el pin 2 a la derecha** (pads en x = −0,5 y +0,5 mm, apertura hacia +y). Por tanto, en la pantalla **pin 1 = negativo (GND), pin 2 = positivo (+5 V)**. Con un cable 1:1, `J8` de la placa debe ser **pin 1 = GND, pin 2 = +5 V**; el esquemático lo tenía al revés (pin 1 = +5 V). El usuario aceptó rehacer pistas. Aplicado tras un commit del PCB (`96716aa`): redes de los dos pines de `J8` invertidas en esquemático y PCB, y las dos pistas de +5 V que llegaban al pad 1 pasan al pad 2. Netlist: solo cambian `+5V` y `GND` en `J8`; DRC igual que antes (55 pads sin conectar, sin cortos); ERC igual. Queda revisar el ruteo en KiCad (el pad 1, ahora GND, depende del plano o de una pista nueva). Comprobación final con multímetro antes de energizar la pantalla, sea cual sea el cable.
18. **Los pines TX/RX son los de arranque del ESP32-C3.** Durante el arranque la pantalla puede mandar texto de la ROM por TX (la línea que usamos como SDA) y el ADS1115 vería flancos espurios. Debería ser inofensivo, pero es por verificar, y conviene que el firmware inicialice el I2C pronto. Además, con el ADS1115 conectado ahí ya no se puede programar por UART (queda el USB nativo).
19. **Dos fuentes de 3,3 V enlazadas por señales.** Con la pantalla apagada y la placa encendida, los pull-ups de 4,7 kΩ (`R10`, `R11`) alimentarían un poco al ESP32 a través de los diodos de protección de sus pines (≈ 0,7 mA por línea, por verificar). Si el IP5306 se apagara con carga ligera, pasaría justo eso. **Aceptado (24 nov):** la pantalla siempre está conectada, no hace falta tratarlo.
20. **`IO8` es un pin de arranque y la base de `Q1` lo carga.** Con la base conectada a `IO8` por 1 kΩ, el pull-up de la pantalla (*por verificar*) alimenta la base: la unión base-emisor fija `IO8` en ≈ 1 V durante el arranque, por debajo del nivel de "alto" del ESP32 (≈ 2,5 V). Con GPIO9 en alto el ESP32-C3 arranca desde flash igual (por verificar en la hoja), pero el pad puede no leerse como "1" en el arranque, y además el buzzer suena mientras `IO8` no esté controlado. Hay una contradicción por resolver: el concepto decía "se invierte la lógica del transistor", pero el esquemático quedó con NPN activo en alto. **Aceptado (24 nov):** el usuario indica que no es problema y que el pitido al arrancar es aceptable; se mantiene el NPN activo en alto. Queda como riesgo residual, por verificar en banco, que el pad `IO8` se lea bajo en el arranque; si diera problemas, la salida es un MOSFET de compuerta, que no carga a `IO8`. Hay que corregir la frase de `concepto.md` que decía "se invierte la lógica del transistor".
21. **El cable de `IO8` es un cable suelto** soldado a un pad de la pantalla: punto frágil mecánicamente en un coche con vibración. Pendiente: fijarlo (cinta, silicona, o un conector pequeño).

---

## Bloque 5: ADS1115 y entradas analógicas

`U3` (ADS1115IDGS, 16 bits, 4 canales, I2C, MSOP-10) lee las 4 entradas. Se alimenta del riel de +3,3 V (pin 8, con `C11` de 100 nF). Pin 1 (`ADDR`) a GND: dirección I2C 0x48. Pin 2 (`ALERT/RDY`) sin conectar. Pines 9 y 10: `I2C_SDA` e `I2C_SCL`, con pull-ups de 4,7 kΩ (`R10`, `R11`) a +3,3 V.

**Cada canal k (1 a 4)** tiene la misma cadena, desde el tornillo hacia el ADC:

| Pieza | Conexión | Función |
|---|---|---|
| `J(2+k)` tornillo M3 | red `Ak` | Entrada desde el cable del coche |
| `R(11+k)` THT 10 kΩ ("cambiar") | +3,3 V → `Ak` | Pull-up de la sonda (por ahora, una NTC de temperatura de `Ak` a GND). Se cambia según la sonda |
| `R(15+k)` 10 kΩ 0805 | `Ak` → `ADk` | Resistencia serie de protección |
| `C(11+k)` 100 nF | `ADk` → GND | Con `R(15+k)` forma un filtro de ≈ 160 Hz (constante de 1 ms) |
| `D(3+k)` BAT54S | pin 1 GND, pin 2 +3,3 V, pin 3 `ADk` | Fijación: un diodo evita que la entrada baje de GND y el otro que suba por encima del riel de +3,3 V |

`D3` (zener de 3,9 V entre +3,3 V y GND) absorbe en el riel la corriente de las fijaciones, porque el LDO no puede absorber corriente (ver el hallazgo 12).

La entrada del ADS1115 solo tolera de GND − 0,3 V a VDD + 0,3 V, por eso el pull-up va al riel de 3,3 V y nunca a 5 V. Con la sonda desconectada, el canal lee ≈ 3,3 V (detección de sonda abierta).

### Hallazgos

22. **Tensiones: un canal sirve directo hasta 3,3 V; para más hace falta un divisor.** Con `Rup` sin montar, el canal es una entrada de tensión de alta impedancia: la señal pasa por `Rs` (10 kΩ) al ADS1115, con el filtro de 100 nF y la fijación de ≈ 3,6 V. Una señal de 0 a 3 V se mide así, sin cambios (error por los 10 kΩ de las décimas de por ciento como máximo, por verificar con la impedancia de entrada del ADS1115). Con `Rup` montado el canal es para sondas resistivas a masa. Para señales que pueden pasar de 3,3 V (la batería de 9–32 V, sensores de 0 a 5 V) no hay resistencia hacia GND que forme un divisor: haría falta un `Rdn` de 0805 sin montar por canal, junto a `ADk`, con `Rup` sin montar y un `Rs` más alto. Pendiente: confirmar con el cliente qué canales son de tensión y de qué rango; mientras tanto, todos se tratan como sondas NTC.
23. **Falla de una sonda tocando 32 V.** `Rup` conecta directo `Ak` con el riel: ≈ 2,9 mA por `Rup` más ≈ 2,8 mA por `R(15+k)` y `D(3+k)`, ≈ 5,7 mA por canal y ≈ 23 mA con los cuatro. El zener de 3,9 V lo absorbe (≈ 90 mW), pero el riel sube a ≈ 3,9 V: queda aplicado también a `U3`, a los pull-ups de I2C y, por ellos, a los pines del ESP32 de la pantalla (por verificar que aguantan con 4,7 kΩ).
24. **Margen justo en `ADk` durante esa falla:** el riel en ≈ 3,9 V más la caída del BAT54S (0,3–0,5 V) deja la entrada en ≈ 4,2–4,4 V, frente a los VDD + 0,3 V que tolera (por verificar en la hoja del ADS1115: máximos absolutos y corriente de entrada permitida).
25. **Fuga de los BAT54S con temperatura** (cabina caliente): por verificar en la hoja. Una fuga de 1 µA sobre 10 kΩ de serie son 10 mV de error (≈ 0,3 % del fondo de escala de 3,3 V).
26. **Potencia en `R(15+k)`:** con 32 V en la entrada, ≈ 28 V sobre 10 kΩ son ≈ 80 mW en una 0805 de 125 mW: aceptable, con poco margen a 70 °C.
27. **Sin protección contra transitorios por canal** (solo la serie, el BAT54S y los 100 nF). Para cables largos dentro de la cabina puede bastar; por decidir si se añade un TVS.
28. **Impedancia de entrada del ADS1115:** de megaohmios según la hoja (por verificar el valor exacto por rango); el error de los 10 kΩ en serie debería ser pequeño. Rango recomendado: ±4,096 V (125 µV por paso), que cubre 0 a 3,3 V.
29. **La lectura de las sondas no es ratiométrica.** El ADS1115 mide contra su referencia interna fija, mientras el divisor de la sonda (`Rup` más la NTC) se alimenta del riel de 3,3 V del LDO. La tolerancia del LDO (±1,5 % según listados, por verificar) y su deriva pasan casi directo a la medida de temperatura. Si hace falta más exactitud, calibrar en firmware o leer el riel por un canal (no hay uno libre) o usar una referencia más precisa para el divisor. Por confirmar con el cliente la exactitud que necesita.

---

## Bloque 6: buzzer

Un buzzer **activo** (con oscilador interno) de 5 V, comandado por el pad `IO8` de la pantalla.

| Pieza | Conexión | Función |
|---|---|---|
| `BZ1` buzzer activo 9 × 9 mm | +5 V y `BZ_N` | Suena a 2,7 kHz cuando tiene tensión (listado: 3–6 V, 30 mA, 5,5 mm de alto) |
| `Q1` MMBT2222A | emisor a GND, colector a `BZ_N`, base a `BZ_B` | Interruptor del lado de masa |
| `R7` 1 kΩ | `IO8` → `BZ_B` | Limita la corriente de base: (3,3 − 0,7)/1 kΩ ≈ 2,6 mA |
| `R8` 100 kΩ | `BZ_B` → GND | Mantiene apagado a `Q1` si `IO8` queda flotando |
| `TP1` | `IO8` | Pad donde se suelda el cable desde la pantalla |

**Funcionamiento:** con `IO8` en alto, `Q1` conduce y el buzzer queda entre +5 V y GND (≈ 4,7 V por la saturación de `Q1`, dentro de 3–6 V). La corriente de ≈ 30 mA se toma del riel de 5 V del buck.

### Hallazgos

30. **Sin diodo de rueda libre**, porque el buzzer activo es un oscilador electrónico, no una bobina. Si se cambiara por uno pasivo o magnético haría falta un diodo en paralelo.
31. **Base sobreexcitada:** se necesitan ≈ 0,3 mA y hay 2,6 mA. Es inocuo; solo carga más a `IO8` (ver el hallazgo 20, ya aceptado).
32. **Pitido al arrancar aceptado** (24 nov): `IO8` está en alto o flotando hasta que el firmware lo controle.
33. **La huella del buzzer es provisional** (`Buzzer_Murata_PKMCS0909E`), y el listado de la pieza S&S SMD-0955-05-27 (JLCPCB C55014110) no coincide necesariamente con ella: revisar el plano. Con 5,5 mm de alto va en la cara trasera.
34. **Acústica:** detrás de la pantalla y dentro de la caja el sonido saldrá amortiguado. Es asunto de la caja (el usuario la diseña después), pero conviene recordarlo: una abertura frente al buzzer.
