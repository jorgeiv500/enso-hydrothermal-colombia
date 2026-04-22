# Related Work Seed for JMPSCE Submission

## Positioning paragraph

The paper should be positioned at the intersection of four active streams. First, `JMPSCE` has an established line of work on **uncertainty-aware unit commitment and dispatch**, ranging from reserve allocation under wind uncertainty to frequency-constrained unit commitment in renewable-rich systems. Second, the journal is currently publishing **learning-assisted operational models**, including deep reinforcement learning, physics-informed neural networks, and other learning-to-optimize approaches for dispatch. Third, `JMPSCE` is clearly interested in **flexibility valuation and storage-mediated operational support**, which is central to the gas-versus-renewables question in Colombia. Fourth, the broader literature in `Applied Energy`, `Energy`, and `Smart Energy` is moving toward **forecast-to-decision frameworks** that integrate stochastic optimization, deep learning, water stress, and renewable-storage mitigation. Our paper sits exactly in that seam: it does not just diagnose El Niño exposure, and it does not just forecast renewables; it quantifies how ENSO-linked hydro stress translates into gas dependence and how solar-wind portfolios could mitigate that dependence in an openly reproducible Colombian setting.

## Natural citation narrative for the introduction / discussion

Recent `JMPSCE` papers show that the journal is already receptive to optimization under renewable uncertainty and flexibility constraints. The uncertainty-aware operations line includes **Improved deterministic reserve allocation method for multi-area unit scheduling and dispatch under wind uncertainty** and **Multi-area Frequency-constrained Unit Commitment for Power Systems with High Penetration of Renewable Energy Sources and Induction Machine Load**, both of which treat renewable variability as a first-order scheduling problem rather than a side constraint. The learning-assisted operations line is now even more explicit: **Low-carbon Economic Dispatch of Electricity-Heat-Gas Integrated Energy Systems Based on Deep Reinforcement Learning**, **A Mix-integer Programming Based Deep Reinforcement Learning Framework for Optimal Dispatch of Energy Storage System in Distribution Networks**, and **Look-ahead Dispatch of Power Systems Based on Linear Alternating Current Optimal Power Flow Framework with Nonlinear Frequency Constraints Using Physics-informed Neural Networks** all show that `JMPSCE` is willing to publish AI-assisted dispatch papers when the operational model remains technically grounded. The same is true for cross-domain and flexibility work, as shown by **Learning-aided Collaborative Optimization of Power, Hydrogen, and Transportation Networks**, **Sharing Mobilized Energy Storage for Temporal-spatial Coordination of Transportation and Power Systems**, **Interpretable Distributionally Robust Optimization for Battery Energy Storage System Planning**, **Cost-aware Flexibility Evaluation for Microgrids**, **A Clearing Mechanism with Reduced Computational Complexity for Spot Flexibility Markets**, and **Optimal Operation with Dynamic Partitioning Strategy for Centralized Shared Energy Storage Station with Integration of Large-scale Renewable Energy**. This means our paper does not need to invent a new editorial lane; it needs to connect Colombia’s hydro-gas-renewables problem to the journal’s existing conversation on uncertainty, flexibility, and AI-assisted operations. That argument can be strengthened by the 2026 `JMPSCE` theme on artificial intelligence in power engineering, including **A Brief History of Application of Artificial Intelligence to Power Systems**, which frames AI as an operations-enabling tool rather than an end in itself.

The broader energy-systems literature gives the external backbone. In `Applied Energy`, **Distributionally robust hydro-thermal-wind economic dispatch** remains a foundational reference for explicitly co-optimizing hydro, thermal, and wind flexibility under uncertainty. More recent `Applied Energy` work moves toward richer hybrid systems and stochastic decision pipelines, including **A multi-stage stochastic dispatching method for electricity-hydrogen integrated energy systems driven by model and data**, **Medium-term multi-stage distributionally robust scheduling of hydro-wind-solar complementary systems in electricity markets considering multiple time-scale uncertainties**, and **A stochastic optimization framework for short-term peak shaving in hydro-wind-solar hybrid renewable energy systems under source-load dual uncertainties**. In `Energy`, **Integrating renewable energy for power security under water stress scenarios due to climate change: Strategies and opportunities** is especially useful because it directly links hydropower vulnerability, storage, gas displacement, and climate stress. Finally, for the “trending but serious” AI angle, `Applied Energy` is already publishing foundation-model and AI-system discussions such as **SolarFM: Spatio-temporal solar irradiance forecasting based on time series foundation model** and **Large Language Models Meet Energy Systems: Opportunities, Challenges, and Future Perspectives**. These references help justify the next phase of our project: a forecast-to-decision experiment where ENSO-conditioned scenario generation feeds a renewable-gas-hydro dispatch model, instead of stopping at descriptive diagnostics.

## Recommended JMPSCE citation bank

Use at least ten of these in the manuscript body. They map cleanly to the paper’s core claims.

1. [A Brief History of Application of Artificial Intelligence to Power Systems](https://doi.org/10.35833/MPCE.2025.001004) — `JMPSCE`, 2026.
2. [Improved deterministic reserve allocation method for multi-area unit scheduling and dispatch under wind uncertainty](https://doi.org/10.1007/s40565-019-0499-4) — `JMPSCE`, 2019.
3. [Multi-area Frequency-constrained Unit Commitment for Power Systems with High Penetration of Renewable Energy Sources and Induction Machine Load](https://www.mpce.info/mpce/article/abstract/202403007) — `JMPSCE`, 2024.
4. [Low-carbon Economic Dispatch of Electricity-Heat-Gas Integrated Energy Systems Based on Deep Reinforcement Learning](https://doi.org/10.35833/MPCE.2022.000671) — `JMPSCE`, 2023.
5. [A Mix-integer Programming Based Deep Reinforcement Learning Framework for Optimal Dispatch of Energy Storage System in Distribution Networks](https://doi.org/10.35833/MPCE.2024.000391) — `JMPSCE`, 2025.
6. [Look-ahead Dispatch of Power Systems Based on Linear Alternating Current Optimal Power Flow Framework with Nonlinear Frequency Constraints Using Physics-informed Neural Networks](https://doi.org/10.35833/MPCE.2024.000452) — `JMPSCE`, 2025.
7. [Learning-aided Collaborative Optimization of Power, Hydrogen, and Transportation Networks](https://doi.org/10.35833/MPCE.2024.000563) — `JMPSCE`, 2025.
8. [Sharing Mobilized Energy Storage for Temporal-spatial Coordination of Transportation and Power Systems](https://doi.org/10.35833/MPCE.2023.000976) — `JMPSCE`, 2025.
9. [Interpretable Distributionally Robust Optimization for Battery Energy Storage System Planning](https://doi.org/10.35833/MPCE.2024.000974) — `JMPSCE`, 2025.
10. [Cost-aware Flexibility Evaluation for Microgrids](https://doi.org/10.35833/MPCE.2024.000469) — `JMPSCE`, 2025.
11. [A Clearing Mechanism with Reduced Computational Complexity for Spot Flexibility Markets](https://doi.org/10.35833/MPCE.2024.000264) — `JMPSCE`, 2025.
12. [Optimal Operation with Dynamic Partitioning Strategy for Centralized Shared Energy Storage Station with Integration of Large-scale Renewable Energy](https://doi.org/10.35833/MPCE.2023.000345) — `JMPSCE`, 2024.

## Broader base from Applied Energy / Energy / Smart Energy

1. [Distributionally robust hydro-thermal-wind economic dispatch](https://doi.org/10.1016/j.apenergy.2016.04.060) — `Applied Energy`, 2016.
2. [A multi-stage stochastic dispatching method for electricity-hydrogen integrated energy systems driven by model and data](https://doi.org/10.1016/j.apenergy.2024.123668) — `Applied Energy`, 2024.
3. [Medium-term multi-stage distributionally robust scheduling of hydro-wind-solar complementary systems in electricity markets considering multiple time-scale uncertainties](https://doi.org/10.1016/j.apenergy.2023.121371) — `Applied Energy`, 2023.
4. [A stochastic optimization framework for short-term peak shaving in hydro-wind-solar hybrid renewable energy systems under source-load dual uncertainties](https://doi.org/10.1016/j.apenergy.2025.126597) — `Applied Energy`, 2025.
5. [Integrating renewable energy for power security under water stress scenarios due to climate change: Strategies and opportunities](https://doi.org/10.1016/j.energy.2025.136169) — `Energy`, 2025.
6. [SolarFM: Spatio-temporal solar irradiance forecasting based on time series foundation model](https://doi.org/10.1016/j.apenergy.2026.127532) — `Applied Energy`, 2026.
7. [Forecasting day-ahead hydropower bids in the Colombian electricity market: A two-stage machine learning framework](https://doi.org/10.1016/j.segy.2025.100221) — `Smart Energy`, 2026.

## What to cite for each claim

### If the sentence is about uncertainty-aware scheduling

Use:
- MPCE reserve allocation paper;
- MPCE frequency-constrained UC paper;
- Applied Energy hydro-thermal-wind DRO paper.

### If the sentence is about learning-assisted dispatch

Use:
- MPCE DRL economic dispatch paper;
- MPCE MIP-DRL ESS dispatch paper;
- MPCE PINN look-ahead dispatch paper;
- Applied Energy data-driven multi-stage dispatch paper.

### If the sentence is about flexibility and storage as mitigation

Use:
- MPCE cost-aware flexibility paper;
- MPCE spot flexibility market paper;
- MPCE shared-energy-storage operation paper;
- MPCE BESS planning paper;
- Energy water-stress paper.

### If the sentence is about the next-phase trend

Use:
- JMPSCE 2026 AI theme paper;
- SolarFM;
- Smart Energy Colombian hydropower bids paper;
- Applied Energy hydro-wind-solar stochastic peak-shaving paper.
