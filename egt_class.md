# ECTM MODULE 3
Para el taller, ***que es importante:***
- **OEM DATA:** Datos que da el fabricante; línea de tendencias de **TODOS** los motores. *Nota: EL fabricante define todo el modelo*.
    - *Modelo:*
    Define los datos corruptos y criterios de discrepancia. (Individual y Adaptativo).


- Todos los datos se normalizan y se corrigen para poder realizar una comparación y análisis de los datos obtenidos. Se realiza *bajo las mismas condiciones.* Ejm:
    - Misma altura de operación.
    - Misma horario de operación.
    - ...

## Baseline and Deltas
* ***Deltas Importantes***:
 * EGT: $ \Delta EGT = EGT_{k,meas} - EGT_{k,base} \quad [°C]$
 * Promedio de N2: $ \Delta N2 = \frac{N2_{k,meas} - N2_{k,base}}{N2_{k,base}}\times100 \quad [\%]$

* El de las curvas se realiza con un ajuste exporencial($\alpha \in [0.1,0.3]):
$$ S_i = \alpha x_i + (1-\alpha) S_i-1 $$


## Que me dice los deltas (MODULE 5-1)
Debe a ver coherencia entre el los delta desde el funcionamiento de teorico del motor.
- Si EGT sube, la turbina no trabaja por ende tiene que haber más consume de comnustible


# Validación
EGT, MAC > 0.5, N1 > 0, ANTI ICE: off

# OEM
Parameter|Value|Note
-|-|-
Ratio of specific heats γ|1.4|Standard value for air.
ISA sea-level temperature [K]|288.15|ISA standard atmosphere.
ISA sea-level pressure [kPa]|101.325|ISA standard atmosphere.
EGT correction exponent a|0.8|Given in the student brief (OEM data for this engine).
Fuel flow correction exponent b|0.5|Given in the student brief (OEM data for this engine).
Reference corrected N1 for the baseline fit [%]|88|Centres the polynomial to keep the fit well conditioned.
Valid flights used for the baseline|25|Given in the student brief.
Exponential smoothing factor α|0.2|Given in the student brief.
Level alert limit on smoothed ΔEGT [°C]|10|Illustrative; students propose their own.
Shift alert limit on ΔEGT [°C]|8|Illustrative; students propose their own.
Shift alert short window [valid points]|5|Mean of the last 5 valid points.
Shift alert long window [valid points]|20|Compared with the mean of the 20 points before.
Flights before this number count as false alarms|205|Use this to count false alarms before the event you find.