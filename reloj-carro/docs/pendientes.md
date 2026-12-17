# Pendientes del PCB del reloj-carro

Hallazgos de la revisión del 1 dic 2026, para trabajarlos uno a uno. `[x]` = resuelto. El detalle del circuito está en [recorrido-circuito.md](recorrido-circuito.md).

## En trabajo

- [x] **P0a. Diámetro de 44 mm:** intencional (confirmado el 8 dic). Actualizados `concepto.md` y el generador.
- [x] **P0b. Zona de la cara B en +3,3 V:** decisión del usuario (8 dic). La zona conserva el nombre `GND_B`; conviene renombrarla (p. ej. `3V3_B`). Ver P13 por sus efectos en la masa.
- [x] **P1. Zonas de masa en las dos caras** (1 dic): `GND_F` y `GND_B`, separación 0,3 mm, alivios térmicos 0,3 / 0,5 mm. Reglas en `reloj-carro.kicad_dru`: las zonas quedan a ≥ 0,5 mm de las redes `VIN` y a ≥ 1 mm de los pads de los tornillos y de las `Rup` (`A1`…`A4`, entrada). Conexiones abiertas: 46 → 29.
- [ ] **P1b. Conexiones y vías sueltas.** **15 dic:** cerradas `C16`, `BZ1` y `C9` (antes sin masa): 4 vías de masa del parche `GND_B_C16` a `GND_F` en (113,5; 97,5), (115,75; 98,25), (116,25; 104,25) y (113,5; 103,5); `BZ1` por la franja de masa de F, una vía en (102,35; 110,25) y una pista en B hasta la pista de GND de (105,6; 111,7); `C9` por un puente en B entre las dos franjas de F, con vías en (108,5; 94,5) y (106,0; 94,5). El retorno de `C9` es largo (≈ 25 mm): conviene moverlo junto a `U2` al rehacer el lazo del buck. **16 dic:** `D4` pin 2 (+3,3 V) conectado a mano por la cara F con 2 vías, y `SW` terminada (ver P19): ya no quedan conexiones abiertas. **Antes quedaban:** SCL y SDA de `J7`, `D6` pad 1 con `J8` pad 1; vías sueltas de GND en (97,2; 114,0) y (95,2; 118,0), de +3,3 V en (85,2; 101,0) y de SDA en (110,2; 110,1). **Importante:** una pista en la cara B en (106,7; 104,0)→(112,6; 104,0) parte la zona de +3,3 V y deja `D5`/`D6`/`D7` sin alimentación: no hacerla.
- [ ] **P1c. Alivios térmicos con un solo radio:** quedan 2, `C13` y `U2` pad 2.
- [x] **P2. `C16` conectado en el esquemático** (8 dic): pin 1 a `VIN_D`, pin 2 a GND. El DRC con paridad ya no marca conflicto de redes.
- [x] **P3. Clases de red** (8 dic): `Entrada_Logica` (1 mm, separación 0,5) para `VIN_BORNE`, `VIN_F` y `VIN_D`; `Conmutacion` (1 mm, 0,25) para `SW`; `Potencia_5V_3V3` (0,5 mm) para `+5V` y `+3.3V`. El generador las aplica y ya no sobrescribe un `.kicad_dru` existente.
- [x] **P4. Ensanchar y acortar `SW`** (resuelto el 16 dic): `SW` mide 2,2 mm a 0,5 mm y sin vías (antes 36 mm a 0,25 mm); más ancha no cabe junto a los pines de `U1`. Ver P19.
- [x] **P5. Ensanchar la entrada** (resuelto el 16 dic): `VIN_D` y `VIN_F` pasan de 0,25 mm a 1,0 mm (0,8 mm en tres tramos cortos) en casi todo el recorrido. Excepción: 7 mm de `VIN_D` en B entre `D1.1` y `D2.1` (0,3–0,5 mm), porque pasa entre los pads de `F1` y `D1` y no cabe más con 0,5 mm de separación sin mover alguno; y los 0,94 mm de la vía de `R1.1` a `D1.1` (0,25 mm, junto a `EN`). Ampliar eso exigiría mover `F1` o `D1`.
- [x] **P6. Ensanchar `+5V`** (resuelto el 16 dic): ahora 0,5 mm.
- [ ] **P7. Aislamiento de la entrada:** el 16 dic quedan 6 separaciones de `VIN` < 0,5 mm (antes 22) y ninguna de `SW`: `EN` contra la vía de `R1.1` y contra `D1.1` (0,26 mm) y contra el pad de `R1` (0,30 mm); `A1` contra el pad del tornillo `+V` (0,375 mm, ver P22); pad 2 de `F1` contra GND en B (pista, otra pista y vía, 0,35–0,375 mm).
- [x] **P8. Pad de `C5` sobre el borde** de la placa: resuelto (8 dic).
- [x] **P9. Separación entre `U3` y la pista de +3,3 V:** resuelto (8 dic).
- [x] **P10. Tramo suelto en `BST`:** resuelto (8 dic).
- [ ] **P11. `TP2` y `TP3`** están en el esquemático y no en el PCB. Decidir si se quitan del esquemático o vuelven al PCB (`TP2` mide +5 V). `R9` se borró el 15 dic (paso 1 de la revisión): `J7` pin 2 queda sin conectar.
- [ ] **P12. Nombres de los tornillos:** en el PCB `J1`/`J2` se llaman `+V`/`GND` y el DRC con paridad marca huellas faltantes y sobrantes.
- [ ] **P13. Masas de la cara B** (8 dic): zonas `GND_B_potencia` y `GND_B_C16` en B.Cu con prioridad y conexión sólida; el resto de la cara sigue en +3,3 V. `C16` tiene ya 4 vías (3 nuevas junto a su pad 2). Falta: **`C4` no admite más vías donde está**, porque en la cara F, justo encima, están `U1` (pines 6 a 8, con `SW`) y `R3`; para mejorar su lazo hay que moverlo, idealmente a la cara de `U1` junto a `VIN` y GND (ver P15). Las pistas de B parten el parche; `U3` pad 3 sigue con pista y vía a 5,7 mm.
- [ ] **P14. 19 vías dentro de pads SMD** (10 dic): `U1.5`, `U2.5`, `C1.2`, `C2.2`, `C5.1`, `C8.2`, `C12`, `C13`, `C14.1`, `R1.1`, `R4.2`, `R5.2`, `D1.1`, `D2.1`, `D3.1`, `D4.1`, `D5.1`. Con ensamblaje, el estaño se va por la vía salvo que se pidan rellenas y tapadas. Sacarlas del pad.
- [ ] **P15. Colocación de `C4`.** **16 dic, resuelto en gran parte:** `C4` pasó a la cara F, a la izquierda de `U1`, en (86,825; 85,0) girado 90°: su pad `VIN_D` queda a 0,2 mm del pin 2 y su pad GND a unos 1 mm del pin 1, unidos por una pista de 0,5 mm y otra de masa de 0,3 mm (lazo de ≈ 11 mm con vía → 1,7 mm). `C7` ocupa su antiguo sitio en B (93,6; 85,1). **Queda:** `C2`/`C3` (1210) siguen a ≈ 12 mm de `VIN` por la cara B; dos solapes de contorno de `C4` (con `U1` y con `R1`, pads a 0,19–0,2 mm: confirmar el montaje con el fabricante).
- [ ] **P16. Conectores de la pantalla verticales** (8 dic): cambiados en esquemático, PCB y generador. `J8` = `Molex_PicoBlade_53398-0271` (1,25 mm, antes era SH de 1,0 mm por error); `J7` = `JST_SH_BM04B-SRSS-TB` (1,0 mm). Redes sin cambios. Colocados por el usuario: `J8` en (111,75; 86,75), `J7` en (112,97; 112,47). Falta: rutear SCL y SDA de `J7` (hay una pista y una vía sueltas de SDA); **medir en la pantalla el paso de `J7`** (primer a último pin: 3,0 mm = 1,0 mm; 3,75 mm = 1,25 mm); comprobar con el multímetro si los cables son directos antes de conectar la pantalla. Cables: [MX1.25 2 pines](https://es.aliexpress.com/item/1005007277110532.html) y [SH1.0 4 pines](https://es.aliexpress.com/item/1005007277314092.html), opción de doble cabeza.
- [ ] **P17. Buzzer directo** (10 dic): `BZ1` = Murata `PKLCS1212E4001-R1` (piezo pasivo, PWM de 4 kHz) entre `IO8` y GND; quitados `Q1`, `R7`, `R8`. Colocado por el usuario en (111,75; 101,5), cara F, y `TP1` movido a (120; 101). `IO8` bien conectado; **falta unir su GND** (ver P1b). Pendiente: confirmar el patrón de pads con la hoja de Murata y avisar al cliente del cambio de firmware.
- [x] **P18. `C10` y `C11` intercambiados** (resuelto el 15 dic): como son de la misma red, se intercambiaron los valores en lugar de las posiciones. Ahora `C10` = 100 nF (junto a `U3`) y `C11` = 1 µF X7R 16 V (junto a `U2`), sin tocar el enrutado.
- [ ] **P19. Lazo del buck largo** (10 dic): `SW` medía 36 mm a 0,25 mm; `L1` estaba a 13,7 mm del pin `SW` de `U1` y en la otra cara; `C8` (salida) a 15,8 mm de `L1`; `C2`/`C3` a 8–10 mm de `VIN`. **16 dic, parte resuelta:** `L1` pasó a la cara F en (99,2; 88,4), entre las arandelas de `J3` y `J4` (que se separaron a (100; 82,0) y (100; 94,8)); `C5` junto a `U1` en (95,65; 86,0); `C8` en la cara B bajo el pad +5 V de `L1`. `SW` mide ahora 2,2 mm a 0,5 mm, sin vías; `BST` 0,3 mm; +5 V a 0,5 mm. **Lazo de entrada (16 dic):** `C4` junto a `U1` en la cara F y `C7` en B (93,6; 85,1); `RIPPLE` baja de ≈ 23 mm a 0,6 mm y `FB` a 0,8 mm; desaparecen el alivio térmico de `R6` y dos separaciones de `VIN_F`/`VIN_D` (DRC 21 → 20 violaciones reales, 0 conexiones abiertas; ver P15). **Queda:** `C2`/`C3` lejos de `VIN` (≈ 12 mm); el pad `SW` de `L1` pasa sobre `R4`/`R5`/`C7` (red `FB`) en la cara B; el patrón de pads de `L1` contra la hoja de Sunlord, **por verificar**; verificar con un terminal real que el cuerpo de `L1` (5 × 5 mm) cabe entre las arandelas (solapes de contorno con `J3`, `J4` ya resueltos al separarlas; quedan los de `C5` con `U1` y `L1`, y `C3` con `L1`); texto de `J3` recortado por el borde (silk); el pad `FB` de `C7` queda bajo el pin `SW` de `U1` en B (acoplo estimado ≈ 15 fF, por verificar en banco).
- [ ] **P20. Pad térmico de `U1` sin vías** (10 dic): conectado por el plano de la cara F, pero sin vías a la otra cara. Con la carga real (≈ 0,5 W) basta; conviene poner 2–4 vías si cabe.
- [ ] **P21. Zonas sin rellenar al guardar** (10 dic): el DRC da 39 avisos con las zonas guardadas y 51 tras rellenarlas. Pulsar `B` antes de guardar y antes de exportar gerbers; si no, el cobre exportado no corresponde al diseño.
- [ ] **P22. `VIN_BORNE` junto a una pista de `A1`** (10 dic): a menos de 0,5 mm. Separarlas: un cortocircuito pondría la batería en la entrada analógica (la protege `Rs`, pero conviene evitarlo).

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

**Pendiente de la revisión:** huella de `U1` (TI `DDA0008B`, con vías térmicas); sustituir `J8` por la salida de 5 V al USB-C (diodo ideal, TVS, 56 kΩ en CC en el cable); conexiones abiertas `R-01`…`R-04` (`C16`, `BZ1`, `C9`, `D4`); masa del tornillo `GND` por una pista de 0,25 mm; lazo del buck; pistas bajo las arandelas; cobre al borde, fiduciales y panelizado; rellenar zonas antes de guardar.
