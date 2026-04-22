# Journal Shortlist

Verificado el `2026-04-21`. Se usaron paginas oficiales del journal/editorial; cuando una revista no publica un tiempo oficial util, se marca de forma explicita si el dato viene de DOAJ.

## Recomendacion

La mejor ruta para este paper, si quieres una revista buena, tecnica y relativamente rapida sin APC obligatorio, es:

`Electric Power Systems Research`

La mejor ruta sin APC real y con template LaTeX oficial es:

`Journal of Modern Power Systems and Clean Energy`

La mejor ruta si decides pagar APC porque el paper queda muy fuerte en AI + energia + scheduling es:

`Smart Energy`

## Decision Matrix

| Journal | Editorial | Modelo | Velocidad visible | APC / no APC | LaTeX | Veredicto |
|---|---|---|---|---|---|---|
| Electric Power Systems Research | Elsevier | Hibrida | 9 dias a primera decision; 117 dias a aceptacion | OA `USD 2870`; subscription sin APC | `elsarticle` | Primera opcion |
| Journal of Modern Power Systems and Clean Energy | IEEE / State Grid | Diamond OA | DOAJ: 13 semanas promedio envio-publicacion | Sin APC | MPCE LaTeX template | Mejor backup no-APC |
| Smart Energy | Elsevier | OA | 2 dias a primera decision; 4 dias aceptacion-online | `USD 3370` | `elsarticle` | Mejor fit OA si hay presupuesto |
| Sustainable Energy, Grids and Networks | Elsevier | Hibrida | 6 dias a primera decision; 186 dias a aceptacion | subscription sin APC | `elsarticle` | Muy buen fit, pero mas lenta |
| Applied Energy | Elsevier | Hibrida | no la puse como "rapida" porque el riesgo editorial es alto para este caso | subscription sin APC | `elsarticle` | Ambiciosa |
| Energy | Elsevier | Hibrida | 8 dias a primera decision; 126 dias a aceptacion | OA `USD 4050`; subscription sin APC | `elsarticle` | Posible, no primera ruta |
| Energy Systems | Springer Nature | Hibrida | velocidad no expuesta en la portada | OA `GBP 2590 / USD 3490 / EUR 2890`; subscription sin APC | Springer Nature template | Alternativa no-Elsevier |
| IEEE Open Access Journal of Power and Energy | IEEE | OA | objetivo de 10 semanas envio-publicacion | IEEE OA, confirmar cargo exacto del journal | IEEE templates + OAJPE LaTeX | Backup IEEE rapido |
| IET Renewable Power Generation | Wiley / IET | OA | 67 dias a primera decision | `USD 3500` | Wiley NJD template | Mas lenta |
| Energies | MDPI | OA | 17 dias a primera decision | `CHF 2600` | MDPI LaTeX template | Backup pragmatico |

## Por que EPSR primero

La pagina oficial de `Electric Power Systems Research` publica justo lo que necesitamos para el framing del manuscrito: generacion, transmision, distribucion, utilizacion, estudios de sistemas, planeacion, optimizacion, estabilidad y seguridad. Eso calza mejor con:

- unit commitment hidrotermico;
- costos de arranque/parada y ciclado del gas;
- confiabilidad;
- mitigacion con solar, eolica y almacenamiento;
- modelado y optimizacion bajo ENSO.

No te obliga a APC si vas por subscription, y la velocidad oficial visible es competitiva.

## Que estan publicando de verdad

No me quede solo con el scope. Mire evidencia reciente de temas publicados o promovidos:

- `Smart Energy` muestra en febrero de 2026 un paper colombiano: *Forecasting day-ahead hydropower bids in the Colombian electricity market: A two-stage machine learning framework*. Eso confirma interes real en `Colombia + hidroelectricidad + ML`.
- La misma pagina de `Smart Energy` muestra en febrero de 2026 un paper de `BESS sizing optimization` con MILP y otro de `stochastic net load optimization`. Eso es exactamente la familia de trabajos a la que se parece tu idea.
- `Journal of Modern Power Systems and Clean Energy` tiene articulos recientes sobre `learning-aided collaborative optimization`, `generation portfolio optimization for low-inertia grids` y `wind power uncertainty`. Eso muestra recepcion real de optimizacion, incertidumbre y aprendizaje en power systems.
- `Energy and AI` no es buena solo por scope; la portada actual y sus special issues muestran foco en `AI for predictive analysis`, `data-driven approaches`, `optimization algorithms` y `hybrid data-driven and physical modelling`.
- `Energy` en su propia pagina dice explicitamente que para papers de `pure electric energy` da prioridad a `Smart Energy`. Eso la baja como ruta principal para este proyecto.

## Template LaTeX

La matriz completa esta en [template_matrix.md](/Users/jorgeiv500/Documents/energy/docs/template_matrix.md), pero la conclusion operativa es simple:

- Si vas por Elsevier, arranca ya con `elsarticle`.
- Si quieres dejar abierta la opcion `JMPSCE`, conserva una estructura modular y luego portas al template MPCE.
- Si contemplas IEEE, el template existe y PES publica incluso un zip especifico para `OAJPE`.

## Fuentes verificadas

- EPSR homepage: <https://www.sciencedirect.com/journal/electric-power-systems-research>
- Elsevier LaTeX instructions: <https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions>
- Smart Energy homepage: <https://www.sciencedirect.com/journal/smart-energy>
- Energy and AI homepage: <https://www.sciencedirect.com/journal/energy-and-ai>
- SEGAN homepage: <https://www.sciencedirect.com/journal/sustainable-energy-grids-and-networks>
- Energy homepage: <https://www.sciencedirect.com/journal/energy>
- Energy Systems scope: <https://link.springer.com/journal/12667/aims-and-scope>
- Energy Systems publishing model/APC: <https://link.springer.com/journal/12667/how-to-publish-with-us>
- Springer Nature LaTeX support: <https://support.springernature.com/en/support/solutions/articles/6000127538-submit-a-latex-manuscript-to-a-springer-journal-using-overleaf>
- MPCE article template: <https://www.mpce.info/mpce/site/menus/20240516163236001>
- MPCE APC page: <https://www.mpce.info/mpce/site/menu/20231220145642001>
- MPCE speed estimate via DOAJ: <https://doaj.org/toc/2196-5420>
- IEEE Author Center templates: <https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/authoring-tools-and-templates/>
- IEEE PES OAJPE template page: <https://ieee-pes.org/publications/authors-kit/templates-and-sample-of-pes-technical-papers/>
- IEEE Open topical journals: <https://open.ieee.org/publishing-options/topical-journals/>
- Wiley NJD LaTeX template: <https://authors.wiley.com/author-resources/Journal-Authors/Prepare/new-journal-design.html>
- IET Renewable Power Generation journal detail: <https://www.wiley.com/en-gb/publish/journal-finder/iet-renewable-power-generation/17521424>
- MDPI LaTeX page: <https://www.mdpi.com/authors/latex>
- Energies instructions: <https://www.mdpi.com/journal/energies/instructions>
- Energies stats: <https://www.mdpi.com/journal/energies/stats>
