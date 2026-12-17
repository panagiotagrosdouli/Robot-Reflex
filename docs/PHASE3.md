# Phase 3 — robustness evaluation

Robust scalar fusion with three redundant sensors, median consensus and explicit prediction fallback when fewer than two observations agree. Compare prediction and conventional fusion under single faults and common-mode failures. Common-mode bias is not identifiable from agreement alone.

```bash
python -m robot_reflex.consensus --seeds 30 --steps 120
```

All seeds and all outcomes are kept. Policies share exogenous scenarios; policy-specific decisions may differ. The scenarios and hyperparameters are illustrative, not calibrated; results are descriptive and not evidence of physical performance or novelty. Report negative outcomes and separate in-distribution from external validation.
