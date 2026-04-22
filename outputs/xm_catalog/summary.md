# XM Catalog Audit

Generated at `2026-04-22T02:45:05Z`.

## Headline Counts

- Unique metric/entity pairs: `193`
- Resources in official catalog: `2138`
- Reservoirs in official catalog: `30`

## Metrics by Entity

| Entity | Unique Metrics |
|---|---:|
| `Sistema` | 98 |
| `Recurso` | 33 |
| `Agente` | 29 |
| `Embalse` | 9 |
| `Rio` | 5 |
| `Area` | 4 |
| `Enlace` | 4 |
| `RecursoComb` | 4 |
| `SubArea` | 2 |
| `Subarea` | 2 |
| `CIIU` | 1 |
| `Combustible` | 1 |
| `MercadoComercializacion` | 1 |

## Resource Types

| Type | Count |
|---|---:|
| `SOLAR` | 1881 |
| `HIDRAULICA` | 161 |
| `TERMICA` | 77 |
| `COGENERADOR` | 12 |
| `EOLICA` | 7 |

## Energy Sources

| EnerSource | Count |
|---|---:|
| `RAD SOLAR` | 1881 |
| `AGUA` | 161 |
| `GAS` | 41 |
| `CARBON` | 18 |
| `BAGAZO` | 14 |
| `VIENTO` | 7 |
| `BIOGAS` | 5 |
| `COMBUSTOLEO` | 4 |
| `ACPM` | 3 |
| `BIOMASA` | 2 |
| `GLP` | 1 |
| `JET-A1` | 1 |

## Reservoir Hydro Regions

| HydroRegion | Count |
|---|---:|
| `ANTIOQUIA` | 10 |
| `CENTRO` | 9 |
| `VALLE` | 4 |
| `ORIENTE` | 4 |
| `RIOS ESTIMADOS` | 1 |
| `CALDAS` | 1 |
| `CARIBE` | 1 |

## Notes

- This audit uses the official XM endpoint `https://servapibi.xm.com.co`.
- `ListadoRecursos` includes technology and primary energy source, which is enough for a first-pass gas/hydro/solar/wind classification.
- The official metric catalog is the source of truth for endpoint type and maximum chunk size.
