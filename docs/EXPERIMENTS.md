# Experimental protocol

## Hypothesis
Innovation-gated scalar sensor fusion with fault isolation and recovery.

## Method
Run the CLI with seeds 0 through 29, holding the number of steps fixed at 100. Preserve every run's JSON, including failures. Do not tune on the evaluation seeds. Report per-seed outcomes and uncertainty intervals; distinguish paired comparisons from unpaired ones.

## Outcomes
Paired RMSE, rejected measurements and fault detection precision/recall. The simulated sensor bias is not supplied to the estimator.

## Limitations
This is a constructed simulation and not evidence of hardware performance or scientific novelty. Parameters are illustrative rather than calibrated. No measured results are included until the experiment is executed.
