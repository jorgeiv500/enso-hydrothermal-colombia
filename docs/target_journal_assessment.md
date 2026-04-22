# Target Journal Assessment

## Selected Journal

**Selected target:** [Journal of Modern Power Systems and Clean Energy (MPCE / JMPSCE)](https://www.mpce.info/mpce/site/menu/20130706094849001)

## Why this journal

`JMPSCE` is the strongest fit for the current paper direction because it combines:

1. **True no-APC route.**
   The journal states on its official APC page that it is a diamond open-access journal and that **there is no APC for authors**. All costs are currently covered by the sponsor.
   Source: [APC page](https://www.mpce.info/mpce/site/menu/20231220145642001).

2. **Direct scope match.**
   The official introduction explicitly lists:
   - distributed energy resources and storage;
   - modern power system operation and planning;
   - power system economics and markets;
   - interdependency of electricity with other large infrastructures;
   - power system modeling and computational analyses.
   Source: [Introduction](https://www.mpce.info/mpce/site/menu/20130706094849001).

3. **Current editorial momentum around AI + power-system operations.**
   The 2026 homepage shows the featured theme **“Artificial Intelligence in Power Engineering: Challenges, Prospects, and Promises”**, which is exactly the lane for a forecast-to-decision study that combines public data, stress diagnostics, renewable counterfactuals, and learning-assisted dispatch.
   Source: [JMPSCE home](https://www.mpce.info/mpce/home).

4. **Official LaTeX support.**
   The journal provides a LaTeX template via its author page and the local bundle you provided.
   Sources: [Article Template](https://www.mpce.info/mpce/site/menus/20240516163236001), [MPCE LaTeX Template.zip](/Users/jorgeiv500/Downloads/MPCE%20LaTeX%20Template.zip).

## Why not the fallback journals as first choice

### Electric Power Systems Research

[Electric Power Systems Research](https://www.sciencedirect.com/journal/electric-power-systems-research) remains the best **fallback** because the official journal page reports:
- subscription route with **no publication fee charged to authors**;
- `9` days to first decision;
- `117` days to acceptance.

It is still slightly weaker than `JMPSCE` for this exact project because:
- it is not diamond open access;
- the current paper increasingly reads as a **modern power-systems + AI + flexibility** paper rather than a conventional operations-only study;
- `JMPSCE` is currently signaling stronger appetite for AI-enabled operational power-system work.

### Energy

[Energy](https://www.sciencedirect.com/journal/energy) is a credible second fallback. Its official page reports:
- subscription route with **no publication fee charged to authors**;
- `8` days to first decision;
- `126` days to acceptance.

However, `Energy` is broader and less naturally anchored to power-system operations, dispatch, and electricity-market flexibility than `JMPSCE`.

## Figure patterns from comparable JMPSCE papers

I reviewed comparable `JMPSCE` papers and extracted the figure count and figure mix from the journal HTML/PDF layer and the provided template.

### 1. MIP-DRL ESS dispatch paper

Paper:
[A Mix-integer Programming Based Deep Reinforcement Learning Framework for Optimal Dispatch of Energy Storage System in Distribution Networks](https://www.mpce.info/mpce/article/abstract/202502019)

Observed figure count: **7 figures**

Observed figure types:
- training workflow / architecture schematic;
- optimization geometry illustration;
- test network schematic;
- learning-curve diagnostics;
- multi-panel operational trajectories;
- benchmark dispatch comparison;
- constraint-satisfaction / voltage plot.

Interpretation:
`JMPSCE` is comfortable with a **methods + system schematic + training diagnostics + operational traces** structure for learning-assisted dispatch papers.

### 2. PINN look-ahead dispatch paper

Paper:
[Look-ahead Dispatch of Power Systems Based on Linear Alternating Current Optimal Power Flow Framework with Nonlinear Frequency Constraints Using Physics-informed Neural Networks](https://www.mpce.info/mpce/article/abstract/202503004)

Observed figure count: **13 figures**

Observed figure types:
- neural-network schematic;
- PINN architecture;
- test-system structure diagram;
- multiple dynamic-frequency response curves;
- net-load / RES-output time series;
- dispatch-result plots;
- sensitivity comparisons.

Interpretation:
When the contribution is **learning-assisted dispatch plus operational validation**, the journal tolerates a relatively large figure set as long as each panel carries technical payload.

### 3. Interpretable DRO BESS planning paper

Paper:
[Interpretable Distributionally Robust Optimization for Battery Energy Storage System Planning](https://www.mpce.info/mpce/article/abstract/202505016)

Observed figure count: **9 figures**

Observed figure types:
- conceptual planning workflow;
- partitioning strategy diagram;
- regional grid map;
- optimal selection result charts;
- suboptimal comparison charts;
- detailed planning result charts.

Interpretation:
For optimization/planning papers, `JMPSCE` repeatedly uses a **conceptual method figure + case-system map + result-comparison panels** structure.

### 4. Frequency-constrained unit commitment paper

Paper:
[Multi-area Frequency-constrained Unit Commitment for Power Systems with High Penetration of Renewable Energy Sources and Induction Machine Load](https://www.mpce.info/mpce/article/abstract/202403007)

Observed figure count: **2 figures**

Interpretation:
`JMPSCE` also accepts mathematically dense papers with lean visuals, but the ML / AI / decision-support papers closer to our topic typically use **7+ figures**.

## What this means for our paper

The safest `JMPSCE` visual package is:

1. `Figure 1`: hydrothermal stress context with reservoirs, inflows, and scarcity prices.
2. `Figure 2`: ENSO phase + gas-response figure.
3. `Figure 3`: gas cost proxy vs startup-purchase divergence.
4. `Figure 4`: renewable counterfactual displacement and avoided-cost frontier.
5. `Figure 5`: experiment roadmap / forecast-to-decision architecture for the next phase with storage and stochastic dispatch.

That keeps the manuscript inside the journal’s normal visual range without bloating it.

## Template implications from the provided LaTeX package

From the local file [MPCE_jrnl.tex](/Users/jorgeiv500/Downloads/MPCE%20LaTeX%20Template.zip):
- original papers are structured around the MPCE / IEEE format;
- bitmap figures should be at least `600 dpi`;
- preferred widths are roughly one-column (`88 mm`) or full-page (`181 mm`);
- figure fonts should be `Times New Roman`.

That is why the plotting config in this repo now uses `Times New Roman` and exports both `PNG` and `PDF`.

## Final editorial decision

Use `JMPSCE` as the primary target.

Use `Electric Power Systems Research` as the backup if:
- the final paper stays more classical and less AI-facing;
- or if `JMPSCE` reviewers push for a stronger pure-power-systems formulation than we can reasonably provide.
