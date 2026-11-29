"""Tables and figures of the benchmark chapter from book/data/benchmark/*.csv.

Usage: python book/build_benchmark.py
Writes chapters/_benchmark_tables.tex and figures/benchmark/*.pdf.
"""

from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from easyiec.viz._style import color_for  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "benchmark"
FIG = HERE / "figures" / "benchmark"
FIG.mkdir(parents=True, exist_ok=True)


def ms(s, digits=3):
    s = pd.Series(s).dropna()
    return f"{s.mean():.{digits}f} $\\pm$ {s.std(ddof=1):.{digits}f}" if len(s) > 1 else f"{s.mean():.{digits}f}"


def esc(x):
    return str(x).replace("%", "\\%").replace("&", "\\&").replace("_", "\\_").replace("ε", "$\\varepsilon$") \
        .replace("τ", "$\\tau$").replace("r*", "$r^\\ast$")


def table(df, cols, caption, label, colspec=None, bold_best=None, note=None):
    colspec = colspec or ("l" * (df.index.nlevels) + "r" * len(cols))
    lines = [r"\begin{table}[htbp]\centering", f"\\caption{{{caption}}}\\label{{tab:{label}}}", r"\small",
             r"\begin{adjustbox}{max width=\linewidth}", f"\\begin{{tabular}}{{{colspec}}}", r"\toprule"]
    idx_names = [esc(n or "") for n in (df.index.names if df.index.nlevels > 1 else [df.index.name])]
    lines.append(" & ".join(idx_names + [esc(c) for c in cols]) + r" \\")
    lines.append(r"\midrule")
    for key, row in df.iterrows():
        key = key if isinstance(key, tuple) else (key,)
        lines.append(" & ".join([esc(k) for k in key] + [str(row[c]) for c in cols]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}"]
    if note:
        lines.append(f"\\par\\smallskip\\begin{{minipage}}{{0.95\\linewidth}}\\footnotesize {note}\\end{{minipage}}")
    lines.append(r"\end{table}")
    return "\n".join(lines)


def b1(out):
    d = pd.read_csv(DATA / "b1_strategies.csv")
    order = d.groupby("strategy")["u@90"].mean().sort_values(ascending=False).index
    t = pd.DataFrame(index=order)
    for land in ["sphere", "ellipsoid", "multimodal", "plateau"]:
        g = d[d.landscape == land].groupby("strategy")
        t[f"{land} @90"] = g["u@90"].apply(lambda s: ms(s, 2))
    for land in ["sphere", "ellipsoid", "multimodal"]:
        t[f"{land} @180"] = d[d.landscape == land].groupby("strategy")["u@180"].apply(lambda s: ms(s, 2))
    t.index.name = "strategy"
    cols = list(t.columns)
    out.append(table(t, cols, "B1: best ground-truth utility after 90 and 180 shown items (mean $\\pm$ s.d. over ten "
                     "seeds; five-dimensional landscapes, simulated user with noise 0.05). Strategies sorted by the "
                     "mean over the landscapes after 90 items.", "bench:b1",
                     note="The plateau landscape quantizes the utility into steps of 1/6, as coarse human judgements "
                     "do; the top level requires hitting the optimum exactly, so 0.833 is the practical maximum."))
    c = pd.read_csv(DATA / "b1_curves.csv")
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.3), sharey=True)
    show = ["CMA-ES", "EASY-IEC ES", "GA", "GA + surrogate", "PBO", "Gallery", "DE (pairs)", "Random"]
    grid = np.arange(9, 181, 9)
    for ax, land in zip(axes, ["sphere", "ellipsoid", "multimodal", "plateau"]):
        for k, s in enumerate(show):
            sub = c[(c.landscape == land) & (c.strategy == s)]
            M = []
            for _, run in sub.groupby("seed"):
                xs, ys = run["n_items"].to_numpy(), run["best"].to_numpy()
                idx = np.searchsorted(xs, grid, side="right") - 1
                M.append(np.where(idx >= 0, ys[np.clip(idx, 0, None)], np.nan))
            M = np.array(M)
            ax.plot(grid, np.nanmean(M, 0), lw=1.8, color=color_for(k), label=s,
                    ls="--" if s == "Random" else "-")
        ax.set_title(land, fontsize=9)
        ax.set_xlabel("items shown", fontsize=8)
        ax.tick_params(labelsize=7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("best ground-truth utility", fontsize=8)
    axes[-1].legend(fontsize=6.5, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "b1_curves.pdf", bbox_inches="tight")
    plt.close(fig)


def b2(out):
    d = pd.read_csv(DATA / "b2_users.csv")
    t = d.groupby(["user", "strategy"])["u@90"].apply(lambda s: ms(s, 2)).unstack("strategy")
    t2 = d.groupby(["user", "strategy"])["u@180"].apply(lambda s: ms(s, 2)).unstack("strategy")
    users = ["ideal", "noise 0.05", "noise 0.15", "fatigue (3x at 20 q.)", "lapses 20 %", "position bias 0.1",
             "attention 4"]
    t = t.reindex(users)
    t2 = t2.reindex(users)
    strategies = ["GA", "CMA-ES", "DE (pairs)", "SLS"]
    tt = pd.DataFrame(index=users)
    for s in strategies:
        tt[f"{s} @90"] = t[s]
    for s in strategies:
        tt[f"{s} @180"] = t2[s]
    tt.index.name = "simulated user"
    out.append(table(tt, list(tt.columns), "B2: best ground-truth utility after 90 and 180 items under seven "
                     "simulated-user models (sphere, $d=5$, ten seeds).", "bench:b2"))


def b3(out):
    d = pd.read_csv(DATA / "b3_protocols.csv")
    g = d.groupby("protocol")
    t = pd.DataFrame({"best utility": g["final"].apply(lambda s: ms(s, 3)),
                      "decisions": g["decisions"].mean().map(lambda v: f"{v:.0f}"),
                      "information bound (bits)": g["bits"].mean().map(lambda v: f"{v:.0f}"),
                      "utility per 100 decisions": (g["final"].mean() / g["decisions"].mean() * 100).map(
                          lambda v: f"{v:.2f}")})
    t = t.reindex(["select", "rank", "rate", "best_worst", "pairs"])
    t.index.name = "protocol"
    out.append(table(t, list(t.columns), "B3: the interactive GA with five protocols, 20 queries each (sphere, "
                     "$d=5$, simulated user with noise 0.05, ten seeds).", "bench:b3"))


def b4(out):
    d = pd.read_csv(DATA / "b4_engineering.csv")
    probs = [p for p in ["PID", "CSTR (PID)", "CSTR (DMC)", "beer", "path", "segmentation"] if p in set(d.problem)]
    strats = ["GA", "EASY-IEC ES", "CMA-ES", "IPSO", "NSGA-II (ref. point)", "Random"]
    t = pd.DataFrame(index=probs)
    for s in strats:
        t[s] = [ms(d[(d.problem == p) & (d.strategy == s)]["final"], 2) for p in probs]
    t.index.name = "problem"
    out.append(table(t, strats, "B4: best ground-truth utility after twelve generations on the engineering "
                     "problems (simulated engineer with the problem's own utility, noise 0.05; mean $\\pm$ s.d. over "
                     "six seeds).", "bench:b4"))


def b5(out):
    d = pd.read_csv(DATA / "b5_escalation.csv")
    configs = ["AI only", "threshold τ=0.3", "rate r*=0.25", "risk ε=0.3", "person only"]
    rows = []
    for noise in sorted(d.ai_noise.unique()):
        for cfg in configs:
            s = d[(d.ai_noise == noise) & (d.config == cfg)]
            rows.append({"AI noise": f"{noise:.2f}", "configuration": cfg, "human share": ms(s["human_share"], 2),
                         "AI-only disagreement": ms(s["ai_only_disagreement"], 2) if s["ai_only_disagreement"].notna().any() else "---",
                         "best utility": ms(s["final"], 3)})
    t = pd.DataFrame(rows).set_index(["AI noise", "configuration"])
    out.append(table(t, list(t.columns), "B5: hybrid evaluation with three mock AI judges (sphere, $d=5$, pairwise "
                     "DE, eight duels per query, 30 queries; ten seeds). AI-only disagreement: share of duels of the "
                     "AI-answered queries decided differently by an independent careful simulated person.",
                     "bench:b5", colspec="llrrr"))
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    pols = ["threshold τ=0.3", "rate r*=0.25", "risk ε=0.3"]
    noises = sorted(d.ai_noise.unique())
    for k, pol in enumerate(pols):
        x = np.arange(len(noises)) + (k - 1) * 0.26
        g = [d[(d.ai_noise == n) & (d.config == pol)] for n in noises]
        axes[0].bar(x, [s["human_share"].mean() for s in g], 0.26, color=color_for(k), label=pol.split()[0])
        axes[1].bar(x, [s["ai_only_disagreement"].mean() for s in g], 0.26, color=color_for(k), label=pol.split()[0])
    for ax, title in zip(axes, ["share of queries answered by the person", "disagreement of AI-only answers"]):
        ax.set_xticks(range(len(noises)), [f"AI noise {n:.2f}" for n in noises], fontsize=8)
        ax.set_title(title, fontsize=9)
        ax.legend(frameon=False, fontsize=7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[1].axhline(0.3, color="0.5", ls="--", lw=0.8)
    fig.tight_layout()
    fig.savefig(FIG / "b5_escalation.pdf", bbox_inches="tight")
    plt.close(fig)


def b6(out):
    d = pd.read_csv(DATA / "b6_steering.csv")
    t = d.groupby(["generations", "comment_prob"])["final"].apply(lambda s: ms(s, 3)).unstack("comment_prob")
    t.columns = [f"comments p = {c:g}" for c in t.columns]
    t.index = [f"{g} generations" for g in t.index]
    t.index.name = "budget"
    out.append(table(t, list(t.columns), "B6: verbal steering in photo enhancement with galleries of four: best "
                     "ground-truth utility when the simulated user comments with probability $p$ (ten seeds; "
                     "$p=0$: comments ignored).", "bench:b6"))


def b7(out):
    d = pd.read_csv(DATA / "b7_surrogate.csv")
    strats = ["GA", "GA + screening (6 of 27)", "GA + pre-selection (best of 4)", "CMA-ES",
              "CMA-ES + pre-selection (best of 4)"]
    rows = []
    for land in ["sphere", "ellipsoid", "multimodal"]:
        for s in strats:
            g = d[(d.landscape == land) & (d.strategy == s)]
            reach = np.isfinite(g["items_to_0.9"])
            rows.append({"landscape": land, "strategy": s, "@90": ms(g["u@90"], 3), "@180": ms(g["u@180"], 3),
                         "@270": ms(g["u@270"], 3),
                         "reached 0.9": f"{reach.mean() * 100:.0f} \\%",
                         "items to 0.9 (median)": f"{np.median(g['items_to_0.9'][reach]):.0f}" if reach.any() else "---"})
    t = pd.DataFrame(rows).set_index(["landscape", "strategy"])
    out.append(table(t, list(t.columns), "B7: surrogate assistance on eight-dimensional landscapes: best "
                     "ground-truth utility after 90, 180 and 270 items, share of runs reaching 0.9 and the median "
                     "number of items needed (ten seeds, simulated user with noise 0.05).", "bench:b7",
                     colspec="llrrrrr"))


def main():
    out = ["% generated by book/build_benchmark.py from book/data/benchmark/*.csv -- do not edit"]
    for f in (b1, b2, b3, b4, b5, b6, b7):
        try:
            f(out)
        except FileNotFoundError as exc:
            print("skipped", f.__name__, exc)
    (HERE / "chapters" / "_benchmark_tables.tex").write_text("\n\n".join(out) + "\n")
    meta = json.loads((DATA / "meta.json").read_text()) if (DATA / "meta.json").exists() else {}
    print("benchmark tables written", meta.get("easyiec"))


if __name__ == "__main__":
    main()
