# Elsevier Manuscript Stub

Esta carpeta arranca con `elsarticle`, que hoy es la ruta mas eficiente porque:

- `Electric Power Systems Research` es la mejor opcion actual;
- `Applied Energy`, `Energy`, `SEGAN`, `Smart Energy` y `Energy and AI` reutilizan la misma base LaTeX;
- en esta maquina ya existe `elsarticle.cls`.

## Compile

```bash
cd paper/elsevier
latexmk -pdf -interaction=nonstopmode main.tex
```

## Current target journal

```tex
\journal{Electric Power Systems Research}
```

## Planned paper angle

Current working title:

`Can solar and wind reduce gas-backup cycling costs during El Nino? An open-data stochastic hydrothermal dispatch study for Colombia`

Core claim:

The paper should test whether Colombia's hydro-backed-by-gas structure becomes expensive under ENSO stress once startup, shutdown, ramping, part-load operation and reservoir pressure are modeled explicitly, and whether solar, wind, storage and demand flexibility reduce that cost.
