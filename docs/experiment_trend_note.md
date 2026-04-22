# Trending Experiment Direction

## Recommended experiment

**Open-data ENSO-conditioned forecast-to-decision hydrothermal flexibility test for Colombia**

This is the most defensible “trending” experiment for the repo because it aligns with what `JMPSCE`, `Applied Energy`, and `Smart Energy` are actually publishing:
- uncertainty-aware scheduling under renewable variability;
- learning-assisted dispatch;
- storage and flexibility valuation;
- climate-stress adaptation in hydro-dependent systems.

## What is already done in this repo

The current repository already supports a strong first paper layer:

1. official `XM` hydrothermal diagnostics;
2. ENSO-linked gas-response panel;
3. gas cost proxy panel;
4. renewable counterfactual replay using observed solar and wind profiles;
5. paper-style figures exported to `PNG + PDF`.

This is enough for a first paper framed as:

**How hydro stress increases gas dependence in Colombia and how observed solar-wind expansion could mitigate that dependence**

## What makes the next phase “trending”

The next phase should not be “just another LSTM forecast.” The trend is a **forecast-to-decision** design:

1. **Scenario generation**
   - ENSO-conditioned hydrology scenarios;
   - solar and wind scenarios;
   - optional demand and price scenarios.

2. **Learning block**
   - baseline: gradient boosting / random forest / SARIMAX;
   - stronger models: `TFT`, `PatchTST`, `N-HiTS`;
   - trend layer: `Chronos` or another time-series foundation model for renewable or hydrology forecasting.

3. **Decision block**
   - stochastic dispatch or rolling-horizon dispatch;
   - storage and renewable mitigation scenarios;
   - explicit metrics for avoided gas generation, avoided gas cost, and scarcity-risk reduction.

4. **Policy block**
   - compare `gas only`, `gas + solar`, `gas + wind`, `gas + solar + wind`, and `gas + solar + wind + storage`.

## Recommended paper title for the next-phase version

**ENSO-conditioned hydrothermal stress in Colombia: open-data evidence on gas dependence and renewable mitigation**

If the forecast-to-decision layer is finished, move to:

**Forecast-to-decision hydrothermal flexibility under ENSO stress in Colombia: gas dependence, renewable mitigation, and open-data reproducibility**

## Why this is a strong journal fit

This framing fits `JMPSCE` because it is:
- power-system operation and planning;
- uncertainty-aware;
- storage / flexibility / renewable integration oriented;
- computationally grounded;
- compatible with AI-assisted or learning-assisted extensions.
