# Inside the Traffic: A Research Dataset for Network Intrusion Detection

**One controlled network. Multiple attack patterns. Two optimization studies.**

This repository accompanies our research on using network-flow data to study
intrusion detection and attack classification. It documents a dataset collected
in a controlled environment containing benign activity and traffic associated
with web and network attacks.

The dataset has supported two complementary studies: one explores
**Decision Tree + Slime Mould Algorithm (DT–SMA)**, and the other investigates
**Decision Tree + Grey Wolf Optimization (DT–GWO)**. Together, these studies
examine how metaheuristic optimization can help tune a decision-tree
classifier for network traffic analysis.

> **Research use:** The dataset is intended for studying flow-based intrusion
> detection and attack classification. It is not a live threat feed or a
> guarantee of performance on other networks.

## What’s in the traffic?

The collection includes benign activity and traffic associated with:

- Denial of Service (DoS)
- Cross-Site Scripting (XSS)
- SQL injection
- Session exploitation
- Payload injection
- Keylogger malware
- Man-in-the-middle (MITM)

Traffic was captured in a controlled network environment and processed into
flow-level features for analysis. Check the accompanying data dictionary and
metadata for the exact files, labels, and processing details.

## Why this dataset?

Public benchmarks are valuable, but they cannot represent every collection
environment or research question. This dataset offers a documented,
author-generated collection that can be used to explore classification
methods on the traffic described in our studies.

The OPSEARCH study also evaluates CICIDS2017. That benchmark dataset is
separate and is **not included** here.

## Start here

1. Read the collection and preprocessing notes in `metadata/`.
2. Check the feature and label definitions in `data_dictionary/`.
3. Review the dataset files in `data/`.
4. Cite the relevant publication if you use this dataset.

## Publications

- **DT–SMA:** Jha, R. S., and Saini, H. “Meta-Heuristic Intrusion Detection:
  Slime Mould Optimization for Attack Classification in Network Traffic.”
  *2025 IEEE 17th International Conference on Computational Intelligence
  and Communication Networks (CICN).*  
  [https://doi.org/10.1109/CICN.2025.11367838](https://doi.org/10.1109/CICN.2025.11367838)

- **DT–GWO:** Jha, R. S., and Saini, H. “Meta-heuristic intrusion detection:
  grey wolf optimization (GWO) for attack classification in network traffic.”
  *OPSEARCH.*  
  [https://doi.org/10.1007/s12597-026-01164-4](https://doi.org/10.1007/s12597-026-01164-4)

## Building on this work

This repository provides a documented starting point for further research
on network traffic classification. Future studies may explore how these
data and methods relate to broader questions such as unseen attacks,
changing traffic patterns, and adaptive intrusion detection.

## Dataset use and license

Use this dataset for research and education, subject to the license stated
in this repository. **Add a license only after confirming you have the
right to release the data under it.**

Before publication, review the files for credentials, personal information,
or network identifiers that should not be made public.

## Contact

For questions about the dataset, contact the corresponding author listed in
the publications.
