# ENSO Hydro Colombia

Scaffold de investigacion para un paper sobre estres hidrotermico en Colombia bajo ENSO/El Nino, con foco en:

- costo real del respaldo a gas cuando se modelan arranques, apagados, rampas y restricciones;
- mitigacion con solar, eolica, baterias y flexibilidad;
- pipeline reproducible con datos abiertos de XM, IDEAM, DANE, NOAA, NASA POWER y atlas globales;
- manuscrito LaTeX listo para arrancar con la mejor ruta editorial actual.

## Recomendacion editorial actual

Verificado el `2026-04-21` desde paginas oficiales y, cuando no habia velocidad oficial, con DOAJ:

- `Journal of Modern Power Systems and Clean Energy` es ahora la **primera opcion recomendada**.
- `Electric Power Systems Research` queda como **mejor fallback** si queremos una ruta mas clasica y mas rapida por Elsevier subscription.
- `Smart Energy` sigue siendo buen fit si hay presupuesto para APC.

La justificacion completa queda en:

- [docs/target_journal_assessment.md](/Users/jorgeiv500/Documents/energy/docs/target_journal_assessment.md)
- [docs/related_work_seed.md](/Users/jorgeiv500/Documents/energy/docs/related_work_seed.md)
- [docs/experiment_trend_note.md](/Users/jorgeiv500/Documents/energy/docs/experiment_trend_note.md)

## Lo que deja este scaffold

- [configs/journals.yml](/Users/jorgeiv500/Documents/energy/configs/journals.yml): matriz de journals y templates.
- [configs/datasets.yml](/Users/jorgeiv500/Documents/energy/configs/datasets.yml): manifiesto inicial de datasets verificables.
- [docs/dataset_inventory.md](/Users/jorgeiv500/Documents/energy/docs/dataset_inventory.md): inventario de datos para arrancar el experimento.
- [docs/template_matrix.md](/Users/jorgeiv500/Documents/energy/docs/template_matrix.md): editorial vs template LaTeX.
- [scripts/verify_datasets.py](/Users/jorgeiv500/Documents/energy/scripts/verify_datasets.py): auditoria ligera de accesibilidad de URLs y endpoints.
- [scripts/01_xm_catalog_audit.py](/Users/jorgeiv500/Documents/energy/scripts/01_xm_catalog_audit.py): descarga el catalogo oficial de metricas y recursos de XM.
- [scripts/02_build_hydrothermal_diagnostic.py](/Users/jorgeiv500/Documents/energy/scripts/02_build_hydrothermal_diagnostic.py): genera la primera capa diaria embalses vs gas vs precio.
- [scripts/03_build_enso_gas_cycling_panel.py](/Users/jorgeiv500/Documents/energy/scripts/03_build_enso_gas_cycling_panel.py): une ONI oficial de NOAA con arranques/paradas diarios de gas central.
- [scripts/04_build_gas_cost_proxy_panel.py](/Users/jorgeiv500/Documents/energy/scripts/04_build_gas_cost_proxy_panel.py): agrega oferta por recurso, consumo MBTU y compras netas de arranque/parada para monetizar la operacion del gas central.
- [scripts/05_run_counterfactual_renewable_displacement.py](/Users/jorgeiv500/Documents/energy/scripts/05_run_counterfactual_renewable_displacement.py): corre los primeros contrafactuales de desplazamiento de gas central con escalamiento historico de solar y eolica.
- [scripts/06_rebuild_figures_from_processed.py](/Users/jorgeiv500/Documents/energy/scripts/06_rebuild_figures_from_processed.py): rehace las figuras finales desde los CSV procesados sin depender de XM/NOAA.
- [docs/local_figure_rules.md](/Users/jorgeiv500/Documents/energy/docs/local_figure_rules.md): reglas de figuras recuperadas desde tus papers recientes.
- [configs/plotting_style.yml](/Users/jorgeiv500/Documents/energy/configs/plotting_style.yml): tipografia, tamaños y paletas de estilo editorial.
- [src/enso_hydro_colombia/xm_api.py](/Users/jorgeiv500/Documents/energy/src/enso_hydro_colombia/xm_api.py): cliente ligero para `servapibi.xm.com.co`.
- [paper/elsevier/main.tex](/Users/jorgeiv500/Documents/energy/paper/elsevier/main.tex): base compilable en `elsarticle` para `Electric Power Systems Research`.
- [paper/mpce/README.md](/Users/jorgeiv500/Documents/energy/paper/mpce/README.md): plantilla oficial `MPCE` extraida del zip local.
- [REPRODUCIBILITY.md](/Users/jorgeiv500/Documents/energy/REPRODUCIBILITY.md): modos de reproduccion local y GitHub Actions.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/verify_datasets.py
python scripts/01_xm_catalog_audit.py
python scripts/02_build_hydrothermal_diagnostic.py --start-date 2024-01-01 --end-date 2026-04-21
python scripts/03_build_enso_gas_cycling_panel.py
python scripts/04_build_gas_cost_proxy_panel.py
python scripts/05_run_counterfactual_renewable_displacement.py
python scripts/06_rebuild_figures_from_processed.py
```

Para reproducir solo los artefactos del paper sin APIs externas:

```bash
make rebuild-figures
```

Nota operativa:

- En esta sesion, varios endpoints `IDEAM` y `DANE` respondieron bien desde shell.
- El espejo `datos.gov.co` de varios datasets `XM` devolvio `403` desde shell.
- La ruta oficial `XM API` en `https://servapibi.xm.com.co` si respondio bien y ya queda integrada en el proyecto.
- El catalogo oficial de XM expone `ListadoMetricas`, `ListadoRecursos`, `Gene`, `DemaReal`, `PorcVoluUtilDiar`, `PorcApor`, `PPPrecBolsNaci`, `PrecEsca` y `PrecEscaAct`, suficientes para un primer diagnostico hidrotermico reproducible.
- El ONI oficial de NOAA/CPC ya puede bajarse y transformarse a serie mensual centrada para etiquetar dias `El Nino`, `La Nina` y `neutral` en el panel colombiano. Si NOAA no resuelve momentaneamente, el pipeline reutiliza `data/external/noaa/oni_monthly.csv`.
- Para la capa economica minima, el proyecto ya usa metricas oficiales de XM para `PrecOferDesp`, `ConsCombustibleMBTU` y `CompNetArranPara`.

## Estado local confirmado

En esta maquina ya existen:

- `elsarticle.cls`
- `latexmk`
- `pdflatex`

Eso permite arrancar el paper de Elsevier sin bajar nada adicional.

El repo tambien queda listo para GitHub:

- `LICENSE`
- `CITATION.cff`
- `.github/workflows/reproducibility.yml`
