# Dataset Audit

Generated at `2026-04-22T02:51:22Z`.

| Dataset | Category | Status | HTTP | URL |
|---|---|---|---|---|
| `xm_metric_catalog` | `catalog` | `ok` | `200` | https://servapibi.xm.com.co/Lists |
| `xm_resource_catalog` | `catalog` | `ok` | `200` | https://servapibi.xm.com.co/Lists |
| `xm_embalse_catalog` | `catalog` | `ok` | `200` | https://servapibi.xm.com.co/Lists |
| `xm_generation_system` | `core_operation` | `ok` | `200` | https://servapibi.xm.com.co/hourly |
| `xm_generation_resource` | `core_operation` | `ok` | `200` | https://servapibi.xm.com.co/hourly |
| `xm_demand_system` | `core_operation` | `ok` | `200` | https://servapibi.xm.com.co/hourly |
| `xm_reservoir_pct` | `core_hydrology` | `ok` | `200` | https://servapibi.xm.com.co/daily |
| `xm_inflows_pct` | `core_hydrology` | `ok` | `200` | https://servapibi.xm.com.co/daily |
| `xm_weighted_spot_price` | `market_stress` | `ok` | `200` | https://servapibi.xm.com.co/daily |
| `xm_scarcity_price` | `market_stress` | `ok` | `200` | https://servapibi.xm.com.co/daily |
| `xm_scarcity_activation_price` | `market_stress` | `ok` | `200` | https://servapibi.xm.com.co/daily |
| `ideam_precipitacion` | `national_climate_validation` | `ok` | `200` | https://www.datos.gov.co/resource/s54a-sgyg.csv?$limit=5 |
| `ideam_temperatura_aire` | `national_climate_validation` | `ok` | `200` | https://www.datos.gov.co/resource/sbwg-7ju4.csv?$limit=5 |
| `ideam_catalogo_estaciones` | `national_climate_validation` | `ok` | `200` | https://www.datos.gov.co/resource/hp9r-jxuu.csv?$limit=5 |
| `dane_divipola_municipios` | `geography` | `ok` | `200` | https://www.datos.gov.co/resource/gdxc-w37w.csv?$limit=5 |
| `dane_divipola_geo` | `geography` | `ok` | `200` | https://www.datos.gov.co/resource/vafm-j2df.csv?$limit=5 |
| `noaa_oni` | `enso_core` | `ok` | `200` | https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php |
| `noaa_nino34` | `enso_core` | `ok` | `200` | https://psl.noaa.gov/data/timeseries/month/Nino34/ |
| `noaa_nmme` | `seasonal_forecast` | `ok` | `200` | https://www.cpc.ncep.noaa.gov/products/NMME/ |
| `noaa_cfsv2` | `seasonal_forecast` | `ok` | `200` | https://www.cpc.ncep.noaa.gov/products/people/wwang/cfsv2fcst/ |
| `noaa_cpc_global_precip` | `historical_climate` | `ok` | `200` | https://psl.noaa.gov/data/gridded/data.cpc.globalprecip.html |
| `nasa_power_hourly` | `renewable_resource` | `ok` | `200` | https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=T2M,WS10M,ALLSKY_SFC_SW_DWN&community=RE&longitude=-74.0817&latitude=4.6097&start=20250101&end=20250102&format=JSON |
| `global_solar_atlas` | `renewable_resource` | `ok` | `200` | https://globalsolaratlas.info/map?r=COL |
| `global_wind_atlas` | `renewable_resource` | `ok` | `200` | https://globalwindatlas.info/en/area/Colombia |

## Notes

- This is a lightweight accessibility audit, not a full schema or coverage audit.
- Socrata endpoints are checked with small `?$limit=5` reads to avoid heavy downloads.
- Climate/resource pages are only checked for HTTP reachability here; full download parsers still need to be implemented.
