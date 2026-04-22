# Dataset Inventory

Inventario inicial de fuentes que si sirven para arrancar el proyecto con datos publicos. El manifiesto operativo esta en [configs/datasets.yml](/Users/jorgeiv500/Documents/energy/configs/datasets.yml).

## Empieza por estos 10

Si quieres probar la hipotesis de si el gas de respaldo se vuelve caro bajo estres hidrico, no descargues todo desde el dia 1. Arranca por:

1. `xm_generation_real`
2. `xm_demanda_real`
3. `xm_reservas_hidraulicas_energia`
4. `xm_reservas_hidraulicas_porcentaje`
5. `xm_aportes_hidricos_energia`
6. `xm_aportes_hidricos_porcentaje`
7. `xm_disponibilidad_real`
8. `xm_heat_rate_termicas`
9. `xm_arranque_parada_unidad_combustible`
10. `xm_precio_bolsa_horario`

Con eso ya puedes construir:

- estres hidrotermico;
- dependencia termica;
- proxy de costos de ciclado;
- relacion entre embalses bajos y uso de gas;
- eventos de precio de escasez.

## Modulos de experimento y datos

### A. Operacion real del sistema

Fuentes:

- `xm_generation_real`
- `xm_demanda_real`
- `xm_disponibilidad_real`
- `xm_parametros_tecnicos_plantas`

Sirven para:

- reconstruir despacho real por tecnologia y planta;
- detectar `on/off`, arranques y apagados;
- medir cambios en participacion hidro, gas, carbon, solar y eolica.

### B. Hidrologia energetica

Fuentes:

- `xm_reservas_hidraulicas_energia`
- `xm_reservas_hidraulicas_porcentaje`
- `xm_aportes_hidricos_energia`
- `xm_aportes_hidricos_porcentaje`

Sirven para:

- definir eventos de sequia operativa;
- medir drawdown de embalses;
- construir el target de `hydro stress`.

### C. Gas y restricciones termicas

Fuentes:

- `xm_heat_rate_termicas`
- `xm_arranque_parada_recurso`
- `xm_arranque_parada_unidad_combustible`
- `xm_parametros_tecnicos_plantas`

Sirven para:

- aproximar costo de arranque/parada;
- estimar combustible consumido via heat rate;
- comparar escenarios `gas flexible` vs `gas must-run`.

### D. Mercado y senales de estres

Fuentes:

- `xm_precio_bolsa_horario`
- `xm_precio_escasez`

Sirven para:

- detectar horas o dias de presion economica;
- ligar embalses bajos con senales de confiabilidad.

### E. Validacion climatica nacional

Fuentes:

- `ideam_precipitacion`
- `ideam_temperatura_aire`
- `ideam_catalogo_estaciones`

Sirven para:

- validar si NOAA representa bien las anomalias relevantes para Colombia;
- construir series de validacion por region Andina o corredores hidroelectricos.

### F. ENSO y pronostico estacional

Fuentes:

- `noaa_oni`
- `noaa_nino34`
- `noaa_nmme`
- `noaa_cfsv2`
- `noaa_cpc_global_precip`

Sirven para:

- clasificar fase ENSO;
- generar features de pronostico a 1, 3 y 6 meses;
- conectar clima con estres hidroenergetico.

### G. Renovables para mitigacion

Fuentes:

- `nasa_power_hourly`
- `global_solar_atlas`
- `global_wind_atlas`

Sirven para:

- construir escenarios horarios/diarios de recurso solar y eolico;
- evaluar cuanto solar/eolica/baterias reducen uso termico y ciclado.

## Download strategy

Para datos `Socrata` del gobierno colombiano, usa una consulta pequena primero:

```bash
python scripts/verify_datasets.py
```

Luego, cuando el manifiesto este estable, implementa los descargadores grandes con paginacion `?$limit=` y `?$offset=`.

## Nota importante sobre XM

Observacion hecha el `2026-04-21` desde este entorno:

- varios endpoints `IDEAM` y `DANE` respondieron con `200`;
- varios endpoints espejo de `XM` en `datos.gov.co` devolvieron `403` desde shell.

Eso no significa que la fuente no sirva. Para XM, la ruta mas robusta debe ser la oficial:

- repositorio/API oficial de Analitica XM: <https://github.com/EquipoAnaliticaXM/API_XM>
- noticia oficial de XM sobre el protocolo HTTPS y actualizacion de `pydataxm`: <https://www.xm.com.co/noticias/8194-actualizacion-en-el-protocolo-de-acceso-la-api-de-bi-sinergox>

La documentacion oficial de XM indica que:

- la API XM no requiere usuario ni clave;
- `pydataxm` es la via recomendada;
- desde junio de 2025 el acceso correcto debe hacerse por `HTTPS`.

En la practica:

1. Usa `datos.gov.co` para chequeos rapidos cuando responda.
2. Usa `pydataxm`/API XM como ruta principal para los datasets operativos de XM.
3. Deja NOAA, IDEAM, DANE y NASA POWER por HTTP directo.

## Precauciones

- No prometas costo exacto privado de cada generador; con estos datos puedes estimar costo sistemico observable y simulado.
- NOAA debe pasar por validacion con IDEAM antes de entrar al modelo principal.
- El modulo de gas fisico fuera de XM no esta todavia en el manifiesto principal porque exige una limpieza mas heterogenea.
