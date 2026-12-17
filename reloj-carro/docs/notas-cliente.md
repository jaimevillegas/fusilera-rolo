# Notas para el cliente (reloj-carro)

Borrador del 17 dic 2026 para entregar con la placa: lo que cambia en el firmware, en la instalación y en el uso respecto a la pantalla sola. Cada punto indica de dónde sale; lo marcado **por verificar** no se ha confirmado con hoja de datos ni en banco. Pendiente de revisar y de entregar.

## 1. Firmware

1. **I²C del ADS1115 por software (D-10).** El ESP32-C3 tiene un solo controlador I²C y el táctil de la pantalla ya lo usa (GPIO4 = SDA, GPIO5 = SCL). El ADS1115 va en otro par: `SDA` = GPIO21 y `SCL` = GPIO20 (conector `J7`). Hay que manejarlo por software (bit-bang) a 100 kHz, o reconfigurar el puerto entre transacciones. A 100 kHz basta para leer temperaturas. Falta probarlo en banco (ver `pruebas-banco.md`).
2. **Consola por USB, no por UART0.** Con el arranque por defecto la ROM del ESP32-C3 imprime por UART0, que comparte pines con `SDA`/`SCL` (GPIO20/21). Es inofensivo, pero conviene usar la consola por USB-CDC (`ARDUINO_USB_CDC_ON_BOOT=1`), no abrir UART0 en esos pines y, al iniciar, hacer una recuperación de bus (9 pulsos de `SCL`) antes de hablar con el ADS1115.
3. **Buzzer en GPIO8 (P17).** El zumbador es un piezo pasivo Murata `PKLCS1212E4001-R1` excitado directamente por GPIO8: hay que generar una señal PWM de **4 kHz** (el fabricante da 84 dB típicos a 10 cm con onda cuadrada de ±1,5 V a 4 kHz). Dejar GPIO8 en **bajo** en reposo, para no dejar tensión continua sobre el piezo. GPIO8 es además un pin de arranque: no se ha visto problema, pero no cambiar su pull-up ni conectarle nada más.
4. **Medida no ratiométrica y calibración (D-11).** El ADS1115 usa su referencia interna y las sondas se alimentan del riel de 3,3 V, que tiene ±1,5 % de exactitud: eso da un error de ≈ ±0,7 °C a 25 °C en una NTC de 10 kΩ y hasta ≈ ±3 °C a −20 °C (cálculo del informe, por verificar en banco). Recomendación: **calibrar un punto por placa** (medir el riel de 3,3 V con un multímetro y guardar el factor en NVS) o dejar un canal con su `Rup` y **sin sonda**, que lee directamente la tensión de excitación y sirve de referencia.
5. **Resistencias `Rup` por canal (D-01).** Las cuatro (`R12`–`R15`) están en "10k (cambiar)" y no se ensamblan (THT, DNP): hay que fijar el valor de cada una según el sensor (tipo y rango). Si el cliente baja `Rup` a 1 kΩ o menos, avisar antes: una sonda en corto a 32 V puede disipar más de 0,5 W en esa resistencia y superar lo que aguanta el zener de protección (D-03).

## 2. Instalación

1. **Alimentación (J1/J2).** Entrada de 9 a 32 V, polaridad correcta: la entrada lleva fusible de 2 A en la placa (`F1`) y un diodo contra inversión. **Poner además un fusible de arnés cerca de la batería** (D-14).
2. **Masa de las sondas (D-12).** La medida se hace contra la masa de la placa (`J2`). Las sondas de un solo hilo (VDO, NTC de agua al bloque) miden contra la masa del motor, y cualquier diferencia de masa entra completa en la lectura: con 50 mV de diferencia (valor típico supuesto, **por verificar en el vehículo**), una NTC de agua a 100 °C con `Rup` de 1 kΩ da ≈ 4,5 °C de error, y con `Rup` de 10 kΩ ≈ 32 °C. Cablear la masa de la placa (`J2`) a la culata o junto al sensor, o usar sondas de dos hilos con el retorno a nuestra masa.
3. **Pantalla.** La placa va en la cara trasera de la pantalla ESP32-2424S012C y se conecta por `J7` (I²C, 4 pines) y `J8` (alimentación de 5 V). **No conectar `J8` al conector de batería de la pantalla**: es de una batería Li de 3,7 V con cargador, y no hay garantía de que admita 5 V. Los 5 V van al **USB-C** de la pantalla con un cable hecho de un USB-A→USB-C cortado (crimpado a un PicoBlade de 2 pines; rojo = +5 V, negro = GND). Si se conecta un PC al USB-C de la pantalla con la placa alimentada, los dos 5 V quedan unidos.
4. **Temperatura.** El piezo funciona de −20 a 70 °C (almacenamiento de −30 a 80 °C): un salpicadero al sol puede superarlo.
5. **Montaje mecánico.** Seis tornillos M3 en bornes de 6,4 mm; el condensador `C16` queda a ≈ 0,75 mm de la arandela de `J4` y `J5` (M1: confirmar que la tuerca cabe) y el inductor `L1` mide 4,0 mm de alto (comprobar contra la pantalla). Las piezas pesadas de ambas caras (`C16`, `BZ1`, `C1`) pueden necesitar pegamento en el segundo reflujo.

## 3. Pendiente de decidir con el cliente

- Tipo de cada canal y rango de las sondas (D-01, D-03).
- Si acepta la calibración de un punto (D-11) o prefiere un canal de referencia.
- Si instala el fusible de arnés (D-14) y cablea la masa de las sondas (D-12).
- Protección ESD en los bornes (D-24): no hay TVS por canal; opcional 1–10 nF a 100 V o un TVS por canal si el uso lo pide.
