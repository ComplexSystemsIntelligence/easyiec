"""Visualizations of interactive evolutionary processes.

Galleries and histories of what the evaluator saw and chose, genealogies and
lineages, trajectories of the population in genotype or phenotype space,
anytime curves, gene trajectories, utility distributions, preference
landscapes, Pareto fronts and animations of a session.
"""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator

from ..imaging import compose_grid
from ._style import BRAND, CHOSEN, EDITED, GRAY, INK, KEPT, LIGHT, ORIGIN_COLORS, ax_or_new, clean, color_for, despine

__all__ = ["plot_gallery", "plot_history", "plot_genealogy", "plot_lineage", "lineage", "plot_embedding",
           "plot_anytime", "plot_convergence", "plot_gene_trajectories", "plot_utility_by_step", "plot_diversity",
           "plot_preference_landscape", "plot_pareto", "animate_session", "plot_strategy_state"]


def _frame(ax, color, lw=4):
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color(color)
        s.set_linewidth(lw)


def plot_gallery(problem, items, *, chosen=(), kept=(), labels=None, ncols: int | None = None, size: float = 1.8,
                 title: str | None = None, scores: dict | None = None, fig=None, image_size: int = 160):
    """Grid of phenotypes; chosen candidates framed in vermilion, kept ones in green, edited ones in purple.

    ``items`` is a list of individuals, a :class:`~easyiec.Query`, or genomes.
    """
    if hasattr(items, "items") and hasattr(items, "kind"):
        items = items.items
    inds = list(items)
    n = len(inds)
    ncols = ncols or int(np.ceil(np.sqrt(n)))
    nrows = int(np.ceil(n / ncols))
    fig = fig or plt.figure(figsize=(size * ncols, size * nrows + (0.35 if title else 0)))
    chosen, kept = set(chosen), set(kept)
    for k, ind in enumerate(inds):
        ax = fig.add_subplot(nrows, ncols, k + 1)
        g = getattr(ind, "genome", ind)
        ax.imshow(problem.to_image(g, image_size), interpolation="lanczos")
        clean(ax)
        ident = getattr(ind, "id", k)
        lab = labels[k] if labels is not None else (f"#{ident}" if hasattr(ind, "id") else str(k + 1))
        if scores is not None and ident in scores:
            lab += f"  {scores[ident]:.2f}"
        ax.set_title(lab, fontsize=7, color=INK, pad=2)
        if ident in kept:
            _frame(ax, KEPT)
        elif ident in chosen:
            _frame(ax, CHOSEN)
        elif getattr(ind, "origin", "") == "edit":
            _frame(ax, EDITED, 2)
    if title:
        fig.suptitle(title, fontsize=10, color=INK)
    fig.tight_layout()
    return fig


def plot_history(log, problem, steps=None, max_items: int = 9, size: float = 1.1, image_size: int = 120):
    """One row per answered query: the candidates shown, the chosen ones framed (a session 'film strip')."""
    recs = log.records if steps is None else [log.records[s] for s in steps]
    nrow = len(recs)
    ncol = min(max(len(r.query.items) for r in recs), max_items) if recs else 1
    fig, axes = plt.subplots(nrow, ncol, figsize=(size * ncol, size * nrow + 0.2), squeeze=False)
    for r_i, rec in enumerate(recs):
        ch = set(rec.feedback.chosen(rec.query))
        kp = set(rec.feedback.keep)
        for c_i in range(ncol):
            ax = axes[r_i, c_i]
            clean(ax)
            if c_i >= len(rec.query.items):
                continue
            ind = rec.query.items[c_i]
            ax.imshow(problem.to_image(ind.genome, image_size), interpolation="lanczos")
            if ind.id in kp:
                _frame(ax, KEPT, 3)
            elif ind.id in ch:
                _frame(ax, CHOSEN, 3)
        axes[r_i, 0].set_ylabel(f"q{rec.step}", fontsize=7, rotation=0, labelpad=12, color=INK)
    fig.tight_layout(pad=0.3)
    return fig


def lineage(log, ident: int) -> list[int]:
    """Ancestry of an individual (first parent chain) from the initial population to ``ident``."""
    chain = [ident]
    seen = {ident}
    while True:
        ind = log.individuals.get(chain[-1])
        if ind is None or not ind.parents:
            break
        nxt = ind.parents[0]
        if nxt in seen or nxt not in log.individuals:
            break
        chain.append(nxt)
        seen.add(nxt)
    return chain[::-1]


def plot_lineage(log, problem, ident: int | None = None, size: float = 1.3, image_size: int = 120, max_len: int = 14):
    """Thumbnails along the ancestry of an individual (default: the session's best)."""
    if ident is None:
        ident = log.records[-1].best_id if log.records else max(log.individuals)
    chain = lineage(log, ident)
    if len(chain) > max_len:
        idx = np.linspace(0, len(chain) - 1, max_len).astype(int)
        chain = [chain[i] for i in idx]
    fig, axes = plt.subplots(1, len(chain), figsize=(size * len(chain), size + 0.4), squeeze=False)
    for ax, i in zip(axes[0], chain):
        ind = log.individuals[i]
        ax.imshow(problem.to_image(ind.genome, image_size), interpolation="lanczos")
        clean(ax)
        ax.set_title(f"g{ind.generation}\n{ind.origin}", fontsize=6.5, color=INK)
        _frame(ax, ORIGIN_COLORS.get(ind.origin, GRAY), 2)
    fig.tight_layout(pad=0.3)
    return fig


def plot_genealogy(log, ax=None, max_nodes: int = 600, shown_only: bool = True, annotate_best: bool = True):
    """Genealogy as a layered graph: generations left to right, parent → child edges,
    nodes coloured by the variation operator; chosen individuals enlarged and framed."""
    import networkx as nx
    ax = ax_or_new(ax, (8, 4.5))
    shown = set(log.shown_ids()) if shown_only else set(log.individuals)
    chosen = set(log.chosen_ids())
    ids = sorted(shown)[-max_nodes:]
    G = nx.DiGraph()
    for i in ids:
        G.add_node(i)
    for i in ids:
        for p in log.individuals[i].parents:
            if p in G:
                G.add_edge(p, i)
    gens = {}
    for i in ids:
        gens.setdefault(log.individuals[i].generation, []).append(i)
    pos = {}
    for g, members in gens.items():
        members = sorted(members, key=lambda i: -(log.individuals[i].meta.get("true_utility") or 0))
        for k, i in enumerate(members):
            pos[i] = (g, k - (len(members) - 1) / 2)
    for a, b in G.edges():
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=LIGHT, lw=0.7, zorder=1)
    for i in ids:
        ind = log.individuals[i]
        c = ORIGIN_COLORS.get(ind.origin, GRAY)
        big = i in chosen
        ax.scatter(*pos[i], s=46 if big else 14, color=c, edgecolors=CHOSEN if big else "none",
                   linewidths=1.3 if big else 0, zorder=3)
    if annotate_best and log.records and log.records[-1].best_id in pos:
        b = log.records[-1].best_id
        chain = [c for c in lineage(log, b) if c in pos]
        ax.plot([pos[c][0] for c in chain], [pos[c][1] for c in chain], color=BRAND, lw=2, zorder=2)
    used = sorted({log.individuals[i].origin for i in ids})
    for o in used:
        ax.scatter([], [], color=ORIGIN_COLORS.get(o, GRAY), s=20, label=o)
    ax.scatter([], [], s=46, color="white", edgecolors=CHOSEN, label="chosen")
    ax.legend(fontsize=7, frameon=False, ncol=min(len(used) + 1, 6), loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.set_xlabel("generation", fontsize=8)
    ax.set_yticks([])
    despine(ax, keep=("bottom",))
    return ax


def _vectors(log, problem, ids, space):
    if space == "phenotype":
        return np.array([problem.features(log.individuals[i].genome) for i in ids])
    if problem is not None and problem.space is not None:
        return np.array([problem.space.normalize(log.individuals[i].genome) for i in ids])
    return np.array([np.asarray(log.individuals[i].genome, float) for i in ids])


def _project(X, method, seed=0):
    if method == "mds":
        try:
            from sklearn.manifold import MDS
        except ImportError:  # classical (Torgerson) MDS without scikit-learn
            D2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
            n = len(X)
            J = np.eye(n) - np.ones((n, n)) / n
            w, V = np.linalg.eigh(-0.5 * J @ D2 @ J)
            idx = np.argsort(w)[::-1][:2]
            return V[:, idx] * np.sqrt(np.clip(w[idx], 0, None))
        try:
            return MDS(2, random_state=seed, init="classical_mds", n_init=1).fit_transform(X)
        except TypeError:  # scikit-learn < 1.8
            return MDS(2, random_state=seed, normalized_stress="auto").fit_transform(X)
    if method == "tsne":
        try:
            from sklearn.manifold import TSNE
        except ImportError as err:
            raise ImportError("method='tsne' needs scikit-learn: pip install 'easyiec[ml]'") from err
        return TSNE(2, random_state=seed, perplexity=min(30, max(5, len(X) // 4))).fit_transform(X)
    Xc = X - X.mean(0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    return Xc @ Vt[:2].T


def plot_embedding(log, problem=None, method: str = "pca", space: str = "genome", color: str = "generation",
                   target=None, ax=None, trajectory: bool = True):
    """2-D map (PCA, MDS or t-SNE) of every shown individual; chosen ones outlined;
    the path of the chosen centroids shows how the search moved."""
    ax = ax_or_new(ax, (6, 5))
    ids = log.shown_ids()
    X = _vectors(log, problem, ids, space)
    extra = None
    if target is not None:
        t = problem.space.normalize(target) if space == "genome" and problem is not None else np.asarray(target, float)
        X = np.vstack([X, t])
        extra = len(ids)
    Y = _project(X, method)
    chosen = set(log.chosen_ids())
    if color == "true_utility":
        c = np.array([log.individuals[i].meta.get("true_utility") or 0 for i in ids])
        cmap = "viridis"
    else:
        c = np.array([log.individuals[i].generation for i in ids])
        cmap = "Blues"
    sc = ax.scatter(Y[: len(ids), 0], Y[: len(ids), 1], c=c, cmap=cmap, s=18, edgecolors="none", zorder=2)
    ci = [k for k, i in enumerate(ids) if i in chosen]
    ax.scatter(Y[ci, 0], Y[ci, 1], s=40, facecolors="none", edgecolors=CHOSEN, linewidths=1.1, zorder=3)
    if trajectory:
        pos = {i: k for k, i in enumerate(ids)}
        path = []
        for r in log.records:
            ch = [pos[i] for i in r.feedback.chosen(r.query) if i in pos]
            if ch:
                path.append(Y[ch].mean(0))
        if path:
            P = np.array(path)
            ax.plot(P[:, 0], P[:, 1], color=INK, lw=1.2, alpha=0.7, zorder=4)
            ax.scatter(P[-1, 0], P[-1, 1], marker="*", s=140, color=CHOSEN, zorder=5)
    if extra is not None:
        ax.scatter(Y[extra, 0], Y[extra, 1], marker="X", s=120, color=KEPT, edgecolors="white", zorder=6, label="target")
        ax.legend(fontsize=7, frameon=False)
    plt.colorbar(sc, ax=ax, label=color.replace("_", " "), shrink=0.8)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"{method.upper()} map of the {space} space", fontsize=9)
    return ax


def plot_anytime(result, ax=None, x: str = "n_items", label: str | None = None, color=None, show_shown: bool = True):
    """Best-so-far ground-truth utility of one run, with the utilities of all shown candidates."""
    ax = ax_or_new(ax)
    xs, ys = result.curve(x)
    ax.step(xs, ys, where="post", color=color or BRAND, lw=2, label=label or result.strategy)
    if show_shown:
        log = result.log
        for r in log.records:
            xv = {"n_items": r.n_items_cum, "n_queries": r.n_queries_cum, "n_decisions": r.n_decisions_cum,
                  "step": r.step + 1}[x]
            u = [log.true_utility(i) for i in r.query.ids]
            ch = set(r.feedback.chosen(r.query))
            for i, v in zip(r.query.ids, u):
                if v is not None:
                    ax.scatter(xv, v, s=10 if i not in ch else 22, color=CHOSEN if i in ch else LIGHT, zorder=1)
    ax.set_xlabel(x.replace("_", " "), fontsize=8)
    ax.set_ylabel("ground-truth utility", fontsize=8)
    ax.set_ylim(-0.02, 1.02)
    despine(ax)
    return ax


def plot_convergence(results_or_frame, x: str = "n_items", ax=None, by: str = "label", grid=None, title=None):
    """Mean best-so-far curves with bootstrap bands of several strategies/evaluators."""
    from ..validation.runs import aggregate_curves, curve_frame
    ax = ax_or_new(ax)
    df = results_or_frame if hasattr(results_or_frame, "columns") else curve_frame(results_or_frame, x=x)
    if grid is None:
        grid = np.linspace(0, df[x].max(), 60)
    ag = aggregate_curves(df, x=x, by=by, grid=grid)
    for k, (lab, g) in enumerate(ag.groupby(by, sort=False)):
        col = color_for(k)
        ax.plot(g[x], g["mean"], color=col, lw=2, label=lab)
        ax.fill_between(g[x], g["lo"], g["hi"], color=col, alpha=0.15, lw=0)
    ax.set_xlabel(x.replace("_", " "), fontsize=8)
    ax.set_ylabel("best ground-truth utility", fontsize=8)
    ax.legend(fontsize=7, frameon=False)
    if title:
        ax.set_title(title, fontsize=9)
    despine(ax)
    return ax


def plot_gene_trajectories(log, problem, genes=None, ax=None, chosen_only: bool = True):
    """Normalized gene values of the chosen individuals over the queries (parallel lines over time)."""
    ax = ax_or_new(ax, (7, 4))
    genes = list(range(min(problem.dim, 8))) if genes is None else genes
    for k, g in enumerate(genes):
        xs, ys = [], []
        for r in log.records:
            ids = r.feedback.chosen(r.query) if chosen_only else r.query.ids
            for i in ids:
                if i in log.individuals:
                    xs.append(r.step)
                    ys.append(problem.space.normalize(log.individuals[i].genome)[g])
        ax.scatter(xs, ys, s=8, color=color_for(k), alpha=0.6)
        if xs:
            order = np.argsort(xs)
            xa, ya = np.array(xs)[order], np.array(ys)[order]
            ux = np.unique(xa)
            ax.plot(ux, [ya[xa == u].mean() for u in ux], color=color_for(k), lw=1.6, label=problem.space.names[g])
    ax.set_xlabel("query", fontsize=8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylabel("gene value (unit cube)", fontsize=8)
    ax.legend(fontsize=6.5, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.15))
    despine(ax)
    return ax


def plot_utility_by_step(log, ax=None):
    """Distribution of the ground-truth utility of the shown candidates per query; chosen ones in vermilion."""
    ax = ax_or_new(ax, (7, 3.6))
    data, steps = [], []
    for r in log.records:
        u = [log.true_utility(i) for i in r.query.ids]
        u = [v for v in u if v is not None]
        if u:
            data.append(u)
            steps.append(r.step)
            ch = [log.true_utility(i) for i in r.feedback.chosen(r.query)]
            ch = [v for v in ch if v is not None]
            ax.scatter([r.step] * len(ch), ch, s=14, color=CHOSEN, zorder=3)
    if data:
        bp = ax.boxplot(data, positions=steps, widths=0.6, patch_artist=True, showfliers=False)
        for b in bp["boxes"]:
            b.set(facecolor=LIGHT, edgecolor=GRAY)
        for m in bp["medians"]:
            m.set(color=BRAND)
    ax.set_xlabel("query", fontsize=8)
    ax.set_ylabel("ground-truth utility", fontsize=8)
    ticks = steps[:: max(1, len(steps) // 12)]
    ax.set_xticks(ticks, [str(s) for s in ticks])
    despine(ax)
    return ax


def plot_diversity(log, problem, ax=None, space: str = "genome"):
    """Diversity of the shown candidates per query (mean normalized pairwise distance)."""
    from ..validation.runs import diversity
    ax = ax_or_new(ax, (6, 3))
    d = diversity(log, problem, space)
    ax.plot(np.arange(len(d)), d, color=BRAND, lw=2)
    ax.set_xlabel("query", fontsize=8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylabel(f"{space} diversity", fontsize=8)
    despine(ax)
    return ax


def plot_preference_landscape(model, problem, dims=(0, 1), log=None, base=None, ax=None, resolution: int = 60,
                              show_std: bool = False):
    """2-D slice of a learned utility (mean or std) through ``base`` (default: centre), with observed items."""
    ax = ax_or_new(ax, (5.4, 4.6))
    d = problem.dim
    b = problem.space.normalize(base) if base is not None else np.full(d, 0.5)
    g = np.linspace(0, 1, resolution)
    A, B = np.meshgrid(g, g)
    Z = np.tile(b, (resolution * resolution, 1))
    Z[:, dims[0]] = A.ravel()
    Z[:, dims[1]] = B.ravel()
    m, s = model.predict(Z)
    V = (s if show_std else m).reshape(resolution, resolution)
    cs = ax.contourf(A, B, V, levels=20, cmap="viridis")
    plt.colorbar(cs, ax=ax, label="posterior std" if show_std else "learned utility", shrink=0.85)
    if log is not None:
        shown = log.shown_ids()
        P = np.array([problem.space.normalize(log.individuals[i].genome)[list(dims)] for i in shown])
        ax.scatter(P[:, 0], P[:, 1], s=8, color="white", edgecolors="none", alpha=0.6)
        ch = [i for i in log.chosen_ids() if i in log.individuals]
        if ch:
            C = np.array([problem.space.normalize(log.individuals[i].genome)[list(dims)] for i in ch])
            ax.scatter(C[:, 0], C[:, 1], s=20, facecolors="none", edgecolors=CHOSEN)
    ax.set_xlabel(problem.space.names[dims[0]], fontsize=8)
    ax.set_ylabel(problem.space.names[dims[1]], fontsize=8)
    return ax


def plot_pareto(problem, individuals, objectives=None, chosen=(), ax=None):
    """Objective-space scatter with the non-dominated set highlighted and the chosen candidates framed."""
    from ..strategies.multiobjective import non_dominated_sort
    ax = ax_or_new(ax, (5.4, 4.4))
    names = objectives or problem.objectives_names()[:2]
    senses = getattr(problem, "objective_senses", {k: -1 for k in names})
    O = np.array([[problem.objectives(i.genome)[k] for k in names] for i in individuals])
    F = -O * np.array([senses.get(k, -1) for k in names])
    front = non_dominated_sort(F)[0]
    ax.scatter(O[:, 0], O[:, 1], s=14, color=LIGHT)
    ax.scatter(O[front, 0], O[front, 1], s=24, color=BRAND, label="non-dominated")
    cid = set(chosen)
    ci = [k for k, i in enumerate(individuals) if i.id in cid]
    ax.scatter(O[ci, 0], O[ci, 1], s=70, facecolors="none", edgecolors=CHOSEN, linewidths=1.5, label="chosen")
    ax.set_xlabel(names[0], fontsize=8)
    ax.set_ylabel(names[1], fontsize=8)
    ax.legend(fontsize=7, frameon=False)
    despine(ax)
    return ax


def plot_strategy_state(strategy, ax=None):
    """Strategy-specific internal state: CMA-ES step size and mean, ES step sizes, PSO swarm, MAP-Elites archive."""
    ax = ax_or_new(ax, (5, 4))
    name = type(strategy).__name__
    if hasattr(strategy, "archive") and isinstance(strategy.archive, dict):
        b = strategy.bins
        M = np.full((b, b), np.nan)
        for (i, j), e in strategy.archive.items():
            M[j, i] = e.meta.get("true_utility") if e.meta.get("true_utility") is not None else 1.0
        im = ax.imshow(M, origin="lower", cmap="viridis", vmin=0, vmax=1)
        plt.colorbar(im, ax=ax, label="elite utility", shrink=0.85)
        ax.set_title(f"MAP-Elites archive ({100 * strategy.coverage():.0f} % filled)", fontsize=9)
        prob = getattr(strategy, "problem", None)
        desc = getattr(prob, "descriptors", None)
        fn = getattr(prob, "feature_names", None)
        if desc and fn and all(isinstance(dd[0], int) and dd[0] < len(fn) for dd in desc[:2]):
            ax.set_xlabel(f"{fn[desc[0][0]]} (bin)", fontsize=8)
            ax.set_ylabel(f"{fn[desc[1][0]]} (bin)", fontsize=8)
        else:
            ax.set_xlabel("descriptor 1", fontsize=8)
            ax.set_ylabel("descriptor 2", fontsize=8)
    elif hasattr(strategy, "C"):
        D = np.sqrt(np.clip(np.linalg.eigvalsh(strategy.C), 0, None)) * strategy.sigma
        ax.bar(np.arange(len(D)), np.sort(D)[::-1], color=BRAND)
        ax.set_title(f"{name}: axis lengths σ·√λ_i (σ={strategy.sigma:.3f})", fontsize=9)
        despine(ax)
    elif hasattr(strategy, "X") and hasattr(strategy, "V"):
        ax.scatter(strategy.X[:, 0], strategy.X[:, 1], color=BRAND)
        ax.quiver(strategy.X[:, 0], strategy.X[:, 1], strategy.V[:, 0], strategy.V[:, 1], color=GRAY, angles="xy")
        if strategy.g is not None:
            ax.scatter(*strategy.g[:2], marker="*", s=150, color=CHOSEN)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(f"{name}: swarm (first two genes)", fontsize=9)
    else:
        pop = strategy.population()
        S = [np.mean(p.params["sigma"]) for p in pop if "sigma" in p.params]
        ax.hist(S, bins=10, color=BRAND)
        ax.set_title(f"{name}: mean step sizes of the population", fontsize=9)
        despine(ax)
    return ax


def animate_session(log, problem, path: str, max_items: int = 9, tile: int = 128, fps: float = 1.5) -> str:
    """GIF animation: one frame per query, chosen candidates framed (Pillow)."""
    from PIL import Image
    frames = []
    for r in log.records:
        items = r.query.items[:max_items]
        imgs = [problem.to_image(it.genome, tile) for it in items]
        ch = set(r.feedback.chosen(r.query))
        hl = {k: (213, 94, 0) for k, it in enumerate(items) if it.id in ch}
        frames.append(Image.fromarray(compose_grid(imgs, [f"q{r.step}·{k + 1}" for k in range(len(items))], ncols=3,
                                                   tile=tile, highlight=hl)))
    if frames:
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
    return path
