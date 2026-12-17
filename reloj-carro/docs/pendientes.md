# Pendientes del PCB del reloj-carro

Hallazgos de la revisión del 1 dic 2026, para trabajarlos uno a uno. `[x]` = resuelto. El detalle del circuito está en [recorrido-circuito.md](recorrido-circuito.md). Estado de los hallazgos del informe de revisión profunda: ver la tabla del final.

## En trabajo

- [x] **P0a. Diámetro de 44 mm:** intencional (confirmado el 8 dic). Actualizados `concepto.md` y el generador.
- [x] **P0b. Zona de la cara B en +3,3 V:** decisión del usuario (8 dic). La zona conserva el nombre `GND_B`; conviene renombrarla (p. ej. `3V3_B`). Ver P13 por sus efectos en la masa.
- [x] **P1. Zonas de masa en las dos caras** (1 dic): `GND_F` y `GND_B`, separación 0,3 mm, alivios térmicos 0,3 / 0,5 mm. Reglas en `reloj-carro.kicad_dru`: las zonas quedan a ≥ 0,5 mm de las redes `VIN` y a ≥ 1 mm de los pads de los tornillos y de las `Rup` (`A1`…`A4`, entrada). Conexiones abiertas: 46 → 29.
- [x] **P1b. Conexiones y vías sueltas** (resuelto el 17 dic): ya no hay conexiones abiertas (DRC: 0) ni vías conectadas por una sola cara. Historial: el 15 dic se cerraron `C16`, `BZ1` y `C9` (antes sin masa), con 4 vías de masa del parche `GND_B_C16` a `GND_F` en (113,5; 97,5), (115,75; 98,25), (116,25; 104,25) y (113,5; 103,5); `BZ1` por la franja de masa de F, una vía en (102,35; 110,25) y una pista en B hasta la pista de GND de (105,6; 111,7); `C9` por un puente en B entre las dos franjas de F, con vías en (108,5; 94,5) y (106,0; 94,5). El retorno de `C9` es largo (≈ 25 mm): conviene moverlo junto a `U2` al rehacer el lazo del buck. El 16 dic se conectó `D4` pin 2 (+3,3 V) a mano por la cara F con 2 vías y se terminó `SW` (ver P19). El 17 dic se borraron las 4 vías sueltas y sus pistas: GND en (97,2; 114,0), (95,2; 118,0) y (106,7; 104,0), y +3,3 V en (85,2; 101,0). **Importante:** una pista en la cara B en (106,7; 104,0)→(112,6; 104,0) parte la zona de +3,3 V y deja `D5`/`D6`/`D7` sin alimentación: no hacerla.
- [x] **P1c. Alivios térmicos con un solo radio** (resuelto el 17 dic): los pads 2 de `C13` y `U2` (GND) pasan a conexión sólida con el plano `GND_F`, porque con 0,3 mm de hueco y los vecinos tan cerca solo cabía un radio.
- [x] **P2. `C16` conectado en el esquemático** (8 dic): pin 1 a `VIN_D`, pin 2 a GND. El DRC con paridad ya no marca conflicto de redes.
- [x] **P3. Clases de red** (8 dic): `Entrada_Logica` (1 mm, separación 0,5) para `VIN_BORNE`, `VIN_F` y `VIN_D`; `Conmutacion` (1 mm, 0,25) para `SW`; `Potencia_5V_3V3` (0,5 mm) para `+5V` y `+3.3V`. El generador las aplica y ya no sobrescribe un `.kicad_dru` existente.
- [x] **P4. Ensanchar y acortar `SW`** (resuelto el 16 dic): `SW` mide 2,2 mm a 0,5 mm y sin vías (antes 36 mm a 0,25 mm); más ancha no cabe junto a los pines de `U1`. Ver P19.
- [x] **P5. Ensanchar la entrada** (resuelto el 16 dic): `VIN_D` y `VIN_F` pasan de 0,25 mm a 1,0 mm (0,8 mm en tres tramos cortos) en casi todo el recorrido. Excepción: ≈ 5,6 mm de `VIN_D` en B entre `D1.1` y la vía de (90,0; 92,8) (0,4–0,5 mm; el 17 dic se quitó el desvío redundante hacia `D2.1`, que ahora cuelga de esa vía con un tramo de 0,5 mm), porque pasa entre los pads de `F1` y `D1` y no cabe más con 0,5 mm de separación sin mover alguno; y los 0,94 mm de la vía de `R1.1` a `D1.1` (0,25 mm, junto a `EN`). Ampliar eso exigiría mover `F1` o `D1`.
- [x] **P6. Ensanchar `+5V`** (resuelto el 16 dic): ahora 0,5 mm.
- [ ] **P7. Aislamiento de la entrada:** el 16 dic quedan 6 separaciones de `VIN` < 0,5 mm (antes 22) y ninguna de `SW`: `EN` contra la vía de `R1.1` y contra `D1.1` (0,26 mm) y contra el pad de `R1` (0,30 mm); `A1` contra el pad del tornillo `+V` (0,375 mm, ver P22); pad 2 de `F1` contra GND en B (pista, otra pista y vía, 0,35–0,375 mm). **17 dic:** la regla de ancho mínimo (0,5 mm en las redes de entrada y `SW`) marca 2 tramos estrechos de `VIN_D` en B: 0,4 mm de (90; 90) a (88; 88) y 0,25 mm de la vía de (86,25; 87,34) a `D1.1`; ambos dependen de la separación con `EN`.
- [x] **P8. Pad de `C5` sobre el borde** de la placa: resuelto (8 dic).
- [x] **P9. Separación entre `U3` y la pista de +3,3 V:** resuelto (8 dic).
- [x] **P10. Tramo suelto en `BST`:** resuelto (8 dic).
- [x] **P11. `TP2` y `TP3`** (resuelto el 17 dic): se quitaron del esquemático con su cable y su etiqueta, porque la pantalla tapa la placa. `+5V` se mide en los pads de `C8` y `+3,3 V` en los de `C9` o `C10`. `TP1` (`IO8`) se queda. `R9` se borró el 15 dic: `J7` pin 2 queda sin conectar.
- [x] **P12. Nombres de los tornillos** (resuelto el 17 dic): las huellas del PCB `+V` y `GND` se renombraron `J1` y `J2` (como en el esquemático, con la referencia oculta); los rótulos "+V" y "GND" siguen en la serigrafía de la cara F como texto suelto. El DRC con paridad pasó de 6 avisos a 0.
- [ ] **P13. Masas de la cara B** (8 dic): zonas `GND_B_potencia` y `GND_B_C16` en B.Cu con prioridad y conexión sólida; el resto de la cara sigue en +3,3 V. `C16` tiene ya 4 vías (3 nuevas junto a su pad 2). `C4` ya está en la cara de `U1`, junto a `VIN` y GND (ver P15), con lo que su punto queda resuelto. La zona `GND_B` (en realidad +3,3 V) se renombró `3V3_B` el 17 dic. **Falta:** la masa de la cara B sigue siendo una red de unas 40 pistas de 0,25 mm que parten el plano de +3,3 V; los pines GND de `U3` (pads 1 y 3) y los condensadores de la fila de `AD1`–`AD4` vuelven por pistas finas. Revisar si caben puentes de masa más anchos o un parche de GND bajo `U3`.
- [ ] **P14. Vías dentro de pads SMD** (10 dic; revisado el 16 dic): quedaban 14 vías distintas dentro de pads (la lista antigua contaba 19). **16 dic:** 9 movidas junto a su pad con una pista corta (`D4.1`, `D5.1`, `C1.2`, `C13.2`, `C13.1`, `D3.1`, `U2.5`, `D2.1` y la de `FB` de `U1.5`/`R4.2`). **Quedan 5 sin hueco** (la zona está demasiado apretada): la vía de `VIN_D` bajo `R1.1`/`D1.1` (rodeada por `EN` y pads de `VIN_D`), `C2.2` (GND; bloquea la pista `VIN_F` en B y el pad `F1.2`) y, en la fila de condensadores del ADS1115, `C12.1` (`AD1`), `C14.1` (`AD3`) y `C12.2` (GND). Opciones: pedir a PCBWay vías rellenas y tapadas (coste extra), rehacer esa fila, o dejarlas (riesgo de que el estaño se vaya por la vía).
- [ ] **P15. Colocación de `C4`.** **16 dic, resuelto en gran parte:** `C4` pasó a la cara F, a la izquierda de `U1`, en (86,825; 85,0) girado 90°: su pad `VIN_D` queda a 0,2 mm del pin 2 y su pad GND a unos 1 mm del pin 1, unidos por una pista de 0,5 mm y otra de masa de 0,3 mm (lazo de ≈ 11 mm con vía → 1,7 mm). `C7` ocupa su antiguo sitio en B (93,6; 85,1). **Queda:** `C2`/`C3` (1210) siguen a ≈ 12 mm de `VIN` por la cara B; dos solapes de contorno de `C4` (con `U1` y con `R1`, pads a 0,19–0,2 mm: confirmar el montaje con el fabricante).
- [ ] **P16. Conectores de la pantalla verticales** (8 dic): cambiados en esquemático, PCB y generador. `J8` = `Molex_PicoBlade_53398-0271` (1,25 mm, antes era SH de 1,0 mm por error); `J7` = `JST_SH_BM04B-SRSS-TB` (1,0 mm). Redes sin cambios. Colocados por el usuario: `J8` en (111,75; 86,75), `J7` en (112,97; 112,47). `SCL` y `SDA` de `J7` ya están enruteadas (DRC sin conexiones abiertas, 17 dic). **Falta:** **medir en la pantalla el paso de `J7`** (primer a último pin: 3,0 mm = 1,0 mm; 3,75 mm = 1,25 mm); comprobar con el multímetro si los cables son directos antes de conectar la pantalla. Cables: [MX1.25 2 pines](https://es.aliexpress.com/item/1005007277110532.html) y [SH1.0 4 pines](https://es.aliexpress.com/item/1005007277314092.html), opción de doble cabeza.
- [ ] **P17. Buzzer directo** (10 dic): `BZ1` = Murata `PKLCS1212E4001-R1` (piezo pasivo, PWM de 4 kHz) entre `IO8` y GND; quitados `Q1`, `R7`, `R8`. Colocado por el usuario en (111,75; 101,5), cara F, y `TP1` movido a (120; 101). `IO8` y GND conectados (P1b, 15 dic). **Pendiente:** confirmar el patrón de pads con la hoja de Murata y avisar al cliente del cambio de firmware.
- [x] **P18. `C10` y `C11` intercambiados** (resuelto el 15 dic): como son de la misma red, se intercambiaron los valores en lugar de las posiciones. Ahora `C10` = 100 nF (junto a `U3`) y `C11` = 1 µF X7R 16 V (junto a `U2`), sin tocar el enrutado.
- [ ] **P19. Lazo del buck largo** (10 dic): `SW` medía 36 mm a 0,25 mm; `L1` estaba a 13,7 mm del pin `SW` de `U1` y en la otra cara; `C8` (salida) a 15,8 mm de `L1`; `C2`/`C3` a 8–10 mm de `VIN`. **16 dic, parte resuelta:** `L1` pasó a la cara F en (99,2; 88,4), entre las arandelas de `J3` y `J4` (que se separaron a (100; 82,0) y (100; 94,8)); `C5` junto a `U1` en (95,65; 86,0); `C8` en la cara B bajo el pad +5 V de `L1`. `SW` mide ahora 2,2 mm a 0,5 mm, sin vías; `BST` 0,3 mm; +5 V a 0,5 mm. **Lazo de entrada (16 dic):** `C4` junto a `U1` en la cara F y `C7` en B (93,6; 85,1); `RIPPLE` baja de ≈ 23 mm a 0,6 mm y `FB` a 0,8 mm; desaparecen el alivio térmico de `R6` y dos separaciones de `VIN_F`/`VIN_D` (DRC 21 → 20 violaciones reales, 0 conexiones abiertas; ver P15). **Queda:** `C2`/`C3` lejos de `VIN` (≈ 12 mm); el pad `SW` de `L1` pasa sobre `R4`/`R5`/`C7` (red `FB`) en la cara B; el patrón de pads de `L1` contra la hoja de Sunlord, **por verificar**; verificar con un terminal real que el cuerpo de `L1` (5 × 5 mm) cabe entre las arandelas (solapes de contorno con `J3`, `J4` ya resueltos al separarlas; quedan los de `C5` con `U1` y `L1`, y `C3` con `L1`); texto de `J3` recortado por el borde (silk); el pad `FB` de `C7` queda bajo el pin `SW` de `U1` en B (acoplo estimado ≈ 15 fF, por verificar en banco).
- [x] **P20. Pad térmico de `U1`** (resuelto el 17 dic): huella nueva `fusilera:LM5164DDA_DDA0008B` con las cotas del datasheet de TI (SNVSAU4D, DDA0008B): pads de señal 1,55 × 0,6 mm a ±2,7 mm y pad térmico 2,71 × 3,4 mm (antes 1,6 × 0,6 a ±2,65 y 2,41 × 3,1 mm, de ST), unido a la masa con unión sólida; 5 vías GND de 0,6/0,3 mm en la mitad superior del pad, que enlazan con `GND_B_potencia` en la cara B. Pasta en 4 ventanas de 1,05 × 1,35 mm. **Por verificar:** pedir a PCBWay vías tapadas o rellenas (dos ventanas de pasta cubren vías, y la máscara del pad las deja abiertas en F); confirmar que su plantilla respeta las ventanas. Estas vías son la excepción buscada de P14. `generar_reloj_carro.py` sigue con la huella antigua (el PCB está enrutado a mano: no regenerar).
- [x] **P21. Zonas sin rellenar al guardar** (resuelto el 17 dic): el relleno que guardé por script no respetaba las reglas de `.kicad_dru` (78 violaciones sin rellenar, 59 de ellas de separación de zona); tras rellenar en KiCad (`B`) y guardar, el DRC con paridad da **19 violaciones tanto sin como con `--refill-zones`**, 0 conexiones abiertas. **Repetir en cada cambio:** los scripts no cargan las reglas, así que tras cualquier edición por script hay que abrir el PCB, pulsar `B`, guardar y comprobar con `kicad-cli pcb drc` **sin** `--refill-zones` (debe dar lo mismo que con él). `herramientas/exportar_pcbway.py` y `kicad-cli pcb export` no rellenan por sí solos.
- [x] **P22. `VIN_BORNE` junto a una pista de `A1`** (resuelto el 17 dic): la pista vertical de `A1` en la cara F (x = 86,2 mm) pasaba a 0,375 mm del pad del tornillo `+V` (exige 0,5 mm). Se hizo un desvío de 0,2 mm hacia el este solo entre y = 93,6 y 96,0 mm (ahora x = 86,4 mm, a ≈ 0,575 mm del pad). Desplazar toda la vertical choca con la pista y la vía de `A2` (cortocircuito).

## Comprobaciones mecánicas

- [ ] **M1.** La base de `C16` queda a ≈ 0,75 mm de una arandela de 7 mm en `J4` y `J5`: confirmar que la tuerca cabe si va en la cara B.
- [x] **M2.** Signo `+` de `C16` sobre el pad de `J5`: resuelto al mover los tornillos (8 dic).
- [x] **M3.** Cobre de las zonas separado ≥ 1 mm de los pads de los tornillos que no son GND (reglas en `.kicad_dru`).

## Por verificar (eléctrico)

- [ ] I²t del fusible `F1` (propuesta `0468002.NR`) frente al pico de carga de `C16` (≈ 0,35 A²s estimados a 32 V).
- [ ] LM5164 dando 5 V con la entrada en ≈ 6,1 V; máximo del pin `EN` y tiempo mínimo de encendido a 32 V.
- [ ] Arranque del motor medido en el carro.
- [ ] Alimentación de la pantalla por su conector de batería (IP5306) en banco, y polaridad de `J8` con el multímetro.
- [ ] Patrón de pads del inductor `L1` (Sunlord `SWPA5040S220MT`, LCSC C68434, 22 µH, Isat 1,9 A) frente a la huella actual `L_Changjiang_FNR5040S`: no se pudo leer la hoja del fabricante.

## Revisión profunda (15 dic)

Informe unificado en [revision/INFORME.md](revision/INFORME.md). Decisiones del 15 dic: entradas A1–A4 flexibles; consumo permanente aceptado; sin load dump formal (se mantiene el `SMAJ33A`); sin `Rdn`, sin carga de 1 kΩ y sin resistencia en serie de `C16`; los 5 V irán al USB-C de la pantalla.

**Paso 1 (esquemático/BOM, aplicado):** `C1` 22 µF 63 V (`EEE-FK1J220XP`, misma huella); `L1` Sunlord `SWPA5040S220MT`; `C10`/`C11` con los valores intercambiados; `C6` 1 nF X7R 50 V; `C9` y `C11` 1 µF X7R 16 V; `D3` `BZT52C3V9`; `R9` borrada y `J7` pin 2 sin conectar.

## Estado de los hallazgos del informe (revisado el 17 dic)

`Resuelto` = comprobado en el PCB o el esquemático actuales; `Aceptado` = decisión del 15 dic de no cambiarlo; `Parcial` y `Abierto` = queda trabajo (ver el punto P que se indica).

| ID | Estado | Detalle |
|---|---|---|
| R-01 | Resuelto | `C16` con GND (4 vías del parche `GND_B_C16`). |
| R-02 | Resuelto | `BZ1` con GND (P1b). |
| R-03 | Resuelto | `C9` con GND (P1b). |
| R-04 | Resuelto | `D4` pin 2 (+3,3 V) conectado (P1b). |
| R-05 | Resuelto | `SDA` ya no se pisa y el relleno guardado (17 dic) respeta las reglas del `.kicad_dru`: DRC sin y con relleno idénticos (P21). |
| R-06 | Resuelto | El tornillo `GND` ya no depende de una pista de 0,25 mm: el plano `GND_F` rodea su pad (23 de 24 puntos del anillo). |
| R-07 | Resuelto salvo `C2`/`C3` | `SW` 2,2 mm, `VIN`→`C4` 1,7 mm, bootstrap 0,3 mm, `U1` con 5 vías térmicas; `C2`/`C3` siguen a ≈ 12 mm (P15, P19). |
| R-08 | Resuelto | Ninguna pista ni vía de otra red cae bajo las arandelas de 7 mm. |
| D-01 | Abierto (cliente) | `R12`–`R15` siguen en "10k (cambiar)": hay que fijar `Rup` por canal según los sensores. |
| D-02 | Aceptado | Sin carga de 1 kΩ (decisión 15 dic). |
| D-03 | Abierto | Depende de D-01 (potencia de `Rup` y del zener). |
| D-04 | Aceptado | Sin load dump formal; se mantiene el `SMAJ33A`. |
| D-05 | Aceptado | Sin resistencia en serie de `C16`; el I²t de `F1` sigue por verificar. |
| D-06 | Aceptado | Consumo permanente aceptado. |
| D-07 | Parcial | `L1` cambiado a Sunlord `SWPA5040S220MT` (Isat 1,9 A); la huella `L_Changjiang_FNR5040S` sigue por verificar. |
| D-08 | Resuelto | `C1` 22 µF 63 V (`EEE-FK1J220XP`, misma huella 6,3 × 7,7). |
| D-09 | Aceptado | `R2` sigue en 300 kΩ; probar el arranque del motor. |
| D-10 | Abierto | Avisar al cliente: ADS1115 con I²C por software en el ESP32-C3. |
| D-11 | Abierto | Documentar la medida no ratiométrica y la calibración de un punto. |
| D-12 | Abierto | Documentar el cableado de la masa de la sonda al borne `GND`. |
| D-13 | Resuelto | `C10`/`C11` (P18). |
| D-14 | Abierto | Fusible de arnés en la instalación; `C3` (1210) queda a 0,31 mm de la arandela de `J4` (`C2`, a 3,6 mm). |
| D-15 | Abierto | Piezas pesadas en ambas caras (`C16` en B; `BZ1`, `C1` en F): pegamento o moverlas. |
| D-16 | Resuelto | Huella de TI con vías térmicas (P20). |
| D-17 | Resuelto | Anchos hechos (`VIN` 1,0 mm, `SW` y `+5V` 0,5 mm) y regla `ancho_minimo_potencia` (0,5 mm, aviso) en `.kicad_dru`; marca 2 tramos de `VIN_D` que se arreglan con P7. |
| D-18 | Abierto | No revisado: distancia de `SW`/`VIN_D` a las señales analógicas e I²C. |
| D-19 | Abierto | Cobre a 0,3 mm del borde, sin fiduciales ni panelizado definido. |
| D-20 | Parcial | 9 de 14 vías sacadas de los pads; quedan 5 (P14). |
| D-21 | Parcial | `A1` separada del pad `+V` (P22); queda `F1.2` a 0,35 mm de GND y las arandelas `+V`–`GND` a 3,0 mm (P7). |
| D-22 | Resuelto | `R9` borrada, `TP2`/`TP3` quitados del esquemático y tornillos `J1`/`J2` con el mismo nombre en esquemático y PCB (P11, P12). |
| D-23 | Resuelto | `D3` = `BZT52C3V9`; `C6`, `C9`, `C11`, `C10` y `C12`–`C15` con X7R (100 nF a 50 V). La referencia concreta de JLCPCB queda por verificar en el BOM. |
| D-24 | Abierto | Otros: ESD en bornes, GPIO21/GPIO8, `C8` con DC-bias, serigrafía incompleta. |
