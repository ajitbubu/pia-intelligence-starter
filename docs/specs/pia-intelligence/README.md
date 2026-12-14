# PIA Intelligence Engine — SDD entry point
Data Safeguard | ML-first, LLM-free default.

Read spec.md → architecture.md → model-development.md → data-model.md → api-contract.md → privacy-ai-firewall.md → threat-model.md → plan.md → tasks.md → acceptance-criteria.md. diagrams/ contains Mermaid; schemas/ contains Solr, API, graph and dataset contracts; examples/ contains deliberately bounded Python reference implementation and adapter examples; fixtures/ synthetic data; tests/ executable tests; deployment/ local reference container setup.

This ZIP is a design and runnable local logic starter, not a full product or integration. No existing repository or PIA/RoPA/CDD contracts were supplied. No live customer data or installed model weights. Production decisions remain explicit open gates. Copy docs/specs/pia-intelligence/ into the intended repository after review; do not overwrite root instruction files.

Run from this directory:
```sh
python -m unittest discover -s tests -v
python examples/demo.py
```
For optional model development install approved, locked dependencies and local model artifacts as described in model-development.md. No download at runtime. See deployment/README.md for Docker reference. See validation.md for actual test results.
