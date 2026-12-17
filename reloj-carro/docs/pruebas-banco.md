# Pruebas de banco (reloj-carro)

Lista del 17 dic 2026 para la primera placa montada. Los criterios son **propuestos** (míos) salvo donde se cita la hoja de datos; ajustar antes de usarlos. Marcar cada fila con fecha y medida.

Material: fuente regulable de 0 a 35 V con límite de corriente, multímetro, osciloscopio, pantalla ESP32-2424S012C, cable USB-A→USB-C cortado con PicoBlade, sondas NTC de prueba.

| # | Prueba | Cómo | Criterio propuesto | Pendiente | Resultado |
|---|---|---|---|---|---|
| 1 | Primer encendido | Fuente a 12 V con límite de 100 mA, sin pantalla ni sondas; medir `+5V` y `+3,3V`. | 5 V y 3,3 V estables, sin calentamiento, consumo de reposo bajo. | — | |
| 2 | Fusible `F1` al conectar | Placa montada, conectar de golpe a 14, 24, 28 y 32 V, 3 veces cada una; medir antes la resistencia del lazo (cable + `F1` + `D1`). | `F1` (`0468002.NR`, 2 A) no se abre. Si se abre a 24–32 V: pasar a `0468003.NR` (3 A) sin tocar el PCB. | Fusible `F1` (I²t 0,506 A²s, por verificar en la hoja del fabricante) | |
| 3 | LM5164 con entrada baja | Bajar la entrada hasta ≈ 6,1 V. | `+5V` se mantiene; anotar a qué tensión cae. | LM5164 a 6,1 V | |
| 4 | Pin `EN` y tiempo mínimo de encendido a 32 V | Subir a 32 V y medir `EN` (divisor `R1` 1 M / `R2` 300 k) y la conmutación en `SW`. | `EN` por debajo de su máximo (hoja de TI) y regulación estable a 32 V. | Máximo de `EN` | |
| 5 | Arranque del motor en el carro | Instalar y medir `VIN` durante el arranque (bajada y rebote). | La placa no se reinicia o se recupera sola; ver `VIN` mín. y máx. | D-09, arranque del motor | |
| 6 | Potencia y temperatura | 5 V con la pantalla en uso normal 30 min a 14 V y a 28 V; medir temperatura de `U1`, `L1` y `D1`. | Sin calentamiento anormal. | — | |
| 7 | Alimentación de la pantalla por `J8` | Cable USB-A→USB-C cortado a `J8` (rojo = +5 V, negro = GND); conectar al USB-C de la pantalla. | La pantalla arranca y no se apaga con carga ligera. **No usar el conector de batería.** | Alimentación de la pantalla | |
| 8 | Orden de encendido | Encender la placa con la pantalla ya conectada, y al revés. | Ambas secuencias arrancan; leer el ADS1115 tras cada una. | B-14 (pull-ups con la pantalla apagada) | |
| 9 | Paso y cableado de `J7` | Medir con calibre del primer al último pin del conector de la pantalla (3,0 mm = 1,0 mm; 3,75 mm = 1,25 mm). Con el multímetro, comprobar si el cable es directo o cruzado. | Paso de 1,0 mm y correspondencia de pines `SDA`/`SCL` correcta. | P16 | |
| 10 | I²C por software | Firmware con bit-bang a 100 kHz leyendo los 4 canales con una NTC conocida. | Lecturas estables y coherentes con una resistencia patrón. | D-10 | |
| 11 | Calibración y error de medida | Poner una resistencia patrón de 10 kΩ en cada canal; comparar con el riel medido. | Error compatible con ±1,5 % del riel; factor de calibración guardado. | D-11 | |
| 12 | Buzzer | PWM de 4 kHz en GPIO8; medir el pico de corriente y dejar GPIO8 en bajo en reposo. | Se oye; sin tensión continua en reposo. | P17 | |
| 13 | Ajuste mecánico | Montar contra la pantalla: altura de `L1` (4,0 mm), tuerca de `C16` junto a `J4`/`J5`, tapa. | Todo cabe sin forzar. | D-07 (altura), M1 | |
| 14 | Piezas pesadas | Pasar la placa por el segundo reflujo o inspeccionarla tras él. | No se cae ninguna pieza de la cara B. | D-15 | |
