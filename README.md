# Inside the Traffic: A Research Dataset for Network Intrusion Detection

**One controlled network. Multiple attack patterns. Two optimization studies.**

How well can a decision tree distinguish normal network activity from different
kinds of attacks? We collected network traffic in a controlled environment and
used it to explore that question in two studies. The first used the Slime Mould
Algorithm (DT–SMA), and the second used Grey Wolf Optimization (DT–GWO).

## Download the dataset

**[Browse and download the dataset on OneDrive](https://dituni-my.sharepoint.com/:f:/r/personal/ravi_shankar_jha_dituniversity_edu_in/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fravi%5Fshankar%5Fjha%5Fdituniversity%5Fedu%5Fin%2FDocuments%2FPhd%20Data%2FDATA%5FPreProcessed%2FMy%5Fdata%5FCICFlow%2FCIC%5Fflow%2FDataSet&share=cgq%5F%2DtOX910AR5uieBPJLb2tEgUDRw09ggxM7XSCf8zx55A8hg)**

The dataset files are hosted on OneDrive because of their size. This README
describes the collection and links to the studies that used it.

## What’s in the traffic?

CICFlowMeter was used to extract flow features from network captures. The
collection covers benign activity and traffic associated with seven attack
categories described in the papers:

- Denial of Service (DoS)
- Cross-Site Scripting (XSS)
- SQL injection
- Session exploitation
- Payload injection
- Keylogger malware
- Man-in-the-middle (MITM)

The OPSEARCH paper also reports a separate evaluation on the public CICIDS2017
benchmark. The OneDrive link above points to our in-house dataset.

## Start with your research question

| If you want to study… | Start here |
| --- | --- |
| Binary intrusion detection | Check which labels represent benign and attack traffic. |
| Multiclass attack classification | Check the labels for individual attack categories before combining files. |
| Reproduction of the published experiments | Use the preprocessing, label mapping, and evaluation procedure described in the relevant paper. |

When reporting results, record the exact filenames you used and describe any
changes you made to the data or labels.

## Publications and citation

Please cite the publication relevant to your use of the dataset.

- **DT–SMA.** Jha, R. S., and Saini, H. “Meta-Heuristic Intrusion Detection:
  Slime Mould Optimization for Attack Classification in Network Traffic.”
  *2025 IEEE 17th International Conference on Computational Intelligence
  and Communication Networks (CICN).*
  [DOI](https://doi.org/10.1109/CICN67655.2025.11367838)

- **DT–GWO.** Jha, R. S., and Saini, H. “Meta-heuristic intrusion detection:
  grey wolf optimization (GWO) for attack classification in network traffic.”
  *OPSEARCH.*
  [DOI](https://doi.org/10.1007/s12597-026-01164-4)

## Next phase of the research

The published studies provide a starting point for our work on advanced
network traffic fingerprinting and the cold-start problem in intrusion
detection. A question for the next phase is how an IDS handles traffic from
attack families it did not encounter during training.

## Dataset use and license

For questions about dataset reuse or redistribution, contact the dataset author.

## Contact

Ravi Shankar Jha · [ravishankarjha87@gmail.com](mailto:ravishankarjha87@gmail.com)
