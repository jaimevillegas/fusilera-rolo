# Pendientes del PCB del reloj-carro

Hallazgos de la revisión del 1 dic 2026, para trabajarlos uno a uno. `[x]` = resuelto. El detalle del circuito está en [recorrido-circuito.md](recorrido-circuito.md).

## En trabajo

- [x] **P0a. Diámetro de 44 mm:** intencional (confirmado el 8 dic). Actualizados `concepto.md` y el generador.
- [x] **P0b. Zona de la cara B en +3,3 V:** decisión del usuario (8 dic). La zona conserva el nombre `GND_B`; conviene renombrarla (p. ej. `3V3_B`). Ver P13 por sus efectos en la masa.
- [x] **P1. Zonas de masa en las dos caras** (1 dic): `GND_F` y `GND_B`, separación 0,3 mm, alivios térmicos 0,3 / 0,5 mm. Reglas en `reloj-carro.kicad_dru`: las zonas quedan a ≥ 0,5 mm de las redes `VIN` y a ≥ 1 mm de los pads de los tornillos y de las `Rup` (`A1`…`A4`, entrada). Conexiones abiertas: 46 → 29.
- [ ] **P1b. Conexiones y vías sueltas** (10 dic): 5 abiertas, de ellas SCL y SDA de `J7`, `D6` pad 1 (GND) y la isla de +3,3 V de la cara B; vías sueltas de GND en (113,25; 89,75), (97,2; 114,0) y (95,2; 118,0), de +3,3 V en (85,2; 101,0) y de SDA en (110,2; 110,1).
- [ ] **P1c. Alivios térmicos con un solo radio:** quedan 2, `C13` y `U2` pad 2.
- [x] **P2. `C16` conectado en el esquemático** (8 dic): pin 1 a `VIN_D`, pin 2 a GND. El DRC con paridad ya no marca conflicto de redes.
- [x] **P3. Clases de red** (8 dic): `Entrada_Logica` (1 mm, separación 0,5) para `VIN_BORNE`, `VIN_F` y `VIN_D`; `Conmutacion` (1 mm, 0,25) para `SW`; `Potencia_5V_3V3` (0,5 mm) para `+5V` y `+3.3V`. El generador las aplica y ya no sobrescribe un `.kicad_dru` existente.
- [ ] **P4. Ensanchar y acortar `SW`** (8 dic: 0,25 mm y 36 mm en total, más larga que antes): lo más corta y ancha posible (≥ 1 mm). Es la más importante por ruido.
- [ ] **P5. Ensanchar la entrada:** `VIN_D` (0,25 mm, 52 mm en total) y `VIN_F` (0,25 mm) a ≥ 1 mm, como `VIN_BORNE`.
- [ ] **P6. Ensanchar `+5V`** (0,25 mm, 71 mm en total) a ≥ 0,5 mm.
- [ ] **P7. Aislamiento de la entrada:** desde el 8 dic el DRC lo marca como error: 22 separaciones de `VIN` (< 0,5 mm) y 20 de `SW` (< 0,25 mm). Se corrigen al rerutear (P4, P5); cerca de `U1` habrá que estrechar la pista de 1 mm.
- [x] **P8. Pad de `C5` sobre el borde** de la placa: resuelto (8 dic).
- [x] **P9. Separación entre `U3` y la pista de +3,3 V:** resuelto (8 dic).
- [x] **P10. Tramo suelto en `BST`:** resuelto (8 dic).
- [ ] **P11. `R9`, `TP2` y `TP3`** están en el esquemático y no en el PCB. Decidir si se quitan del esquemático o vuelven al PCB (`R9` es la vía alternativa para alimentar la pantalla en banco; `TP2` mide +5 V).
- [ ] **P12. Nombres de los tornillos:** en el PCB `J1`/`J2` se llaman `+V`/`GND` y el DRC con paridad marca huellas faltantes y sobrantes.
- [ ] **P13. Masas de la cara B** (8 dic): zonas `GND_B_potencia` y `GND_B_C16` en B.Cu con prioridad y conexión sólida; el resto de la cara sigue en +3,3 V. `C16` tiene ya 4 vías (3 nuevas junto a su pad 2). Falta: **`C4` no admite más vías donde está**, porque en la cara F, justo encima, están `U1` (pines 6 a 8, con `SW`) y `R3`; para mejorar su lazo hay que moverlo, idealmente a la cara de `U1` junto a `VIN` y GND (ver P15). Las pistas de B parten el parche; `U3` pad 3 sigue con pista y vía a 5,7 mm.
- [ ] **P14. 21 vías dentro de pads SMD** (`U1.5`, `U2.5`, `C1.2`, `C2.2`, `C5.1`, `C8.2`, `C12`, `C13`, `C14.1`, `R1.1`, `R4.2`, `R5.2`, `D1.1`, `D2.1`, `D3.1`, `D4.1`, `D5.1`, `Q1.2`, `J7.3`). Con ensamblaje, el estaño se va por la vía salvo que se pidan rellenas y tapadas (cuesta más). Sacarlas del pad.
- [ ] **P15. Colocación de `C4`.** Es el condensador del lazo rápido del buck y está en la cara contraria a `U1`, bajo `SW`. La hoja del LM5164 pide el cerámico de entrada lo más cerca posible de `VIN` y GND. Recolocarlo antes de ensanchar `SW` y la entrada.
- [ ] **P16. Conectores de la pantalla verticales** (8 dic): cambiados en esquemático, PCB y generador. `J8` = `Molex_PicoBlade_53398-0271` (1,25 mm, antes era SH de 1,0 mm por error); `J7` = `JST_SH_BM04B-SRSS-TB` (1,0 mm). Redes sin cambios. Colocados por el usuario: `J8` en (111,75; 86,75), `J7` en (112,97; 112,47). Falta: rutear SCL y SDA de `J7` (hay una pista y una vía sueltas de SDA); **medir en la pantalla el paso de `J7`** (primer a último pin: 3,0 mm = 1,0 mm; 3,75 mm = 1,25 mm); comprobar con el multímetro si los cables son directos antes de conectar la pantalla. Cables: [MX1.25 2 pines](https://es.aliexpress.com/item/1005007277110532.html) y [SH1.0 4 pines](https://es.aliexpress.com/item/1005007277314092.html), opción de doble cabeza.
- [ ] **P17. Buzzer directo** (10 dic): `BZ1` = Murata `PKLCS1212E4001-R1` (piezo pasivo, PWM de 4 kHz) entre `IO8` y GND; quitados `Q1`, `R7`, `R8` y el cobre de `BZ_B`/`BZ_N`. Falta: **colocar `BZ1`** (aparcado fuera del contorno en (136; 100), 12 × 12 mm frente a los 10,6 × 9,6 del anterior), unirlo a `TP1` (queda una pista suelta de `IO8`) y a GND; confirmar el patrón de pads con la hoja de Murata; avisar al cliente del cambio de firmware (PWM en lugar de nivel alto).

## Comprobaciones mecánicas

- [ ] **M1.** La base de `C16` queda a ≈ 0,75 mm de una arandela de 7 mm en `J4` y `J5`: confirmar que la tuerca cabe si va en la cara B.
- [x] **M2.** Signo `+` de `C16` sobre el pad de `J5`: resuelto al mover los tornillos (8 dic).
- [x] **M3.** Cobre de las zonas separado ≥ 1 mm de los pads de los tornillos que no son GND (reglas en `.kicad_dru`).

## Por verificar (eléctrico)

- [ ] I²t del fusible `F1` (propuesta `0468002.NR`) frente al pico de carga de `C16` (≈ 0,35 A²s estimados a 32 V).
- [ ] LM5164 dando 5 V con la entrada en ≈ 6,1 V; máximo del pin `EN` y tiempo mínimo de encendido a 32 V.
- [ ] Arranque del motor medido en el carro.
- [ ] Alimentación de la pantalla por su conector de batería (IP5306) en banco, y polaridad de `J8` con el multímetro.
- [ ] Huella provisional del inductor `L1`.
