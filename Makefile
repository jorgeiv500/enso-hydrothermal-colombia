.PHONY: audit-datasets xm-catalog hydrothermal-diagnostic enso-gas-cycling gas-cost-proxy renewable-counterfactual rebuild-figures manuscript clean all

all: audit-datasets xm-catalog hydrothermal-diagnostic enso-gas-cycling gas-cost-proxy renewable-counterfactual manuscript

audit-datasets:
	python scripts/verify_datasets.py

xm-catalog:
	python scripts/01_xm_catalog_audit.py

hydrothermal-diagnostic:
	python scripts/02_build_hydrothermal_diagnostic.py

enso-gas-cycling:
	python scripts/03_build_enso_gas_cycling_panel.py

gas-cost-proxy:
	python scripts/04_build_gas_cost_proxy_panel.py

renewable-counterfactual:
	python scripts/05_run_counterfactual_renewable_displacement.py

rebuild-figures:
	python scripts/06_rebuild_figures_from_processed.py
	python scripts/05_run_counterfactual_renewable_displacement.py

manuscript:
	cd paper/elsevier && latexmk -pdf -interaction=nonstopmode main.tex

clean:
	rm -f paper/elsevier/*.aux paper/elsevier/*.bbl paper/elsevier/*.bcf paper/elsevier/*.blg paper/elsevier/*.fdb_latexmk paper/elsevier/*.fls paper/elsevier/*.log paper/elsevier/*.out paper/elsevier/*.pdf paper/elsevier/*.run.xml
