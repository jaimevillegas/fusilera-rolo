# Revisión C: layout, DRC, huellas y fabricabilidad del reloj-carro

Fecha: 15 dic 2026. Rama `separate-boards`. Archivo auditado: `reloj-carro/reloj-carro.kicad_pcb` del árbol de trabajo (guardado el 15 dic a las 16:17, **sin commit**: `git status` lo marca modificado). Es una revisión de solo lectura: todos los cálculos se hicieron sobre copias en una carpeta temporal y no se modificó ningún archivo de KiCad.

Herramientas: `kicad-cli` 10.0.8 (DRC con paridad, con y sin `--refill-zones` sobre una copia, ERC, `pos`, SVG y render 3D), un análisis propio en Python del `.kicad_pcb` (pads, pistas, vías, polígonos rellenos y conectividad por red) y hojas de datos: TI LM5164 (SNVSAU4D, paquete DDA0008B) y la tabla de patrones de pads de Panasonic para electrolíticos SMD.

Convención: **HECHO** significa que se midió en el archivo o en el informe del DRC. **INFERENCIA** es una deducción o estimación. **POR VERIFICAR** es algo que no se pudo confirmar.

---

## 1. Resumen ejecutivo

**Veredicto: hoy no se puede mandar a fabricar.** No hay ningún cortocircuito entre redes en el cobre rellenado: el DRC no marca solapes y el análisis de conectividad propio no encuentra dos redes unidas. Pero hay cinco bloqueos:

1. **Cuatro conexiones abiertas reales** (HECHO). En los tres primeros casos el pad de GND queda flotando:
   - **`C16`**: el electrolítico de 220 µF no sirve de nada. Las vías del parche `GND_B_C16` que citaba P13 ya no existen.
   - **`BZ1`**: el buzzer no suena.
   - **`C9`**: el condensador de entrada del LDO `U2`. Este caso no estaba identificado en P1b.
   - **`D4` pad 2** (+3,3 V): sin él, `AD1` pierde el diodo de fijación superior.
2. **El relleno guardado no corresponde a las pistas** (HECHO). Con las zonas tal como están guardadas, el polígono de `GND_F` pasa por encima de 5 tramos de `I2C_SDA` (holgura de 0,000 mm según el DRC). Si los gerbers se sacan sin rellenar, **SDA queda en corto con GND** en el cobre. Al rellenar las zonas desaparece.
3. **Toda la masa de la batería entra por una sola pista de 0,25 mm** (HECHO, nuevo). El tornillo `GND` solo llega al resto de la masa por una pista de F.Cu de 0,25 mm y unos 3,6 mm, de (95,2; 118,0) a (97,2; 114,0). El camino hasta `U1` y la TVS `D2` sigue después por pads, vías en pad y pistas de 0,25 mm. En una sobretensión, esa pista hace de fusible antes que `F1`.
4. **El lazo del buck no cumple la hoja de TI** (ya conocido: P4, P5, P15, P19). `SW` mide 26,4 mm de `U1` a `L1`, con 0,25 mm de ancho y una vía. El condensador de entrada más cercano (`C4`) está a 10,8 mm de recorrido, con una vía y en la otra cara. La masa de `C8` (salida) llega por pistas de 0,25 mm y tres vías.
5. **DFM y ensamblaje**:
   - Hay componentes pesados en las dos caras (`C16` 12,5 × 13,5 en B; `BZ1` y `C1` en F), así que uno de los dos reflujos los tiene colgando.
   - No hay fiduciales.
   - La placa es redonda y hay que panelizarla con pestañas, pero el cobre llega a 0,30 mm del borde en toda la circunferencia.
   - `C1`, de 7,7 mm de alto, está en la cara que mira a la pantalla.

Todo lo anterior se puede arreglar en el editor sin cambiar el esquemático (salvo P11 y P12). Lo prioritario es cerrar las 4 conexiones abiertas, ensanchar la conexión del tornillo `GND`, rehacer el lazo del buck y rellenar las zonas antes de exportar.

---

## 2. DRC: estado medido

| Ejecución | Violaciones | Sin conectar | Errores de huella |
|---|---|---|---|
| Zonas como están guardadas | 45 | 4 | 7 |
| Con `--refill-zones` (copia) | 37 | 4 | 7 |

La diferencia son **8 violaciones `zone clearance 0,3 mm; actual 0,000 / 0,16 / 0,20 mm`**: `I2C_SDA` (F.Cu) contra el relleno guardado de `GND_F`, en (112,4; 112,9), (110,2; 110,4), (112,4; 112,6), (108,1; 117,2) y (110,2; 110,1). Eso es un corto en el cobre guardado. Además, al rellenar cambian algunas coordenadas de las violaciones de `SW`.

Desglose con las zonas rellenadas (37):

| Grupo | N.º | Detalle | ¿Bloquea? |
|---|---|---|---|
| Holgura `Conmutacion` (`SW` < 0,25) | 20 | `SW` a 0,20–0,247 mm de `RIPPLE`, `+5V`, GND (`D2` pad 2, `R2` pad 2, `R5` pad 2, `U1` pad 9), `C6` pad 1 y **`J4` pad 1 (`A2`, tornillo)** en (98,0; 91,35) | Eléctricamente no (son menos de 32 V y llevan máscara), pero conviene corregirlo al rerutear (P4/P7). **El de `J4` sí importa** (ver C-08) |
| Holgura `Entrada_Logica` (< 0,5) | 8 | `F1` pad 2 (`VIN_F`) a 0,35–0,375 mm de una vía y de pistas GND; `D1` pad 2 (`VIN_F`) a 0,20 mm de `VIN_D`; `R1` pad 1 y la vía de `VIN_D` a 0,20–0,30 mm de `EN`; **`A1` a 0,375 mm del pad del tornillo `+V`** | MEDIO. Con el cobre expuesto (pads), la tabla B2 de IPC-2221 pide del orden de 0,6 mm para 31–50 V (POR VERIFICAR); con máscara (B4) bastan unos 0,13 mm |
| `starved_thermal` | 2 | `C13` pad 2 y `U2` pad 2 (un solo radio) | No (P1c) |
| `via_dangling` | 4 | GND en (97,2; 114,0), (106,7; 104,0) y (95,2; 118,0); +3,3 V en (85,2; 101,0) | Dos de ellas (97,2; 114,0) y (95,2; 118,0) **no sobran**: son el único enlace de la masa del tornillo (C-03). Solo están conectadas en F |
| Serigrafía | 2 | La referencia `D3` pisa a `C12` y queda recortada por la máscara | Cosmético |
| `lib_footprint_issues` | 1 | La biblioteca `fusilera` no se encuentra | **Artefacto de la copia** (el `fp-lib-table` usa `${KIPRJMOD}/../libs`). En el repo no pasa |
| Sin conectar | 4 | Ver la sección 4 | **SÍ** |
| Paridad | 7 | Faltan `J1`, `J2`, `R9`, `TP2` y `TP3`; sobran `+V` y `GND` | Sí para la paridad (P11/P12). Hay que decidir antes de la BOM final |

No hay cortocircuitos: no aparece ningún `shorting_items` ni ningún `clearance` de 0 mm con las zonas rellenadas. Nota: el DRC **no comprueba el ancho de pista por clase de red**. En KiCad, el ancho de la clase es solo el valor por defecto, así que las pistas de 0,25 mm de `SW` y `VIN_D` no aparecen en el DRC (C-15).

---

## 3. Hallazgos

Severidad: **CRÍTICO** (no se puede fabricar o no funcionará), **ALTO**, **MEDIO**, **BAJO**, **INFO**. La columna «Estado» dice si ya estaba en `pendientes.md` o si es NUEVO.

| ID | Sev. | Hallazgo | Evidencia | Recomendación | Estado |
|---|---|---|---|---|---|
| C-01 | CRÍTICO | **`C16` (220 µF) sin masa** | HECHO: el parche `GND_B_C16` (B.Cu, 112–123 × 96,5–104,8) solo toca `C16` pad 2 (115,85; 100,6) y una pista suelta de 0,95 mm (115,85; 100,6 → 101,55). No hay ninguna vía GND en el parche; las 4 vías que citaba P13 ya no están. DRC: `GND_F` ↔ `GND_B_C16` sin conectar | Poner ≥ 4 vías de 0,6/0,3 en el parche (x ≈ 118–121), hacia el `GND_F` principal de la cara F, que bajo `BZ1` sí es GND (fragmento principal). Borrar la pista suelta | P1b / P13 (empeoró: se perdieron las vías) |
| C-02 | CRÍTICO | **`BZ1` sin masa** | HECHO: `BZ1` pad 2 (106,15; 101,5) → pista F → vía (106,7; 104,0), que solo está conectada en F. Dentro de la isla `GND_F#3`. La pista B GND (105,6–107,0; 111,7) acaba sin llegar a la vía | Unir la vía (106,7; 104,0) en B.Cu con la pista GND de (105,6; 111,7), o llevar `BZ1` pad 2 a otro punto de `GND_F` | P1b / P17 |
| C-03 | ALTO | **Masa de la batería por una sola pista de 0,25 mm** | HECHO (conectividad sobre los polígonos rellenos): si se quita la pista F (95,2; 117,4)→(96,6; 116,0)→(96,6; 114,6)→(97,2; 114,0), el tornillo `GND` y su fragmento `GND_F#0` (130 mm²) quedan aislados. El camino corto hasta `U1`/`D2` sigue así: pad `C12.2` → vías en pad → pistas B de 0,25 mm → `GND_F#5` → `GND_B_potencia#1` → `GND_F#9` → pista B (92,5; 95,4→90,9) → `GND_F#7`. Son unas 6 vías y varios tramos de 0,25 mm. INFERENCIA: IPC-2221 da ≈ 0,9 A con 10 °C de subida para 0,25 mm en 1 oz exterior (≈ 1,97 mΩ/mm). Con 3–4 A durante una sobretensión (TVS conduciendo hasta que abra `F1`, de 2 A lento), la subida estimada es de ≥ 65 °C en régimen y la pista puede abrirse antes que el fusible | Unir `GND_F#0` con la zona del buck mediante un puente ancho (≥ 1 mm) o varias vías a un parche GND en B. Mover las pistas verticales de `A1`/`A2` (x ≈ 86–88 en F) que parten la masa entre el tornillo `GND`, `D2` y `U1`. Objetivo: tornillo GND → `D2` pad 2 → `C2`/`C3` → `U1` pad 1/EP por cobre ancho | NUEVO |
| C-04 | CRÍTICO | **`C9` (1 µF, entrada del LDO) sin masa** | HECHO: `C9` pad 2 (108,12; 91,40) solo toca la isla `GND_F#8` (107,4–109,6 × 88,3–98,4), que no tiene vías. Es el «`GND_F` ↔ `GND_F` sin conectar» del DRC | Poner una vía en la isla y una pista B hasta GND (`D6` pad 1 en (111,74; 88,95) o la vía (108,5; 85,4)), o una pista F a `U2` pad 2 | NUEVO (P1b decía «2 trozos de `GND_F`» sin identificarlos) |
| C-05 | ALTO | **`D4` pad 2 (+3,3 V) aislado** | HECHO: (107,20; 88,00) en B, en la isla `GND_B#6` (4,6 mm²), sin conexión con el resto de +3,3 V. `AD1` se queda sin el diodo de fijación superior | Pista B de 0,25 mm hasta `D5` pad 2 (107,20; 84,50) o hasta `D6` pad 2 | P1b («isla de +3,3 V de la cara B») |
| C-06 | CRÍTICO (proceso) | **Relleno guardado obsoleto: `SDA` en corto con `GND_F`** | HECHO: 8 violaciones de `zone clearance` con 0,000 mm (sección 2) | Pulsar `B` (rellenar todo) antes de guardar y exportar, o exportar con `kicad-cli pcb export gerbers --check-zones`. Revisar en el visor de gerbers que `SDA` no toca el plano | P21 (ahora con un corto concreto) |
| C-07 | ALTO | **Lazo caliente del buck** | HECHO, recorridos medidos por pista: `U1.2` (VIN) → `C4.1` 10,8 mm con 1 vía (`C4` en B, bajo `U1`); → `C2.1` 13,5 mm con 2 vías; → `C3.1` 17,8 mm con 2 vías. La masa de `C2`/`C3` llega a `U1` por `GND_F#7`. La de `C4` (B) va por `GND_B_potencia#3` y la vía (95,60; 87,24), que está dentro del pad `R5.2`. `SW`: `U1.8` → `L1.1` 26,4 mm a 0,25 mm con 1 vía (36 mm de cobre en total con las ramas a `C5`/`R3`); `L1` está en B a 13,7 mm en línea recta. INFERENCIA: ≈ 1 nH/mm, unos 10–18 nH en el lazo de entrada, lo que da sobreimpulsos en `VIN`/`SW` y EMI. TI (7.4.1.1) pide el cerámico de entrada «lo más cerca posible de VIN y GND» | Rehacer la colocación: `C4` (o un 0805/1210 de 100 V) en F, pegado a los pines 1–2 de `U1`; `L1` junto al pin 8; `SW` en una sola cara, ≤ 5 mm y ≥ 1 mm de ancho; `C8` junto a `L1.2` con la masa directa al EP | P4, P15, P19 |
| C-08 | ALTO | **Cobre de otras redes bajo las arandelas de los tornillos** | HECHO (distancia desde el centro del tornillo; la arandela M3 DIN 125 tiene un radio de 3,5 mm): `J4` (`A2`): **`SW` en B.Cu a 3,40 mm**, dentro de la huella de la arandela o tuerca. Además `+5V` en F a 3,67 mm y una vía GND a 3,68 mm. `GND`: el plano +3,3 V (`GND_B`) llega justo a 3,50 mm en B. `+V`: pista `A1` en F a 3,58 mm. `J3`: `RIPPLE` en F a 3,58 mm. `J5`: `AD2` y `SCL` a 3,55–3,59 mm. Solo la máscara (≈ 20 µm) separa ese cobre de una arandela apretada que vibra | Hacer una zona de exclusión circular de radio ≥ 4,5 mm (cobre de otras redes, ambas caras) en los 6 tornillos, y añadir en el `.kicad_dru` una regla para pistas y vías, no solo para zonas, por ejemplo: `(rule tornillos_pistas (constraint clearance (min 1.2mm)) (condition "B.Type=='Pad' && B.Pad_Type=='Through-hole' && B.Footprint.Reference matches '*J*' "))`. Ajustar el filtro a las referencias reales | NUEVO (M3 solo cubría las zonas) |
| C-09 | ALTO | **Cara B con piezas pesadas y cara F también** | HECHO: `C16` (B; pads de 2 × 5,7 × 2,0 mm = 22,8 mm²), `BZ1` (F; 2 × 1,2 × 4,0 = 9,6 mm²), `C1` 6,3 × 7,7 (F). INFERENCIA (regla de PCBWay/IPC ≈ 30 g/in² de pad para la segunda pasada boca abajo; masas POR VERIFICAR): `C16` ≈ 2,5 g / 0,035 in² ≈ 70 g/in²; `BZ1` ≈ 1 g / 0,015 in² ≈ 65 g/in². Haga lo que haga PCBWay, una cara tendrá una pieza pesada colgando en el segundo reflujo | Opciones: (a) pasar `BZ1` y `C1` a B y reflujar B al final; (b) pedir pegamento (adhesivo rojo) para `C16`; (c) dejar `C16` para soldar a mano. Preguntarlo al cotizar | NUEVO |
| C-10 | ALTO | **`C1` (7,7 mm de alto) en la cara de la pantalla** | HECHO: `C1` `CP_Elec_6.3x7.7` en F.Cu (92,25; 98,75). `J7`/`J8` también están en F, así que F mira a la pantalla. `concepto.md` pedía «cara frontal: piezas bajas». La altura de la cara F queda en ≈ 7,7 mm (`C1`) y ≈ 5,7 mm (`J8` acoplado, según element14), contra ≈ 13,5 mm de `C16` y ≈ 10 mm de las `Rup` verticales en B | Confirmar la separación real con la pantalla (POR VERIFICAR: no encontré un plano acotado del ESP32-2424S012C). Si no cabe, mover `C1` a B (allí está `L1`, justo debajo) o cambiarlo por cerámicos. Además, un 47 µF/63 V en 6,3 × 7,7 es raro: solo encontré HRK GVT1J476M0608CNVC (ripple de 75 mA); los habituales son de 8 × 10,2 (Panasonic EEE-FK1J470P) | NUEVO |
| C-11 | MEDIO | **Pistas de 0,25 mm en potencia** | HECHO: `SW` 36 mm (F 12,7 + B 23,3), `VIN_D` 52,9 mm, `VIN_F` 3,1 mm, `+5V` 74,4 mm (F 42,5 + B 27,6 a 0,25 mm), todas a 0,25 mm. `VIN_BORNE` es la única a 1,0 mm. INFERENCIA: con la carga real (pantalla ≈ 0,1–0,25 A a 5 V, ≈ 0,15–0,3 A de entrada a 9 V) 0,25 mm basta por temperatura (≈ 0,9 A con ΔT de 10 °C). La caída en `+5V` (L1 → J8 33 mm ≈ 65 mΩ) es de ≈ 16 mV a 0,25 A. El problema real es la inductancia (C-07) y la corriente de falla (C-03): `VIN_F` está en serie con el fusible de 2 A | `VIN_F` y `VIN_D` hasta `D2`/`U1` a ≥ 1 mm; `SW` corto y ancho; `+5V` a 0,5 mm | P4, P5, P6 |
| C-12 | MEDIO | **`SW` y `VIN_D` cerca de señales analógicas** | HECHO: `SW` (B) a 0,72 mm de la pista de `A1`, que rodea el borde, y a 1,5 mm de `FB`. `VIN_D` (B) a 0,85 mm de `AD4` y a 1,2 mm de `SDA`. INFERENCIA: además, la cara B es casi entera un plano de +3,3 V (`GND_B`) atravesado por `SW`, de modo que el ruido de conmutación se acopla al riel que alimenta las `Rup` (pull-up de las sondas) y la VDD de `U3` | Al rerutear, alejar `SW` ≥ 2 mm de `A*`/`AD*`/`FB` y no pasarlo por la zona del ADC. Estudiar si conviene que B sea GND (ver P13) | NUEVO (en parte P13) |
| C-13 | MEDIO | **Bootstrap largo** | HECHO: `U1.7` (BST) → `C5.1` 8,4 mm con 2 vías; `U1.8` → `C5.2` 10,8 mm. `C5` está a 0,48 mm del borde. TI pide `C5` «close to BST and SW» | Poner `C5` en F junto a los pines 7–8 de `U1`, sin vías | NUEVO |
| C-14 | MEDIO | **Vías dentro de pads SMD** | HECHO: 17 vías en 20 pads: `D4.1`, `D5.1`, `C1.2`, `C2.2`, `C2.1`/`D2.1` (borde), `C8.2`, `C12.1`, `C12.2`, `C13.1`, `C13.2`, `C14.1`, `R5.2`, `D3.1`, `U2.5`, `R1.1`+`D1.1` (la misma vía, una cara cada una), `U1.5`+`R4.2`, `C5.1`. La configuración tiene vías tapadas (`tenting`) sin rellenar (`filling no`) | Sacar las vías de los pads, o pedir vía rellena y tapada (POFV), que encarece | P14 (la lista cambió) |
| C-15 | MEDIO | **El DRC no vigila el ancho de las clases** | HECHO: `min_track_width` 0,2 mm; las clases dicen 1,0 mm, pero las pistas de 0,25 mm de `SW`/`VIN_*` no generan ningún error | Añadir al `.kicad_dru`: `(rule ancho_potencia (constraint track_width (min 1.0mm)) (condition "A.NetClass == 'Conmutacion' || A.NetClass == 'Entrada_Logica'"))`, con una excepción local junto a `U1` si hace falta estrechar | NUEVO |
| C-16 | MEDIO | **Pad expuesto de `U1` más pequeño que el de TI** | HECHO: la huella `HSOP-8-1EP…EP2.41x3.1mm` describe un paquete de ST (L5973D). En TI DDA0008B el pad expuesto mide hasta 2,71 × 3,4 mm, y el patrón recomendado tiene una abertura de máscara de 2,71 × 3,4 y metal de 2,95 × 4,9. No hay vías térmicas (P20) | Cambiar a `Package_SO:TI_SO-PowerPAD-8` (descrita para TI DDA0008B) o a la variante `_ThermalVias`, y poner 2–4 vías GND tapadas o rellenas. Comprobar que la orientación del pin 1 no cambia | NUEVO (P20 solo hablaba de las vías) |
| C-17 | MEDIO | **Panelizado y cobre al borde** | HECHO: `min_copper_edge_clearance` 0,3 mm, y los rellenos de `GND_F` y `GND_B` llegan a 0,3 mm en todo el círculo. La pista `A1` (B) también está a 0,30 mm en (91,7; 80,1). `C5` pad 1 a 0,48 mm, tornillo `+V` a 0,54 mm, `GND` a 0,65 mm, `J8` MP a 0,86 mm. INFERENCIA: un círculo de 44 mm se paneliza con pestañas y *mouse bites*; los taladros de las pestañas pueden comerse cobre a 0,3 mm | Subir el cobre al borde a 0,5 mm y dejar 3–4 sectores libres de cobre de ≥ 5 mm de arco y 1 mm de fondo para las pestañas, por ejemplo en x ≈ 78 (izquierda, entre los tornillos `+V` y `GND`, si cabe) y abajo a la derecha (x ≈ 110–115, y ≈ 118). Alternativa: pedir a PCBWay que haga ellos el panel con rieles y lo apruebe el usuario | NUEVO |
| C-18 | MEDIO | **Sin fiduciales** | HECHO: no hay ninguna huella `Fiducial`. `U3` (MSOP de 0,5 mm) va en B | Añadir 2–3 fiduciales por cara (1 mm de cobre y 2 mm de máscara) o pedirlos en los rieles del panel | NUEVO |
| C-19 | MEDIO | **Serigrafía incompleta para el instalador** | HECHO: solo se ven las referencias de `+V`, `GND`, `J3`–`J8`, `D3`, `TP1`, `BZ1` y `C16`; hay 42 ocultas, entre ellas las THT `R12`–`R15`, que suelda a mano el cliente. Los bornes dicen `J3`…`J6`, no `A1`…`A4`. No hay nombre, versión ni fecha | Poner textos `A1`…`A4` junto a los tornillos, las referencias de `R12`–`R15` (cara de montaje) y el nombre y la versión. Texto de 1,0 / 0,15 mm: está en el límite de PCBWay (0,8 mm de alto y ≈ 0,15 mm de trazo, POR VERIFICAR) | NUEVO |
| C-20 | MEDIO | **Aislamiento de la entrada** | HECHO: pad de `F1` (`VIN_F`, expuesto) a 0,35–0,375 mm de pistas y vías GND; pista `A1` a 0,375 mm del pad `+V`; `+V`–`GND`: 3,6 mm entre pads y **3,0 mm entre arandelas**, justo el mínimo que pide `concepto.md` | Separar `A1` del borne `+V` (P22); alejar la vía GND (92,7; 90,7) y la pista GND de `F1` ≥ 0,6 mm. Al conectar, orientar los terminales de ojo de `+V` y `GND` hacia fuera, no uno hacia el otro | P7, P22 |
| C-21 | BAJO | **Holgura de `SW` contra `RIPPLE`/`+5V` (0,2 mm)** | HECHO: 20 violaciones, ver la sección 2 | Se resuelven al rerutear (C-07) | P7 |
| C-22 | BAJO | **THT `R12`–`R15` cerca de SMD** | HECHO: el pad 2 de `R13` está a 1,12 mm del pad de `D3` (F); `R15` a 1,15 mm de `U3.5` (B); `R14` a 1,43 mm de `R16`. Las `Rup` son verticales (`DIN0207…Vertical`) en B: ≈ 10 mm de alto por debajo de la placa (render 3D), no horizontales como dice el encargo | Aceptable soldando a mano con punta fina. Aparecen en el `pos` (4 THT en bottom): excluirlas o dejar que `exportar_pcbway.py` las filtre | NUEVO |
| C-23 | BAJO | **Alivios térmicos de un solo radio** | HECHO: `C13` pad 2 y `U2` pad 2 | Mover las pistas que los tapan | P1c |
| C-24 | BAJO | **`D3`: serigrafía sobre el pad de `C12`** | HECHO, DRC `silk_over_copper` | Mover el texto | NUEVO (cosmético) |
| C-25 | INFO | **Pares de huellas** | HECHO: `R9`, `TP2` y `TP3` no están en el PCB; `J1`/`J2` se llaman `+V`/`GND` | Decidir (P11/P12) antes de la BOM | P11, P12 |
| C-26 | INFO | **`BZ1` mira a la pantalla** | El agujero de sonido del PKLCS1212E está en la tapa (cara superior); con `BZ1` en F queda contra el vidrio o la PCB de la pantalla | Valorar `BZ1` en B (ayuda también con C-09) y abrir la caja frente a él | NUEVO |
| C-27 | INFO | **Clase `Potencia_12V` sin uso** | HECHO: definida en el `.kicad_pro` (2,5 mm, vía 0,8/0,4) y sin asignar | Borrarla para no confundir | NUEVO |
| C-28 | INFO | **Altura total** | INFERENCIA: ≈ 7,7 (F) + 1,6 + ≈ 14 (B, `C16`) ≈ 23 mm sin la pantalla. Las tuercas M3 de B quedan a ≈ 1,0 mm de la base de `C16` (`J4`, `J5`) | Confirmar con la caja | M1 |

---

## 4. Conexiones abiertas (DRC con zonas rellenadas, más el análisis propio de conectividad)

| # | Red | Pieza aislada | Coordenadas (mm) | Cómo cerrarla |
|---|---|---|---|---|
| 1 | GND | `BZ1` pad 2 → pista F → vía (106,7; 104,0) | pad (106,15; 101,5); vía (106,7; 104,0); pista B GND (105,6–107,0; 111,7) y (107,0; 111,7 → 108,2; 112,9) | Pista B desde la vía (106,7; 104,0) hasta la pista GND de y = 111,7 |
| 2 | GND | `C9` pad 2 (isla `GND_F#8`) | (108,12; 91,40) | Vía y pista a `D6.1` (111,74; 88,95), a la vía (108,5; 85,4) o a `U2.2` (111,80; 91,95) |
| 3 | GND | Parche `GND_B_C16` + `C16` pad 2 | (115,85; 100,6); parche 112–123 × 96,5–104,8 | ≥ 4 vías al `GND_F` de la cara F |
| 4 | +3,3 V | `D4` pad 2 (isla `GND_B#6`) | (107,20; 88,00) B | Pista B a `D5.2` (107,20; 84,50) o a `D6.2` (111,74; 90,85) |

Vías marcadas como sueltas, aparte de las anteriores: GND (97,2; 114,0) y (95,2; 118,0), que solo conectan en F y son el puente del tornillo GND (C-03); +3,3 V (85,2; 101,0).

Ya resueltas respecto a P1b: `SCL`/`SDA` de `J7` (ahora conectados: `J7.3`→`U3.9` 27,4 mm, `J7.4`→`U3.10` 32,3 mm, 3 vías cada una) y `D6` pad 1 con `J8` pad 1.

---

## 5. Verificación de huellas

| Ref. | Huella usada | Fuente consultada | Resultado |
|---|---|---|---|
| `U1` LM5164DDA | `HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm` (descr.: ST L5973D) | TI SNVSAU4D, DDA0008B (example board layout y stencil) | **Pinout correcto** (1 GND, 2 VIN, 3 EN, 4 RON, 5 FB, 6 PGOOD, 7 BST, 8 SW, EP GND), igual que el PCB. Pines: 1,6 × 0,6, separación entre filas 5,3, frente a TI 1,55 × 0,6 y 5,4: compatible. **EP: 2,41 × 3,1 frente a los 2,71 × 3,4 de TI** (C-16). Sin vías térmicas. Rotación 0, cara F |
| `U2` AP2112K-3.3 | `SOT-23-5` | Pinout de memoria (1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT), **POR VERIFICAR** con la hoja de Diodes | Las redes del PCB coinciden: 1/3 = +5V, 2 = GND, 5 = +3,3 V |
| `U3` ADS1115IDGS | `MSOP-10_3x3mm_P0.5mm` (JEDEC MO-187) | Pinout de TI de memoria (1 ADDR, 2 ALERT, 3 GND, 4–7 AIN0–3, 8 VDD, 9 SDA, 10 SCL) | Las redes coinciden (ADDR a GND, dirección 0x48). Pads de 1,5 × 0,35 a paso 0,5 → **dique de máscara de 0,15 mm** (expansión 0). PCBWay pide ≈ 0,1 mm en verde (POR VERIFICAR). Patrón DGS0010A de TI **POR VERIFICAR** (no se abrió la hoja) |
| `D1` SS26, `D2` SMAJ33A | `D_SMA` | Convención de KiCad: pad 1 = cátodo | **Polaridad correcta**: `D1` cátodo en `VIN_D` y ánodo en `VIN_F`; `D2` cátodo en `VIN_D` y ánodo en GND |
| `D3` zener 3,9 V | `D_SOD-123` | Pad 1 = cátodo | Correcto: cátodo en +3,3 V |
| `D4`–`D7` BAT54S | `SOT-23` | Pinout BAT54S (1 ánodo, 2 cátodo, 3 común), de memoria; **POR VERIFICAR** con Nexperia | Redes: 1 = GND, 2 = +3,3 V, 3 = `ADx` → fijación correcta |
| `C16` | `fusilera:CP_Elec_12.5x13.5` | Panasonic, «Recommended land pattern», tamaño H13: a = 4,0, b = 5,7, c = 2,0 | **Coincide**: pads de 5,7 × 2,0 a ±4,85 mm (separación 4,0). Que EEE-FK1J221AQ sea del tamaño H13 (12,5 × 13,5) es POR VERIFICAR en su hoja |
| `C1` | `CP_Elec_6.3x7.7` (Nichicon) | Búsqueda de pieza | La huella sirve para el tamaño, pero 47 µF/63 V en 6,3 × 7,7 casi no existe (C-10) |
| `BZ1` PKLCS1212E4001-R1 | `Buzzer_Beeper:Buzzer_Murata_PKLCS1212E` | Hoja de la familia de Murata (texto extraído parcialmente: 10,0 / 12,4 / 4,0 mm) | Pads de 1,2 × 4,0 a ±5,6 → 10,0 mm entre bordes interiores y 12,4 exteriores: **concuerda**, pero no pude abrir el dibujo de la E4001 → **POR VERIFICAR** |
| `J7` BM04B-SRSS-TB | `JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical` | Huella oficial de KiCad (JST eSH) | Vertical (BM = entrada superior), correcta. Pin 1 = GND. Rotación −135° |
| `J8` 53398-0271 | `Molex_PicoBlade_53398-0271_1x02-1MP_P1.25mm_Vertical` | element14 y Heilind: «vertical»; RS: «straight SMT» | **53398 es el SMT vertical** (53261 es el horizontal SMT y 53047 el vertical THT). Altura acoplada de 5,7 mm. Pin 1 = GND. Será reemplazado |
| `L1` 22 µH 1,2 A | `L_Changjiang_FNR5040S` (5 × 5 × 4) | — | **Provisional**: falta elegir la pieza. Que exista un 22 µH con Isat ≥ 1,2 A en 5040 es POR VERIFICAR |
| `F1` 2 A lento 63 V | `Fuse_1206_3216Metric` | — | POR VERIFICAR el patrón contra Littelfuse 0468 |
| `C2`/`C3` 1210, `C8` 1206, 0805 | IPC-7351 de KiCad | — | Estándar, OK |
| Tornillos ×6 | `MountingHole_3.2mm_M3_Pad` | Huella de KiCad | **PTH** (agujero de 3,2 mm, pad de 6,4 mm en las dos caras con máscara abierta, conexión sólida a la zona). Admite M3. La arandela de 7 mm sobresale 0,3 mm del pad sobre la máscara (C-08). Distancia al borde: cobre 0,54 mm en `+V`, 0,65 en `GND`, 0,80 en `J6` y 1,30 en `J3`; las arandelas quedan dentro de la placa con 0,24 / 0,35 / 0,50 / 1,00 mm |
| `TP1` | `TestPoint_Pad_D1.5mm` | — | OK para soldar un cable |
| `R12`–`R15` | `R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical` | — | Verticales (de pie), en B |

---

## 6. Otros datos medidos

- **Vías**: todas de 0,6/0,3 (anillo de 0,15). 60 en total (GND 21, +3,3 V 6, `+5V` 5…). Cumple el estándar de PCBWay (POR VERIFICAR: taladro mínimo de 0,2–0,3 mm).
- **Zonas** (rellenas): `GND_F` en 11 fragmentos (376, 130, 82, 34, 24, 21, 16, 14, 8, 0,8 y 0,7 mm²); `GND_B` (+3,3 V) en 7; `GND_B_potencia` en 5 trozos pequeños (19, 6,9, 6,8, 6,4 y 3,9 mm²), que no forman un plano de potencia sino parches unidos por vías. Eliminación de islas: siempre.
- **Espacio libre para el futuro conector de 5 V a USB-C** (INFERENCIA a partir de las imágenes, sin diseñarlo): (a) el sitio actual de `J8` en F, ≈ 8 × 6 mm entre `J3` y `U2` (x 106–117, y 81–89), que ya tiene `+5V` y GND; (b) en B, abajo a la derecha (x ≈ 104–118, y ≈ 108–119), donde solo hay plano +3,3 V y algunas pistas: allí cabría un JST PH/PicoBlade de 2 pines o unos pads para un cable USB-C soldado, pero queda en la cara contraria a la pantalla.
- **Script `herramientas/exportar_pcbway.py`** (sin seguimiento en git): pide las capas `In1.Cu`/`In2.Cu` porque está escrito para las placas de 4 capas. Para esta placa de 2 capas habría que adaptarlo (POR VERIFICAR si falla).

---

## 7. Lo que no pude verificar

- El plano acotado del ESP32-2424S012C (posición y altura de sus conectores y del módulo por detrás) y, por tanto, la separación real entre la cara F y la pantalla, y si `C1` (7,7 mm) y `J8` (5,7 mm) caben.
- El dibujo de la hoja de Murata PKLCS1212E4001-R1 (el servidor no respondió; solo concuerdan los números de la familia), las hojas de AP2112K, ADS1115 DGS0010A, BAT54S, Littelfuse 0468 y del inductor definitivo.
- Las capacidades actuales de PCBWay (dique de máscara mínimo, cobre al borde con *mouse bites*, panelizado obligatorio para SMT en placas menores de 50 mm, pegamento para la segunda cara).
- Las masas reales de `C16` y `BZ1` para la regla de la segunda pasada de reflujo.
- Si `EEE-FK1J221AQ` es del tamaño H13.
- La corriente real de la pantalla alimentada por 5 V (o por USB-C en la versión futura).
