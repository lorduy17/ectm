# Último prompt

> Evalua que esta pasando con el egt

Archivos adjuntos: `temp.py` y `ectm_workshop_data.csv`

# Respuesta

Los valores absurdos del EGT vienen de errores en el código, no del CSV. El script original da un delta de unos **−3000** en los primeros 25 vuelos y termina cerca de **−211**.

## Causas directas en el EGT

**1. El ajuste y la evaluación usan una `x` distinta (los −3000).** El polinomio se ajusta con N1 corregido, pero se evalúa con N1 corregido − 88:

```python
coeff = np.polyfit(baseline_meas["n1"], meas, 2)   # x ≈ 62
baseline[key] = f(a,b,c,Delta["n1"])               # x ≈ -26
```

Eso extrapola la parábola muy fuera de sus datos. Hay que usar `x = n1_corr - 88` en ambos pasos.

**2. El suavizado usa N1 en lugar del EGT (los −211).**

```python
for value in Delta["n1"][flights:]:   # debe ser el delta crudo de cada parámetro
```

Además, a partir del vuelo 26 nunca se calcula el delta de EGT. El filtro converge a N1 (≈62) y luego se le restan 273.

**3. `Delta[key] - 273` sobra.** Una diferencia de temperatura vale lo mismo en K que en °C.

**4. El EGT nunca pasa a Kelvin.** Dice `"ect_c"` en vez de `"egt_c"`. Al corregirlo, usar `float(value) + 273.15`, porque `value` es texto.

## Errores previos que también lo afectan

- **θ y δ:** se usan 288.15 K y 101.325 kPa fijos en lugar de la OAT y la presión a la altitud de vuelo. También aparece `gamma+1` donde va `gamma-1`. Así θ da ≈1.7, cuando debería estar entre 0.78 y 0.86.
- **Dato malo:** el vuelo 12 tiene OAT = +1 °C a 38 000 ft, pasa la validación y cae dentro de la línea base. Se excluyó.

## Qué muestra el EGT corregido

| Vuelos | Delta EGT medio aproximado |
|---|---|
| 1–75 | 0 a +1 °C |
| 76–200 | +2 a +6 °C |
| 226–300 | +20 a +23 °C |

Hay un **salto de unos 15 °C hacia el vuelo 210**. Al mismo tiempo, el combustible sube hasta cerca de +2.4 % y N2 baja a cerca de −0.4 %.

Un salto así sugiere un evento puntual más que un desgaste gradual. La combinación EGT↑, WF↑ y N2↓ es compatible con **daño o pérdida de eficiencia en la turbina de alta (HPT)**. Es una hipótesis: conviene revisar los registros de mantenimiento de esas fechas (hacia el 19 de abril de 2026), hacer una boroscopia y descartar una falla de indicación o un cambio de sensores.

## Supuestos

En `temp_corregido.py` se tomó la OAT como temperatura estática y se mantuvieron los exponentes originales (0.8 y 0.5). La gráfica de las tres tendencias está en `ectm_tendencias.png`.