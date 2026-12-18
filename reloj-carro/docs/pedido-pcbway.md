# Hoja de pedido a PCBWay (reloj-carro)

Preparada el 17 dic 2026. Los archivos se generan con `python3 herramientas/exportar_pcbway_reloj_carro.py` (carpeta nueva en `reloj-carro/fabricacion/`, ignorada por git): rellena las zonas con `kicad-cli` y el `.kicad_dru`, comprueba que el DRC es el esperado (4 solapes de contorno aceptados, 0 abiertas, 0 de paridad) y exporta gerbers, taladros, BOM y posiciones. Lo marcado **por verificar** no está confirmado.

## 1. Fabricación (formulario del pedido)

| Parámetro | Valor | Nota |
|---|---|---|
| Capas | 2 | |
| Forma | Circular, Ø 44,1 mm (contorno en `Edge.Cuts`) | Pedir panel; ver §3 |
| Espesor | 1,6 mm | Recomendado; el diseño no lo fija |
| Cobre exterior | 1 oz (35 µm) | Ancho y separación mínimos del diseño: 0,2 mm (PCBWay admite 5/6 mil en 1 oz) |
| Taladro mínimo | 0,3 mm (vías de 0,6 mm) | Anillo de 0,15 mm, el mínimo estándar de PCBWay |
| Acabado | Inmersión en oro (ENIG) | Recomendación mía por el paso de 0,5 mm de `U3` y el pad térmico de `U1`; **por verificar** si PCBWay lo aconseja |
| Máscara / serigrafía | Verde y blanca | Sin coste extra |
| Vías | Estándar, tapadas con máscara; **sin relleno** | P14 resuelto el 18 dic: ninguna vía queda dentro de un pad SMD (PCBWay pedía relleno, más de 100 USD, si las había) |
| Tolerancia de contorno | ±0,2 mm (CNC) | |
| Cobre al borde | 0,3 mm (PCBWay pide 0,25 mm) | Margen de 0,05 mm |

## 2. Montaje (BOM y posiciones)

- `reloj-carro-BOM.csv`: 30 líneas, 43 componentes SMD (27 en F, 16 en B). `reloj-carro-referencias.md` lista cada referencia con su estado de verificación.
- `reloj-carro-posiciones.csv`: posiciones de KiCad (Y con signo de KiCad). Las rotaciones no se han corregido para el modelo de PCBWay: **por verificar en su revisión de ingeniería** (polaridad de `D1`–`D7`, `U1`–`U3`, `C1`, `C16`, `J7`, `J8`).
- **No se montan:** `R12`–`R15` (THT, DNP, valor por fijar según el sensor), los tornillos `J1`–`J6` (los pone el cliente), `TP1` y los fiduciales `FID1`–`FID4`. Hay que indicarlo en las notas del pedido.
- Montaje por las dos caras: `C16` (220 µF, 12,5 × 13,5 mm) queda en B y es pesada; pedir que se pegue o se suelde a mano si cae en el segundo reflujo (D-15).
- **Verificación del BOM (17 dic, con listados de distribuidores y páginas de los fabricantes; no se abrieron todas las hojas de datos):**
  - **Listadas y coincidentes:** `C1` (`EEE-FK1J220XP`, 22 µF 63 V, 6,3 × 7,7 mm), `C16` (`EEE-FK1J221AQ`, 220 µF 63 V, 12,5 × 13,5 mm), `C5`, `C6`, `C8`, `C9`/`C11`, `C10`/`C12`–`C15`, `D2` (`SMAJ33A`), `D3` (`BZT52C3V9-7-F`), `D4`–`D7`, `J7` (`BM04B-SRSS-TB(LF)(SN)`, entrada superior como la huella vertical), `J8` (`53398-0271`), `U1`, `U2`, `U3` y `R16`–`R19` (10 k).
  - **Cambio de pieza — `D1` (hecho):** el `SS26` de Vishay es DO-214AA (SMB) y no cabe en la huella `D_SMA` (pads de 2,5 × 1,8 mm a ±2,0 mm, frente a 2,5 × 2,3 mm a ±2,15 mm de la SMB). La BOM usa el **Diodes `B260A-13-F`**: Schottky 60 V, 2 A, SMA, 0,7 V a 2 A, I_FSM 50 A (listado). El valor de `D1` en el esquemático y en el PCB pasó de "SS26" a `B260A-13-F` el 17 dic (la huella `D_SMA` no cambia).
  - **Por verificar:** `C4` (`GRM21BR72A105KA01L`, sin listado; el Murata `GRM21BC72A105KE01L`, 1 µF 100 V 0805, figura como **X7S**, no X7R: cambio de dieléctrico a decidir), `C7` (82 pF C0G, `CL21C820JBANNNC` sin listado; tensión sin confirmar), `F1` (I²t, ver abajo) y las resistencias `R1`–`R6`, `R10`, `R11` (misma serie Yageo que el 10 k, que sí está listado). `C2`/`C3` (`GRM32ER72A225KA35L`) figuran como NRND en algunas fuentes.
  - Con montaje llave en mano PCBWay puede proponer equivalentes; hay que revisar cada sustitución, sobre todo tensión y dieléctrico de los condensadores.
- `F1` (`0468002.NR`, 2 A): sigue pendiente de la prueba de banco (I²t); si se abre a 24–32 V el cambio es `0468003.NR` (3 A) sin tocar el PCB.

## 3. Panelizado y fiduciales

- La placa de 44,1 mm es menor que el panel mínimo de ensamblaje de PCBWay (50 × 50 mm): pedir panel de **tab-routing** (no V-score, que no sirve en contorno circular): 5 mm de riel, 1,6 mm entre placas, 5–6 agujeros de ≥ 0,45 mm por pestaña. Posiciones libres para las pestañas (0° a la derecha, 90° arriba): hacia 20°, 180° y 280°. Los fiduciales de riel (3 de 1,0 mm, máscara de 1,7 mm) los pone PCBWay.
- En la placa hay 2 fiduciales por cara (`FID1`, `FID2` en F; `FID3`, `FID4` en B). **Por verificar:** si aceptan 2 por cara o piden 3 en L; si ensamblan una placa redonda; ancho y paso de los agujeros de la pestaña; distancia de componentes a las pestañas.

## 4. Antes de enviar

1. Revisar con el usuario los estados "por verificar" del BOM (§2) y decidir quién compra las piezas.
2. Confirmar con PCBWay lo de §3. Enviarles por correo el juego completo de gerbers nuevo (sin vías en pads) para que retiren el cargo del relleno de vías.
3. Generar de nuevo los archivos si el PCB cambia (la herramienta se niega a escribir en una carpeta existente).
4. Pruebas de banco con las primeras placas: `pruebas-banco.md`.
