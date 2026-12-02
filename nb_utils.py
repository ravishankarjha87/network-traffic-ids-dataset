"""Helpers shared by the notebooks: loading results, statistics and manuscript figures."""
import glob
import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Patch
from scipy import stats

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"  # validated slots 1-4 (adjacent)
GRAY, INK, INK2, GRID = "#9a9a9a", "#191919", "#666666", "#e6e6e6"
PAIR_COLOR = {"own": BLUE, "ton": ORANGE, "unsw": AQUA, "cic": YELLOW}   # identity follows the site
PAIR_MARK = {"own": "o", "ton": "s", "unsw": "D", "cic": "^"}
PAIR_LABEL = {"own": "Own data", "ton": "ToN-IoT", "unsw": "UNSW-NB15", "cic": "CICIDS2018"}
PAIR_LONG = {"own": "Own data\n(new site: novel/)", "ton": "ToN-IoT\n(old network: UNSW-NB15)",
             "unsw": "UNSW-NB15\n(old network: ToN-IoT)", "cic": "CICIDS2018\n(old network: UNSW-NB15)"}
NICE = {"csrf": "CSRF", "ddos": "DDoS", "lfi_rfi": "LFI/RFI", "sql": "SQL injection", "xss": "XSS",
        "dos": "DoS", "backdoor": "Backdoor", "mitm": "MITM", "injection": "Injection",
        "password": "Password", "ransomware": "Ransomware", "scanning": "Scanning",
        "reconnaissance": "Reconnaissance", "fuzzers": "Fuzzers", "exploits": "Exploits",
        "analysis": "Analysis", "generic": "Generic", "shellcode": "Shellcode", "worms": "Worms",
        "bot": "Bot", "brute_force_-web": "Web brute force", "brute_force_-xss": "XSS (brute force)",
        "ddos_attack-hoic": "DDoS HOIC", "ddos_attack-loic-udp": "DDoS LOIC-UDP",
        "ddos_attacks-loic-http": "DDoS LOIC-HTTP", "dos_attacks-goldeneye": "DoS GoldenEye",
        "dos_attacks-hulk": "DoS Hulk", "dos_attacks-slowhttptest": "DoS SlowHTTPTest",
        "dos_attacks-slowloris": "DoS Slowloris", "ftp-bruteforce": "FTP brute force",
        "infilteration": "Infiltration", "sql_injection": "SQL injection",
        "ssh-bruteforce": "SSH brute force"}
STRAT = {"cluster": ("Cluster medoids (ours)", BLUE), "random": ("Random flagged flows", ORANGE),
         "uncertainty": ("Uncertainty sampling", AQUA)}


def apply_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight", "figure.dpi": 110,
        "pdf.fonttype": 42, "ps.fonttype": 42})  # TrueType fonts in PDF/EPS (journal production)


def save(fig, out, name):
    Path(out).mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(Path(out) / f"{name}.{ext}")


# ------------------------------------------------------------------ loading
def parse_name(name):
    """Run folders are named <pair>_<variant>, e.g. ton_main, own_cap05, unsw_time."""
    pair, variant = name.split("_", 1)
    cap = {"cap05": 0.05, "cap10": 0.10}.get(variant, 0.30)
    return pair, variant, cap


def load_results(results_dir):
    runs, fams, onb, base = [], [], [], []
    for folder in sorted(Path(results_dir).glob("*_*")):
        if not folder.is_dir():
            continue
        pair, variant, cap = parse_name(folder.name)
        for f in sorted(folder.glob("seed_*.json")):
            j = json.load(open(f))
            a, s = j["anchor"], j["seed"]
            meta = dict(run=folder.name, pair=pair, variant=variant, capture=cap, seed=s)
            runs.append({**meta, "far": a["site_false_alarm_rate"],
                         "unseen_auroc": a["mean_unseen_auroc"],
                         "unseen_alert": np.mean([v["alert_rate"] for v in a["families"].values()
                                                  if not v["seen_in_source"]] or [np.nan]),
                         "known_named": np.nanmean([v.get("named_correctly", np.nan)
                                                    for v in a["families"].values()
                                                    if v["seen_in_source"]] or [np.nan]),
                         "gateA_raw": j["gate_a"]["env_auroc_raw"],
                         "gateA_emb": j["gate_a"]["env_auroc_embedding"],
                         **{f"comp_{k}": v for k, v in a.get("component_unseen_auroc", {}).items()}})
            for fam, v in a["families"].items():
                fams.append({**meta, "family": fam, "seen": v["seen_in_source"],
                             "alert": v["alert_rate"], "auroc": v["auroc_vs_site_normal"],
                             "named": v.get("named_correctly")})
            for strat in STRAT:
                for c in j.get(f"onboarding_{strat}", {}).get("curve", []):
                    for k, v in c.items():
                        if k.startswith("f1_"):
                            onb.append({**meta, "strategy": strat, "labels": c["labels"],
                                        "family": k[3:], "f1": v})
            for det, v in j.get("site_baselines", {}).items():
                base.append({**meta, "detector": det, "far": v["site_false_alarm_rate"],
                             "unseen_auroc": v["mean_unseen_auroc"],
                             "unseen_alert": v["mean_unseen_alert"]})
    return (pd.DataFrame(runs), pd.DataFrame(fams), pd.DataFrame(onb), pd.DataFrame(base))


# ------------------------------------------------------------------ statistics
def mean_ci(x, conf=0.95):
    x = pd.Series(x).dropna()
    if len(x) < 2:
        return x.mean(), np.nan
    h = stats.t.ppf((1 + conf) / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), h


def fmt(x, pct=False, digits=3):
    m, h = mean_ci(x)
    if pct:
        return f"{100 * m:.1f}% ± {100 * h:.1f}" if np.isfinite(h) else f"{100 * m:.1f}%"
    return f"{m:.{digits}f} ± {h:.{digits}f}" if np.isfinite(h) else f"{m:.{digits}f}"


def f1_at(onb, budget):
    """F1 per (run, seed, strategy, family) at a given label budget (carried forward)."""
    d = onb[onb.labels <= budget].sort_values("labels")
    return d.groupby(["run", "pair", "seed", "strategy", "family"]).tail(1)


def wilcoxon_paired(a, b):
    """Two-sided Wilcoxon signed-rank on paired samples; returns (n, median diff, p)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    nz = d[d != 0]
    if len(nz) < 1:
        return len(d), 0.0, 1.0
    p = stats.wilcoxon(a, b, zero_method="wilcox").pvalue if len(nz) >= 1 else 1.0
    return len(d), float(np.median(d)), float(p)


def labels_to(onb, thresh=0.9):
    rows = []
    for (run, pair, seed, strat, fam), g in onb.groupby(["run", "pair", "seed", "strategy", "family"]):
        hit = g[g.f1 >= thresh]
        rows.append(dict(run=run, pair=pair, seed=seed, strategy=strat, family=fam,
                         labels=hit.labels.min() if len(hit) else np.nan))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ figures
def fig_framework():
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis("off")

    def box(x, y, w, h, title, lines, accent=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=("#e9f2fc" if accent else "white"),
                                    ec=(BLUE if accent else INK2), lw=(1.4 if accent else 0.9)))
        ax.text(x + w / 2, y + h - 2.4, title, ha="center", va="top", fontsize=7.6, weight="bold")
        for i, ln in enumerate(lines):
            ax.text(x + w / 2, y + h - 6.4 - 3.2 * i, ln, ha="center", va="top", fontsize=6.6, color=INK2)

    def arrow(x0, y0, x1, y1, **kw):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, shrinkA=0, shrinkB=0, **kw))

    box(0.5, 27, 20, 16, "New-site capture", ["normal traffic only,", "random 30%, no labels;", "dedup + unit fix"])
    box(26, 27, 21, 16, "Site novelty score", ["kNN distance to the", "site's normal flows", "(robust z-score)"])
    box(52.5, 27, 22, 16, "Conformal threshold", ["calibrated on held-out", "site normal flows;", "false alarms ≤ α"], accent=True)
    box(80, 35, 19.5, 8.5, "Normal", ["no alert"])
    box(80, 23, 19.5, 8.5, "Attack", ["new or known type"], accent=True)
    box(52.5, 3, 22, 15, "Cluster onboarding", ["k-means on flagged flows;", "analyst labels one", "medoid per cluster"])
    box(26, 3, 21, 15, "Class stores", ["labelled clusters", "become named types", "(no retraining)"])
    arrow(21.3, 35, 25.2, 35); arrow(47.8, 35, 51.7, 35)
    arrow(75.3, 37, 79.2, 39.2); arrow(75.3, 33, 79.2, 27.5)
    ax.annotate("", xy=(75.3, 10.5), xytext=(89.75, 22.2),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, connectionstyle="angle,angleA=90,angleB=0"))
    ax.text(82.5, 12.3, "flagged flows", fontsize=6.6, color=INK2, ha="center")
    arrow(51.7, 10.5, 47.8, 10.5)
    arrow(36.5, 18.8, 36.5, 26.2, ls=(0, (3, 2)))
    ax.text(38, 21.8, "names flagged attacks", fontsize=6.6, color=INK2, ha="left")
    return fig


def fig_alerts(fams, runs, pairs=("own", "ton")):
    d0 = fams[(fams.variant == "main") & (fams.family != "benign")]
    pairs = [p for p in pairs if p in set(d0.pair)]
    widths = [max(3, d0[d0.pair == p].family.nunique()) for p in pairs]
    fig, axes = plt.subplots(1, len(pairs), figsize=(7.2, 3.4), squeeze=False,
                             gridspec_kw=dict(width_ratios=widths))
    for ax, pair in zip(axes[0], pairs):
        g = d0[d0.pair == pair].groupby("family").agg(m=("alert", "mean"), s=("alert", "std"),
                                                      seen=("seen", "first")).sort_values("m")
        y = np.arange(len(g))
        ax.barh(y, g.m * 100, xerr=g.s.fillna(0) * 100, color=[GRAY if s else BLUE for s in g.seen],
                height=0.62, capsize=2, error_kw=dict(ecolor=INK2, lw=0.8))
        for yi, (m, s) in enumerate(zip(g.m, g.s.fillna(0))):
            ax.text(min(m * 100 + s * 100 + 2, 101), yi, f"{m * 100:.0f}%", va="center", fontsize=7.5)
        ax.set_yticks(y, [NICE.get(f, f) for f in g.index])
        ax.set_xlim(0, 115); ax.set_xticks([0, 25, 50, 75, 100])
        far = runs[(runs.pair == pair) & (runs.variant == "main")].far.mean() * 100
        ax.set_title(f"{PAIR_LABEL[pair]}: false alarms {far:.1f}%", loc="left", fontsize=9)
        ax.set_xlabel("Attack flows alerted (%)"); ax.grid(axis="y", visible=False)
    fig.legend([Patch(color=BLUE), Patch(color=GRAY)],
               ["Type never seen in training", "Type also present in the old network"],
               loc="lower center", ncol=2, fontsize=7.5, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


def fig_baseline_choice(runs):
    lab = {"main": "Random sample", "perfile": "Earliest 30% of each capture file",
           "time": "Earliest 30% of the site"}
    col = {"main": BLUE, "perfile": AQUA, "time": ORANGE}
    d = runs[runs.variant.isin(lab) & (runs.capture == 0.30)]
    pairs = [p for p in PAIR_LABEL if p in set(d.pair)]
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    w = 0.26
    for i, pair in enumerate(pairs):
        vs = [v for v in lab if ((d.pair == pair) & (d.variant == v)).any()]
        offs = (np.arange(len(vs)) - (len(vs) - 1) / 2) * (w + 0.03)
        for o, v in zip(offs, vs):
            x = d[(d.pair == pair) & (d.variant == v)].far * 100
            ax.bar(i + o, x.mean(), w, yerr=x.std() if len(x) > 1 else 0, color=col[v], capsize=2,
                   error_kw=dict(ecolor=INK2, lw=0.8), label=lab[v])
            ax.text(i + o, max(x.mean() + (x.std() if len(x) > 1 else 0), 5.6) + 1.2,
                    f"{x.mean():.1f}", ha="center", fontsize=7.5)
    t = ax.axhline(5, color=INK, lw=0.9, ls=(0, (4, 3)))
    ax.set_xticks(range(len(pairs)), [PAIR_LONG[p] for p in pairs])
    ax.set_ylabel("False alarms on site normal traffic (%)")
    ax.set_ylim(0, max(64, d.far.max() * 100 + 8))
    h, l = ax.get_legend_handles_labels(); seen = dict(zip(l, h))
    keys = [v for v in lab if lab[v] in seen]
    ax.legend([seen[lab[k]] for k in keys] + [t], [lab[k] for k in keys] + ["Target α = 5%"],
              loc="upper right", fontsize=7.5)
    ax.grid(axis="x", visible=False)
    return fig


def fig_onboarding(onb, panels, budget=50):
    from matplotlib.ticker import MaxNLocator
    n, cols = len(panels), 3
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(7.2, 2.1 * rows + 0.3), sharex=True, sharey=True,
                             squeeze=False)
    for ax, (pair, fam) in zip(axes.flat, panels):
        ends = []
        for strat, (name, c) in STRAT.items():
            d = onb[(onb.pair == pair) & (onb.variant == "main") & (onb.family == fam)
                    & (onb.strategy == strat) & (onb.labels <= budget)]
            if d.empty:
                continue
            p = d.pivot_table(index="labels", columns="seed", values="f1").ffill()
            m, lo, hi = p.mean(axis=1), p.min(axis=1), p.max(axis=1)
            ax.fill_between(p.index, lo, hi, color=c, alpha=0.12, lw=0)
            ax.plot(p.index, m, color=c, lw=1.8, label=name)
            ends.append([float(m.iloc[-1]), float(m.iloc[-1]), float(p.index.max()), c])
        ends.sort(key=lambda e: e[0])
        for i in range(1, len(ends)):                 # keep end labels >= 0.09 apart
            ends[i][1] = max(ends[i][1], ends[i - 1][1] + 0.09)
        for val, ypos, x, c in ends:
            ax.plot([x + budget * 0.015], [ypos], marker="s", ms=3, color=c, clip_on=False)
            ax.text(x + budget * 0.035, ypos, f"{val:.2f}", fontsize=6.8, va="center", color=INK)
        ax.set_title(f"{PAIR_LABEL[pair]}: {NICE.get(fam, fam)}", loc="left", fontsize=8.5)
        ax.set_ylim(0, 1.05); ax.set_xlim(1, budget * 1.2)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    for ax in axes.flat[n:]:
        ax.axis("off")
    for ax in axes[-1]:
        ax.set_xlabel("Analyst labels")
    for ax in axes[:, 0]:
        ax.set_ylabel("F1 for the type")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


def fig_detectors(base):
    d = base[base.variant == "main"]
    pairs = [p for p in PAIR_LABEL if p in set(d.pair)]
    dets = ["kNN (ours)", "Autoencoder", "One-Class SVM", "Deep SVDD", "Isolation Forest"]
    dets = [x for x in dets if x in set(d.detector)]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw=dict(wspace=0.2))
    for ax, (metric, title) in zip(axes, [("unseen_auroc", "Unseen-attack AUROC"),
                                          ("unseen_alert", "Unseen attacks alerted at α = 5%")]):
        w = 0.8 / len(pairs)
        for i, pair in enumerate(pairs):
            m = [d[(d.pair == pair) & (d.detector == x)][metric].mean() for x in dets]
            s = [d[(d.pair == pair) & (d.detector == x)][metric].std() for x in dets]
            ax.barh(np.arange(len(dets)) + (i - (len(pairs) - 1) / 2) * w, m, w * 0.92,
                    xerr=np.nan_to_num(s), color=PAIR_COLOR[pair], capsize=1.5,
                    error_kw=dict(ecolor=INK2, lw=0.7), label=PAIR_LABEL[pair])
        ax.set_yticks(range(len(dets)), dets if ax is axes[0] else [""] * len(dets))
        ax.invert_yaxis(); ax.set_xlim(0, 1.0); ax.set_title(title, loc="left", fontsize=9)
        ax.grid(axis="y", visible=False)
    axes[0].legend(loc="lower center", ncol=len(pairs), fontsize=7.5, bbox_to_anchor=(1.02, -0.32))
    return fig


def fig_capture_size(runs):
    d = runs[runs.variant.isin(["main", "cap05", "cap10"])]
    pairs = [p for p in PAIR_LABEL if p in set(d.pair)]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7))
    for i, pair in enumerate(pairs):
        g = d[d.pair == pair].groupby("capture")
        c = PAIR_COLOR[pair]
        for ax, metric in zip(axes, ["far", "unseen_auroc"]):
            m, s = g[metric].mean(), g[metric].std()
            k = 100 if metric == "far" else 1
            ax.errorbar(m.index * 100, m * k, yerr=s.fillna(0) * k, color=c, marker=PAIR_MARK[pair], ms=5,
                        lw=1.8, capsize=2, label=PAIR_LABEL[pair])
    axes[0].axhline(5, color=INK, lw=0.9, ls=(0, (4, 3)))
    axes[0].set_ylabel("False alarms (%)"); axes[1].set_ylabel("Unseen-attack AUROC")
    for ax in axes:
        ax.set_xlabel("Baseline size (% of the site's normal traffic)")
        ax.set_xticks([5, 10, 30])
    axes[0].set_ylim(0, None)
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(pairs), fontsize=7.5, bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


def fig_components(runs):
    names = {"comp_raw_dist_to_site_normal": "kNN on site normal (raw)",
             "comp_raw_iforest_site_normal": "Isolation Forest on site normal (raw)",
             "comp_emb_dist_to_normal": "Embedding distance to normal",
             "comp_emb_closer_to_attack": "Embedding: closer to attack than normal"}
    d = runs[runs.variant == "main"]
    names = {k: v for k, v in names.items() if k in d.columns}
    pairs = [p for p in PAIR_LABEL if p in set(d.pair)]
    mk = ["o", "s", "D", "^"]
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    order = list(names)[::-1]
    for i, pair in enumerate(pairs):
        m = d[d.pair == pair][order].mean()
        y = np.arange(len(order)) + (i - (len(pairs) - 1) / 2) * 0.2
        ax.scatter(m.values, y, color=PAIR_COLOR[pair], marker=PAIR_MARK[pair], s=34,
                   zorder=3, edgecolor="white", linewidth=0.6, label=PAIR_LABEL[pair])
    ax.axvline(0.5, color=INK2, lw=0.8, ls=(0, (4, 3)))
    ax.text(0.505, -0.42, "chance (0.5)", fontsize=7, color=INK2, va="center")
    ax.set_yticks(range(len(order)), [names[c] for c in order])
    ax.set_xlim(0.2, 1.02); ax.set_xlabel("Mean AUROC, unseen attack types vs site normal traffic")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower left", fontsize=7.5, ncol=len(pairs), bbox_to_anchor=(0, -0.42))
    return fig


DUPLICATES = {
    "Own: DoS": 15.5, "Own: MITM": 5.9, "Own: Malware": 3.9, "Own: Payload": 4.4, "Own: SQL": 12.8,
    "Own: Weak session": 5.3, "Own: XSS": 0.6, "Own: XSS (all in one)": 59.8, "Own: CSRF": 44.7,
    "Own: DDoS": 83.7, "Own: LFI/RFI": 14.4, "Own: SQL v1": 0.1,
    "NF-UNSW-NB15-v3": 100 * 1_183_700 / 2_365_424,
    "NF-ToN-IoT-v3 (at least)": 100 * 23_309_467 / 27_520_260}


def fig_duplicates(dup=DUPLICATES):
    s = pd.Series(dup).sort_values()
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    y = np.arange(len(s))
    ax.barh(y, s.values, color=[BLUE if k.startswith("NF") else GRAY for k in s.index], height=0.64)
    for yi, v in enumerate(s.values):
        ax.text(v + 1, yi, f"{v:.1f}%", va="center", fontsize=7.5)
    ax.set_yticks(y, s.index); ax.set_xlim(0, 100)
    ax.set_xlabel("Exact duplicate flows removed (%)"); ax.grid(axis="y", visible=False)
    return fig
