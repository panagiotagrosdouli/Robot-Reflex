# Recorded magnetometer replay

External source: [AaltoML/magnetic-data](https://github.com/AaltoML/magnetic-data/tree/b45da3bc7ab623fdef6e01247021daebf7983f29), Solin, Kok, Wahlström, Schön and Särkkä (2018), *Modeling and interpolation of the ambient magnetic field by Gaussian processes*, IEEE Transactions on Robotics 34(4), 1112–1127, [DOI](https://doi.org/10.1109/TRO.2018.2830326).

The authors recorded three calibrated magnetometers on a wheeled robot, with orientation changes corrected. This script downloads the original CSVs at a fixed commit, records SHA-256, aligns sensors by nearest timestamp within 15 ms, and compares instantaneous mean versus median on the x component after adding an artificial +30 bias to one sensor during the second quarter. The reference is the clean median, NOT a measured field ground truth; this favors median consistency and does not establish superior localization or the earlier Kalman estimator's real-world accuracy. Use independent reference measurements for those claims. Data are fetched from the original source at run time, not redistributed in this repository.

`python -m robot_reflex.recorded_replay`

The report contains three separate recorded sequences and all input hashes. No result is claimed until the workflow completes.
