# Reloj de carro — concepto (borrador)

Estado: definición conceptual, sin esquemático ni PCB todavía. Los datos marcados *por verificar* no se han confirmado en una hoja de datos.

## Estado del proyecto KiCad (24 nov)

Generado con `herramientas/generar_reloj_carro.py` (reutiliza el motor de `generar_modulo_poder.py`): `reloj-carro.kicad_sch` (59 componentes, cableado por etiquetas), `reloj-carro.kicad_pcb` (2 capas, contorno circular de 40 mm, los 6 tornillos M3 en su rejilla corrida a la izquierda y las demás huellas aparcadas fuera del contorno, a la derecha, sin pistas ni planos) y `reloj-carro.kicad_dru` (0,15 mm mínimo entre pads, por el MSOP-10 del ADS1115; JLCPCB admite 0,127 mm).

Verificación: DRC con paridad, 0 violaciones y 0 errores de huellas (105 pads sin conectar, normal sin ruteo). ERC: solo 2 avisos `lib_symbol_mismatch` (`MMBT2222A` y `ADS1115IDGS`, mismos del módulo de poder). Redes revisadas en el netlist.

Huellas **provisionales** que hay que cambiar por las reales: buzzer (`Buzzer_Murata_PKMCS0909E`, solo 9 × 9 mm de referencia) e inductor (`L_Changjiang_FNR5040S`). Si se vuelve a generar con `--forzar`, el PCB colocado a mano se pierde.

## Alcance

PCB circular de **44 mm de diámetro** (empezó con un máximo de 40 mm; ampliado por el usuario el 8 dic 2026), 2 capas, componentes a ambas caras, que va detrás de una pantalla redonda táctil de 1,28" (módulo ESP32-2424S012C, ESP32-C3-MINI-1U, GC9A01, 38,5 × 37 mm sin caja; 42 mm con vidrio táctil). La caja impresa en 3D **no se considera aquí**: solo importa la PCB.

## Decisiones tomadas

| Tema | Decisión |
|---|---|
| Entrada | 9–32 V continuos, desde la batería (siempre conectada) |
| Alimentación | 5 V y 3,3 V a partir del diseño de `modulo-poder` (LM5164, TVS, protecciones), reducido de tamaño |
| 5 V | Alimentan la pantalla por su **conector de batería** (JST 1,25 mm, 2 pines). Ver riesgo abajo |
| Terminales | 6 tornillos M3 con contacto directo con los pads: GND, +12 V (VIN) y A1–A4. Rejilla de 2 × 3, paso ≈ 10 mm |
| Analógico | ADS1115 (16 bits, 4 canales, I2C), alimentado a 3,3 V. Las dos líneas I2C usarían TX/RX del conector (GPIO20/21, *por verificar*) |
| Canales | 1 resistencia THT por canal. Por ahora se trabaja como sondas de temperatura (NTC): pull-up THT a 3,3 V y la sonda a GND. Se confirma con el cliente |
| Buzzer | Buzzer activo (suena con tensión), comandado por `IO8` de la pantalla con un transistor |
| Enlace con la pantalla | JST-SH 1,0 mm de 4 pines (GND, 3.3V, TX, RX; paso *por verificar*) más un cable soldado al pad `IO8` |
| Carpeta | `reloj-carro/` |

**Confirmado:** la PCB lleva los dos caminos de alimentación a la pantalla: 5 V al conector de batería y un puente de 0 Ω sin montar hacia el pin `3.3V` del conector de 4 pines. La alimentación por batería se prueba en el banco con la pantalla real antes de fijar la PCB.

## Arquitectura propuesta

```
A1..A4 ─ Rs ─┬─► ADS1115 (I2C) ─► TX/RX del conector (como SDA/SCL)
sensor──┘ Rup THT a 3V3
+12V ─► fusible ─► diodo/TVS ─► LM5164 ─► 5 V ─► conector de batería de la pantalla
                                    └─► LDO ─► 3V3 (ADS1115, pull-ups de I2C y de sensores)
IO8 (pad de la pantalla) ─► transistor ─► buzzer (de 5 V)
```

- El 3,3 V propio solo alimenta al ADC y los pull-ups de I2C y de las sondas (unos pocos mA), así que un LDO pequeño no se calienta. El buzzer y su transistor **no** cuelgan de este riel: el buzzer va a +5 V y la base del transistor la maneja `IO8` (lógica de 3,3 V de la pantalla).
- El pin `3.3V` del conector de 4 pines queda con un **puente de 0 Ω sin montar** para decidir en el banco si se conecta o no.

## Piezas propuestas (24 nov)

"Confirmado" significa que lo vi en una fuente (anotada); lo demás está *por verificar* en la hoja del fabricante.

| Función | Pieza propuesta | Estado y notas |
|---|---|---|
| TVS de entrada | `SMAJ33A` (SMA, 400 W) | Confirmado en listados: 33 V de trabajo, ruptura 36,7–40,6 V, recorte 53,3 V a 7,5 A. Ocupa menos que el `SMBJ`. Los valores varían por fabricante: elegir uno concreto |
| Polaridad inversa | Schottky de ≥ 60 V en SMA (p. ej. `SS26`) | Por verificar. El recorte del TVS llega a 53 V |
| Fusible de entrada | 1206 de ≈ 0,5–1 A y **≥ 63 V DC** | Los 1206 comunes son de 32 V y no sirven. Por verificar |
| Limitador de arranque (NTC `RT1` del módulo) | **No se usa** | Con la capacidad de entrada reducida no compensa el espacio (el NTC es un disco de 9 mm) |
| Condensadores de entrada | Cerámicos 100 V (2,2 µF en 1210, 1 µF en 0805 pegado al CI) y un electrolítico SMD de ≈ 47 µF / 63 V, más `C16` de 220 µF / 63 V (12,5 × 13,5 mm, añadido el 1 dic para el arranque del motor) | Tensión ≥ 63 V por el TVS. Dimensiones por verificar |
| Buck | `LM5164DDA` (HSOP-8, 100 V, 1 A), `L1` 22 µH | Misma red que el módulo (verificada contra la hoja). El inductor puede ser más pequeño que el de 6,3 × 6,3 mm: corriente de saturación ≥ 1,2 A, por elegir |
| LDO 3,3 V | `AP2112K-3.3` (SOT-23-5) | Basta para la carga propia de unos pocos mA. No sirve para alimentar la pantalla por el puente (calor): ese puente es solo para pruebas |
| ADC | `ADS1115IDGSR` (VSSOP-10, 3 × 3 mm) | Confirmado en TI: alimentación 2–5,5 V, entradas −0,3 V a VDD + 0,3 V. Código de LCSC sin confirmar |
| Enlace a la pantalla | `SM04B-SRSS-TB(LF)(SN)`, JST-SH 1,0 mm, 4 pines, SMD ([LCSC C160404](https://www.lcsc.com/product-detail/C160404.html)) | Confirmado en LCSC (≈ 1 A por pin). El paso 1,0 mm de la pantalla viene del teardown |
| Alimentación a la pantalla | **`SM02B-SRSS-TB(LF)(SN)`** (JST SH 1,0 mm, 2 pines, lateral, [LCSC C160402](https://www.lcsc.com/product-detail/C160402.html)) y un cable SH de 2 pines con enchufe en ambos extremos. Alternativa: 2 pads para soldar cables | **Decidido** el 24 nov tras confirmar 2 pines (cuerpo ≈ 4,3 mm sin salientes). Familia SH por confirmar con el plano de JST. Con un cable 1:1, el pin 2 de la PCB debe ser +5 V (y el pin 1 GND) para coincidir con `BAT+` de la pantalla, que queda a la derecha viendo el conector desde arriba (corregido el 24 nov) | El conector de batería de la pantalla es blanco, de 2 pines, con serigrafía `BAT+` en un pin. El teardown decía 1,25 mm, pero **medido en la pantalla real el paso es 1,0 mm** (24 nov): apunta a JST SH, no a GH. Medidas del conector con las dos salientes laterales: 8,3 mm de ancho, 4,5 mm de alto, 3,3 mm de fondo. El ancho parece grande para 2 pines: falta confirmar cuántos pines tiene y la familia. La PCB no depende de eso: se compra un cable con el enchufe que calce y se suelda. Si fuera SH de 2 pines, el conector sería `SM02B-SRSS-TB(LF)(SN)` ([LCSC C160402](https://www.lcsc.com/product-detail/C160402.html)). Confirmar polaridad en la pantalla real antes de energizar |
| Buzzer | Activo de 5 V, SMD 9 × 9 mm: p. ej. S&S SMD-0955-05-27 ([JLCPCB C55014110](https://jlcpcb.com/partdetail/SS-/C55014110)) | Según el listado: 3–6 V, 2,7 kHz, 30 mA, **5,5 mm de alto**. Ocupa ≈ 80 mm² |
| Interruptor del buzzer | NPN `MMBT2222A` + resistencia de base | Misma pieza que el módulo de poder |
| Terminales | 6 pads M3 (huella `MountingHole_3.2mm_M3_Pad`) | Como en el módulo de poder |
| Por canal | Resistencia THT `Rup` + serie `Rs` ≈ 10 kΩ 0805 + condensador de 100 nF 0805 + protección | Ver el punto de la protección abajo |

### Protección de cada entrada (por definir en el esquemático)

Con 10 kΩ en serie, una sonda tocando 32 V mete unos 3 mA. Si los diodos de fijación van al riel de 3,3 V, esa corriente sube el riel (el LDO no puede absorberla) y puede superar lo que aguantan el ADS1115 y el ESP32. Dos opciones:
- Diodos de fijación a 3,3 V más un zener de 3,9 V en el riel (o una carga mínima).
- Fijación a GND con un TVS o zener de ≈ 3,6 V por canal (cuidar la fuga cerca de 3,3 V).

## Estimación de espacio (24 nov)

Áreas de patio aproximadas, no medidas en huellas reales.

- (Estimación hecha con 40 mm, antes de ampliar a 44 mm.) Círculo de 40 mm: 1257 mm²; con 0,5 mm de borde, 1195 mm². La zona de los 6 tornillos M3 (círculos de 7 mm) quita ≈ 231 mm² por cara. Quedan ≈ 964 mm² por cara y ≈ 1927 mm² entre las dos.
- Componentes: ≈ 780 mm² sin las resistencias THT de cada canal. Con ellas: ≈ 950 mm² (axiales 1/4 W horizontales), ≈ 890 mm² (axiales 1/8 W) o ≈ 820 mm² (verticales, de pie).
- Los mayores: buzzer ≈ 100 mm², electrolítico ≈ 56 mm², inductor ≈ 45 mm², los dos conectores SH ≈ 95 mm².
- Con una ocupación del 50–60 % de las dos caras caben ≈ 960–1160 mm². **Cabe, pero justo.** Con resistencias axiales horizontales queda al límite; de pie sobra algo de margen.

Colocación sugerida:
- Rejilla de tornillos **corrida hacia un lado**, no centrada, para dejar al otro lado una zona libre de ≈ 18 mm de ancho para el poder. Con la rejilla centrada quedan dos franjas de 11 mm, demasiado angostas para el LM5164 y su inductor.
- VIN y GND en la columna interior (junto al poder); A1–A4 en la exterior y la fila restante.
- ADC y resistencias de canal en el lado de los tornillos, lejos del inductor (≥ 15 mm).
- Cara trasera (hacia la tapa): piezas altas (buzzer 5,5 mm, electrolítico, inductor, `Rup` de pie). Cara frontal (hacia la pantalla): piezas bajas y los dos conectores SH.

## Cuidados de diseño

- **Pull-up de sensor a 3,3 V, nunca a 5 V.** Con la sonda desconectada, la entrada del ADS1115 sube hasta la referencia y solo tolera VDD + 0,3 V.
- **Protección por canal:** resistencia en serie, condensador y diodos de fijación. Un cable de sensor puede tocar +12 V o +24 V.
- **Buzzer:** `IO8` tiene pull-up a 3V3 en la pantalla (*por verificar*) y queda en alto al arrancar. Con lógica activa en alto suena en cada arranque: **aceptado** por el usuario (24 nov), se mantiene el NPN activo en alto.
- **TVS:** el `SMBJ24A` del módulo de poder **no sirve** para 32 V continuos (conduciría). Usar un `SMAJ33A` (clamp ≈ 53 V; ver la tabla de piezas). Los condensadores de entrada pasan a ≥ 63 V.
- **Aislamiento (criterio propio, conservador):** ≥ 0,5 mm entre el cobre de VIN y cualquier otra red, ≥ 1,0 mm entre bordes de pads de tornillos vecinos, y ≥ 3 mm libres entre tuercas o terminales de ojo (M3, ≈ 7 mm de diámetro) en una rejilla de paso 10 mm. Referencia: IPC-2221 pide del orden de 0,6 mm para 31–50 V en cobre expuesto (*por verificar*).
- **Reserva de espacio:** las tuercas M3 (5,5 mm entre caras) y el vidrio de la pantalla limitan el área y la altura de los componentes de la cara frontal.

## Riesgos y puntos abiertos

1. **Alimentar por el conector de batería.** Ese conector entra a un IP5306 (cargador y elevador a 5 V) pensado para una celda de Li-ion de unos 3–4,2 V. Meterle 5 V lo trata como una batería sobrecargada, y no confirmé el límite de tensión. Además, el IP5306 puede apagar su salida con carga ligera. Hay que probarlo en el banco con la pantalla real antes de fijar la PCB. Alternativas: 3,3 V por el pin del conector (confirmar si es entrada) o 5 V al USB-C.
2. **Arranque del motor:** ¿se tolera que el reloj se reinicie cuando la tensión cae al arrancar? Define el tamaño del condensador de entrada.
3. **Temperatura:** la pantalla opera de −20 a 70 °C.
4. **Sondas:** el cliente confirma el tipo de cada canal y los rangos (NTC, tensión de batería, etc.).
5. **Tamaño:** el poder reducido debe caber en la mitad útil de dos caras de 40 mm. Se valida con una colocación preliminar.
