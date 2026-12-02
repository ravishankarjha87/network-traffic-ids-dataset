# Inside the Traffic
### A research dataset for network intrusion detection

This repository documents two phases of our network intrusion detection research. Phase 1 used traffic from a controlled network to study attack classification with DT–SMA and DT–GWO. In Phase 2, we collected additional traffic from novel attack scenarios to study how an IDS handles attacks it has not seen during training.

## Download the datasets

**[Browse and download the datasets on OneDrive](https://dituni-my.sharepoint.com/:f:/r/personal/ravi_shankar_jha_dituniversity_edu_in/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fravi%5Fshankar%5Fjha%5Fdituniversity%5Fedu%5Fin%2FDocuments%2FPhd%20Data%2FDATA%5FPreProcessed%2FMy%5Fdata%5FCICFlow%2FCIC%5Fflow%2FDataSet&share=cgq%5F%2DtOX910AR5uieBPJLb2tEgUDRw09ggxM7XSCf8zx55A8hg)**

The data files are hosted on OneDrive because of their size. Open the shared folder and look for the dataset that matches your research question.

| Research phase | Where to find the data | Intended use |
| --- | --- | --- |
| Phase 1 · Published classification studies | Original flow files in the shared dataset folder | Binary intrusion detection and multiclass attack classification. See [a closer look at one file](#a-closer-look-at-one-file) for an example. |
| Phase 2 · Zero-day detection research | Open the `novel/` subfolder | Evaluate detection on traffic from attack families absent from the training data. See [Phase 2](#phase-2-zero-day-attack-detection). |

## How the Phase 1 dataset was built

The studies collected traffic from a controlled network with a lab web server, normal user activity, and simulated attack scenarios. Wireshark captured packets in PCAP format. CICFlowMeter then aggregated packets into bidirectional flow records using the source IP, destination IP, source port, destination port, and protocol.

```mermaid
flowchart TD
    N["Normal user activity"] --> W["Wireshark packet capture"]
    A["Lab attack scenarios"] --> W
    W --> C["CICFlowMeter feature extraction"]
    C --> L["Labeled flow records"]
    L --> B["Binary intrusion detection"]
    L --> M["Multiclass attack classification"]
```

*Collection and analysis workflow summarized from IEEE CICN Section III and OPSEARCH Sections 3.3–3.6. See [the publications](#publications-and-citation).*

OPSEARCH Sections 3.3–3.4 describe manual annotation using recorded attack windows. The paper assigns a flow to the corresponding attack class when its start time falls within an attack window and otherwise labels it `Normal`. This describes the published protocol. Document the label provenance for any revised files used in follow-up work.

## Traffic classes in the OPSEARCH study

These counts are from **Table 9 of the OPSEARCH paper**. They describe the collection reported in that study. File-level counts for the OneDrive download may differ.

| Traffic class in the paper | Reported flows |
| --- | ---: |
| DoS-Hulk | 131,072 |
| Normal | 25,693 |
| SQL Injection | 8,513 |
| Payload | 1,392 |
| Malware (Keylogger) | 1,024 |
| Weak Session | 597 |
| XSS | 513 |
| MITM | 467 |
| **Total** | **169,271** |

DoS-Hulk makes up approximately **77%** of the reported flows. For an evaluation across these classes, report macro F1 and per-class recall alongside accuracy to show performance on the smaller classes.

## A closer look at one file

| Inspected sample | Size | Flow records | Columns | Exact labels and counts |
| --- | ---: | ---: | ---: | --- |
| `Malware_Labeled(1).csv` | 600,228 bytes | 1,495 | 82 | `Malware`: 1,024 · `Normal`: 471 |

Each row represents one flow. The sample has 81 data columns and one target column named `label`. The counts above describe the inspected copy.

| What the columns describe | Examples from the sample |
| --- | --- |
| Endpoints and protocol | `Src IP`, `Dst IP`, `Src Port`, `Dst Port`, `Protocol` |
| Duration and packet volume | `Flow Duration`, `Tot Fwd Pkts`, `Tot Bwd Pkts` |
| Timing and rates | `Flow IAT Mean`, `Flow Byts/s`, `Flow Pkts/s` |
| TCP flags and activity periods | `SYN Flag Cnt`, `ACK Flag Cnt`, `Active Mean`, `Idle Mean` |

The sample has blank or non-finite entries in the two rate columns, `Flow Byts/s` and `Flow Pkts/s`. Document how you handle those entries and which endpoint columns you use as model inputs.

## Choose an evaluation

| Research task | Label handling and evaluation |
| --- | --- |
| Binary intrusion detection | Keep `Normal` as the reference class and map attack labels such as `Malware` to one attack class. |
| Multiclass attack classification | Retain the individual attack labels. Record the mapping if files use different names for the same class. |
| Zero-day detection research | Fit and tune the baseline on Phase 1 data. Use the designated attack families from Phase 2 only in the final evaluation. |
| Reproducing a published experiment | Record the exact filenames, label mapping, feature selection, preprocessing, and split used for the experiment. |

## How the papers used the data

| Study | Experiment | Selected result reported by the authors |
| --- | --- | --- |
| **DT–SMA** · IEEE CICN | Slime Mould Algorithm optimization of a Decision Tree for binary intrusion detection on the in-house traffic. | Table II reports **94.44% accuracy** for DT–SMA and **90.92%** for the Decision Tree baseline. |
| **DT–GWO** · OPSEARCH | Grey Wolf Optimization for binary and multiclass classification. The paper also evaluates CICIDS2017 as a separate public benchmark. | For the in-house multiclass experiments, Tables 12 and 14 report DT–GWO **macro F1 of 0.7572 before balancing and 0.9461 after balancing**. |

The OPSEARCH methods describe an 80:20 stratified split and five-fold stratified cross-validation on the training set for tuning. The paper describes applying CTGAN for class balancing to the training set. For exact reproduction, consult the experiment-specific settings. The IEEE paper mentions both 80:20 and 70:30 splits in its methods, so the split for a specific result should be confirmed from the original experiment records.

## Phase 2: Zero-day attack detection

In Phase 2, we collected additional traffic from novel attack scenarios and placed it in the `novel/` subfolder of the [shared OneDrive dataset](#download-the-datasets). This collection supports our work on advanced network traffic fingerprinting and the cold-start problem in intrusion detection.

Here, *novel* means the attack family is unseen by the model during training. Holding out entire attack families provides a controlled evaluation of zero-day detection, where the model must flag traffic from an attack family it has never learned.

1. Confirm which Phase 2 attack families are absent from the training data and record the family mapping.
2. Fit the model and any preprocessing on the Phase 1 training data. Use Phase 1 validation data for tuning and threshold selection.
3. Evaluate once on the designated Phase 2 attack flows. Report detection recall per held-out family and report the false positive rate separately if independently verified benign evaluation traffic is available.

The class counts above describe the Phase 1 collection reported in OPSEARCH. The Phase 2 file inventory, attack family counts, and evaluation results are pending documentation.

## Publications and citation

Please cite the relevant Phase 1 study when reusing the published classification data. If you use the Phase 2 collection, report the filenames from `novel/` and which attack families you held out.

- Ravi Shankar Jha and Hemraj Saini. “Meta-Heuristic Intrusion Detection: Slime Mould Optimization for Attack Classification in Network Traffic.” *2025 IEEE 17th International Conference on Computational Intelligence and Communication Networks (CICN).* [DOI](https://doi.org/10.1109/CICN67655.2025.11367838)
- Ravi Shankar Jha and Hemraj Saini. “Meta-heuristic intrusion detection: grey wolf optimization (GWO) for attack classification in network traffic.” *OPSEARCH.* [DOI](https://doi.org/10.1007/s12597-026-01164-4)

## Contact and reuse

For dataset questions and requests about reuse or redistribution, contact Ravi Shankar Jha at [ravishankarjha87@gmail.com](mailto:ravishankarjha87@gmail.com).
