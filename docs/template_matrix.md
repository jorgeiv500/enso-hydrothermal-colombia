# Template Matrix

## Practical answer

Si quieres empezar hoy con el menor costo de conversion entre journals serios, usa `Elsevier elsarticle`.

## By Editorial

| Editorial | Journal examples here | Template | Official source | Nota practica |
|---|---|---|---|---|
| Elsevier | EPSR, Applied Energy, Energy, Smart Energy, SEGAN, Energy and AI | `elsarticle` | <https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions> | La opcion mas eficiente para este proyecto |
| Springer Nature | Energy Systems | Springer Nature LaTeX template | <https://support.springernature.com/en/support/solutions/articles/6000127538-submit-a-latex-manuscript-to-a-springer-journal-using-overleaf> | Buena segunda base, pero hoy no te ahorra mas que Elsevier |
| IEEE | IEEE OAJPE y Transactions/PES | IEEE article templates + PES OAJPE LaTeX zip | <https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/authoring-tools-and-templates/> | Muy util si decides moverlo a IEEE |
| Wiley / IET | IET Renewable Power Generation | Wiley NJD LaTeX template | <https://authors.wiley.com/author-resources/Journal-Authors/Prepare/new-journal-design.html> | Conviene si ya eliges IET |
| MDPI | Energies | MDPI LaTeX template | <https://www.mdpi.com/authors/latex> | Facil y rapido, pero no es mi primera ruta |
| MPCE platform | JMPSCE | MPCE LaTeX template | <https://www.mpce.info/mpce/site/menus/20240516163236001> | Oficial y especifico del journal |

## Local machine check

Comprobado en esta maquina el `2026-04-21`:

- `elsarticle.cls` disponible en TeX Live local.
- `latexmk` disponible.
- `pdflatex` disponible.

## Recommendation

1. Escribe el paper en `paper/elsevier/main.tex`.
2. Mantiene secciones limpias y figuras externas.
3. Si luego cambias a `JMPSCE` o IEEE, conviertes estilo, no contenido.
