# Pendientes del PCB del reloj-carro

Hallazgos de la revisión del 1 dic 2026, para trabajarlos uno a uno. `[x]` = resuelto. El detalle del circuito está en [recorrido-circuito.md](recorrido-circuito.md).

## En trabajo

- [x] **P1. Zonas de masa en las dos caras** (1 dic): `GND_F` y `GND_B`, separación 0,3 mm, alivios térmicos 0,3 / 0,5 mm. Reglas en `reloj-carro.kicad_dru`: las zonas quedan a ≥ 0,5 mm de las redes `VIN` y a ≥ 1 mm de los pads de los tornillos y de las `Rup` (`A1`…`A4`, entrada). Conexiones abiertas: 46 → 29.
- [ ] **P1b. Unir los planos con vías de masa.** Quedan 11 conexiones abiertas de GND: trozos de las dos zonas sin unir entre sí y pads sueltos (`U3` pin 3, pad térmico de `U1` con `R2`, `C4`, `D3`).
- [ ] **P1c. Cinco alivios térmicos con un solo radio** (error del DRC): `R5`, `C4`, `C13`, `U2` y `D3`, pad 2.
- [ ] **P2. Conectar `C16` en el esquemático** (pin 1 a `VIN_D`, pin 2 a GND). En el PCB sus pads ya tienen red: actualizar el PCB desde el esquemático antes de conectarlo se las quitaría.
- [ ] **P3. Clases de red.** Los patrones del proyecto vienen de la slave (`/VBB`, `+12V`, `Net-(U6-SW)`…) y no casan con las redes del reloj (`/VIN_BORNE`, `/VIN_F`, `/VIN_D`, `/SW`), por eso se rutean a 0,25 mm. Corregir los patrones antes de ensanchar.
- [ ] **P4. Ensanchar y acortar `SW`** (hoy 0,25 mm y 31,6 mm en total): lo más corta y ancha posible (≥ 1 mm). Es la más importante por ruido.
- [ ] **P5. Ensanchar la entrada:** `VIN_D` (0,25 mm, 56 mm en total) y `VIN_F` (0,25 mm) a ≥ 1 mm, como `VIN_BORNE`.
- [ ] **P6. Ensanchar `+5V`** (0,25 mm) a ≥ 0,5 mm.
- [ ] **P7. Aislamiento de la entrada:** 21 puntos con las redes `VIN` a menos de 0,5 mm de otras (los más cercanos a 0,2 mm, junto a `+5V`, `EN` y en `D1`).
- [ ] **P8. Pad de `C5` sobre el borde** de la placa (error del DRC).
- [ ] **P9. Separación entre `U3` y una pista de +3,3 V** (0,175 mm frente a 0,2 mm).
- [ ] **P10. Tramo suelto en `BST`.**
- [ ] **P11. `R9`, `TP2` y `TP3`** están en el esquemático y no en el PCB. Decidir si se quitan del esquemático o vuelven al PCB (`R9` es la vía alternativa para alimentar la pantalla en banco; `TP2` mide +5 V).
- [ ] **P12. Nombres de los tornillos:** en el PCB `J1`/`J2` se llaman `+V`/`GND` y el DRC con paridad marca huellas faltantes y sobrantes.

## Comprobaciones mecánicas

- [ ] **M1.** La base de `C16` queda a ≈ 0,75 mm de una arandela de 7 mm en `J4` y `J5`: confirmar que la tuerca cabe si va en la cara B.
- [ ] **M2.** El signo `+` de la serigrafía de `C16` cae sobre el pad de `J5`.
- [ ] **M3.** Terminales de ojo de los tornillos sobre los planos de masa: la máscara no aísla de forma fiable bajo una arandela; mantener el cobre de GND separado de los pads de los otros tornillos.

## Por verificar (eléctrico)

- [ ] I²t del fusible `F1` (propuesta `0468002.NR`) frente al pico de carga de `C16` (≈ 0,35 A²s estimados a 32 V).
- [ ] LM5164 dando 5 V con la entrada en ≈ 6,1 V; máximo del pin `EN` y tiempo mínimo de encendido a 32 V.
- [ ] Arranque del motor medido en el carro.
- [ ] Alimentación de la pantalla por su conector de batería (IP5306) en banco, y polaridad de `J8` con el multímetro.
- [ ] Huellas provisionales: buzzer e inductor `L1`.
