# Fault-aware redundant sensor fusion

**Working manuscript — not submitted; novelty and external validation pending.**

## Abstract
We investigate fault-aware redundant sensor fusion using reproducible controlled synthetic experiments and a ROS 2 Jazzy research adapter. Across 30 seeds per regime, mean RMSE under drift was 0.42009 ungated, 0.09512 gated, and 0.08874 consensus. Under common-mode bias, consensus RMSE was 1.47926 versus 0.24843 gated. Consensus alone cannot identify shared bias. The findings are conditional on the constructed scenario generator and are not hardware evidence.

## Method
A scalar prediction/update filter, innovation gating, and median-consensus rejection with three redundant scalar sensors. A controlled ROS 2 request transports a batch of observations and returns estimates and rejected indices. Compare policies on shared exogenous scenarios; retain all seeds and failure outcomes.

## Results
Across 30 seeds per regime, mean RMSE under drift was 0.42009 ungated, 0.09512 gated, and 0.08874 consensus. Under common-mode bias, consensus RMSE was 1.47926 versus 0.24843 gated. Consensus alone cannot identify shared bias. See [benchmark run](https://github.com/panagiotagrosdouli/Robot-Reflex/actions/runs/50030709964) and [figure](../docs/figures/phase3.svg). 12 unit tests passed in the ROS 2 container and a valid request plus an invalid request were evaluated over DDS in [the integration run](https://github.com/panagiotagrosdouli/Robot-Reflex/actions/runs/50031704439).

## Limitations
Descriptive means do not establish significance or novelty. No calibrated physical dynamics, real robot deployment, or independent dataset performance is claimed. The adapter is research-only JSON transport, not a safety-rated controller.

## External evaluation
Use official synchronized IMU and motion reference sequences, preserving timestamp units and coordinate conventions. A scalar three-sensor consensus model is not a full VIO or inertial navigation estimator. First implement a physically justified observation model and timestamp alignment; inject faults only on copies, predefine sequence-level splits and evaluate against independent reference motion. Report RMSE, false rejection, detection latency and failures. EuRoC alone does not provide three independent identical sensors.

## Data availability
Synthetic scripts and CI artifacts are available in this repository. Proposed external source: [EuRoC MAV](https://projects.asl.ethz.ch/datasets/euroc-mav/); no external data copied or evaluated in this draft.
