# External evaluation protocol (planned, not executed)

Candidate source: [EuRoC MAV](https://projects.asl.ethz.ch/datasets/euroc-mav/). Check current dataset access and license terms; do not redistribute restricted data. Record source version, official citation, file SHA-256, sequence split, preprocessing parameters and excluded records.

Use official synchronized IMU and motion reference sequences, preserving timestamp units and coordinate conventions. A scalar three-sensor consensus model is not a full VIO or inertial navigation estimator. First implement a physically justified observation model and timestamp alignment; inject faults only on copies, predefine sequence-level splits and evaluate against independent reference motion. Report RMSE, false rejection, detection latency and failures. EuRoC alone does not provide three independent identical sensors.

Acceptance: preserve all failed trials, report confidence intervals over independent sequences/objects rather than correlated frames, and distinguish real measurements from injected faults or simulation. No external dataset results currently claimed.
