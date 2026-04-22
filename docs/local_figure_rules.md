# Local Figure Rules Recovered From Recent Papers

These rules were extracted from recent projects under `/Users/jorgeiv500/Documents/` and are the working instructions for new paper figures in this repository.

## Source files reviewed

- [`social-eq/docs/jtg_figure_style_notes.md`](/Users/jorgeiv500/Documents/social-eq/docs/jtg_figure_style_notes.md)
- [`facies-ml/manuscript_ctf/figure_style_directives.md`](/Users/jorgeiv500/Documents/facies-ml/manuscript_ctf/figure_style_directives.md)
- [`ia medicina/metadata/ijmi_figure_redesign.md`](/Users/jorgeiv500/Documents/ia%20medicina/metadata/ijmi_figure_redesign.md)
- [`ia medicina/docs/figure_plan_ijmi.md`](/Users/jorgeiv500/Documents/ia%20medicina/docs/figure_plan_ijmi.md)
- [`ia medicina/configs/plotting_config.yml`](/Users/jorgeiv500/Documents/ia%20medicina/configs/plotting_config.yml)
- [`geotecnia/guia_integracion_figuras.md`](/Users/jorgeiv500/Documents/geotecnia/guia_integracion_figuras.md)

## Operational rules to follow here

1. Default to horizontal compositions.
   Wide left-to-right panels and small multiples are preferred over tall stacks.

2. Use white or near-white backgrounds only.
   Figures should look editorial and printable, not like dashboards.

3. Keep legends outside the data region whenever possible.
   Prefer bottom or top-right placement outside the main payload.

4. Every title must answer a question.
   Titles should state what is being compared, diagnosed, or explained.

5. Every panel must carry quantitative payload.
   No ornamental panels, no decorative workflow blocks without counts or metrics.

6. Separate context, benchmark, and interpretation.
   Do not mix baseline geography, sensitivity, and explainability into one overloaded figure.

7. Maps only when they add information unavailable in tables or line plots.

8. Export both raster and vector outputs.
   PNG is convenient for drafting; PDF is preferred for submission handling.

9. Use restrained editorial colors.
   One main ink, one muted ink, one grid color, and a small accent palette are enough.

10. Keep panel typography compact and paper-oriented.
   The strongest recent local config used:
   - `figure_dpi: 500`
   - `font_family: DejaVu Sans`
   - `font_size: 8.2`
   - `title_size: 9.3`
   - `label_size: 8.0`
   - `tick_size: 7.2`
   - target widths around `90 mm`, `140 mm`, and `190 mm`

11. Allow a journal-specific font override when the target template is explicit.
   For `Journal of Modern Power Systems and Clean Energy`, use `Times New Roman` inside figures because the official LaTeX template requests it.

## How this project should apply them

- Use horizontal comparison figures for counterfactual scenarios.
- Keep hydrology, gas response, and counterfactual outcomes as separate layers inside the same figure only if each panel answers a distinct question.
- Prefer direct scenario deltas, avoided-cost bars, and frontier plots over decorative system diagrams.
- Save final paper-facing figures to both `.png` and `.pdf`.
