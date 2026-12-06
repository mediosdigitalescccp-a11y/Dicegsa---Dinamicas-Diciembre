# Dicegsa · Dinámicas diciembre 2026

Dashboard de las dinámicas de diciembre de Dicegsa en Meta (inicia con Lubriderm el 4 de diciembre).

- Datos: hoja "Data fármacos dinámicas 2026", pestaña Data_FB_Ads, bloques de diciembre desde la columna HL.
- Actualizar: volcar el rango `Data_FB_Ads!HL1:...` a JSON y correr `python3 datos/build_data.py <volcado.json>` (genera `datos.js`). Cada nueva dinámica se detecta sola por su bloque `Global <MARCA>_GLOBAL_DIC_META_ADS`.
- `datos/noviembre.js`: datos de noviembre, solo para la comparación con la misma marca.
