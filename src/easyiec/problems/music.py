"""Melodies: interactive evolution of short tunes (piano roll + audio).

Music is a classic IEC domain (GenJam: Biles, 1994; Takagi, 2001): fitness is
heard, not computed. Melodies are shown as piano rolls (for people and vision
models), described in note names (for text models) and synthesized as audio
(:meth:`Melody.to_audio`, :meth:`Melody.wav_bytes`) for listening in notebooks.
"""

from __future__ import annotations

import io
import wave

import numpy as np

from ..core.problem import Problem
from ..core.space import Box

__all__ = ["Melody"]

_SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10],
           "pentatonic": [0, 2, 4, 7, 9]}
_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


class Melody(Problem):
    """Sixteen-step melodies in a chosen scale.

    Each step gene is a scale degree (two octaves), a *hold* (the previous note
    continues) or a *rest*; further genes choose the scale, the root and the
    tempo. Heuristic objectives describe singability: the share of stepwise
    motion, the mean interval, the range, whether the tune ends on the tonic,
    and repetition of motifs.
    """

    name = "melody"
    title = "Melody"
    domain = "music"
    goal = "Choose the melodies that sound the most catchy, singable and well-shaped."
    description = "Each candidate is a 16-step melody shown as a piano roll (time to the right, pitch up)."
    n_steps = 16
    objective_senses = {"stepwise": 1, "mean_interval": -1, "range": -1, "ends_on_tonic": 1, "repetition": 1}

    def __init__(self, n_steps: int = 16):
        self.n_steps = n_steps
        n_deg = 14
        self.n_deg = n_deg
        names = [f"step{i + 1}" for i in range(n_steps)] + ["scale", "root", "tempo"]
        kinds = ["cat"] * n_steps + ["cat", "cat", "real"]
        cats = {i: [str(d) for d in range(n_deg)] + ["hold", "rest"] for i in range(n_steps)}
        cats[n_steps] = list(_SCALES)
        cats[n_steps + 1] = _NAMES
        self.space = Box([0] * n_steps + [0, 0, 70], [n_deg + 2] * n_steps + [len(_SCALES), 12, 160], names=names,
                         kinds=kinds, categories=cats)
        self.objective_senses = dict(self.objective_senses)
        self.feature_names = list(self.objective_senses) + ["rest_ratio", "tempo"]
        self.descriptors = ((0, (0.0, 1.0)), (4, (0.0, 1.0)))

    def notes(self, x):
        """List of ``(start_step, length, midi_pitch)`` and the decoded parameters."""
        p = self.space.decode(x)
        scale = _SCALES[list(_SCALES)[p["scale"]]]
        root = 60 + p["root"] - (12 if p["root"] > 6 else 0)
        out = []
        for k in range(self.n_steps):
            g = p[f"step{k + 1}"]
            if g == self.n_deg:  # hold
                if out and out[-1][0] + out[-1][1] == k:
                    out[-1] = (out[-1][0], out[-1][1] + 1, out[-1][2])
                continue
            if g == self.n_deg + 1:  # rest
                continue
            octave, deg = divmod(g, len(scale))
            out.append((k, 1, root + 12 * octave + scale[deg % len(scale)]))
        return out, p, root

    def objectives(self, x):
        notes, p, root = self.notes(x)
        if len(notes) < 2:
            return {"stepwise": 0.0, "mean_interval": 12.0, "range": 0.0, "ends_on_tonic": 0.0, "repetition": 0.0}
        pitches = np.array([n[2] for n in notes])
        iv = np.abs(np.diff(pitches))
        motif = [tuple(np.diff(pitches[i:i + 4])) for i in range(len(pitches) - 3)]
        rep = 1 - len(set(motif)) / max(len(motif), 1) if motif else 0.0
        return {"stepwise": float(np.mean(iv <= 2)), "mean_interval": float(iv.mean()),
                "range": float(pitches.max() - pitches.min()), "ends_on_tonic": float((pitches[-1] - root) % 12 == 0),
                "repetition": float(rep)}

    def objectives_names(self):
        return list(self.objective_senses)

    def features(self, x):
        o = self.objectives(x)
        notes, p, _ = self.notes(x)
        sounding = sum(n[1] for n in notes)
        return np.clip(np.array([o["stepwise"], o["mean_interval"] / 12, o["range"] / 24, o["ends_on_tonic"],
                                 o["repetition"], 1 - sounding / self.n_steps, (p["tempo"] - 70) / 90]), 0, 1)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        f = self.features(x)
        s = (0.35 + 0.65 * o["stepwise"]) * np.exp(-max(o["range"] - 12, 0) / 6) * (0.6 + 0.4 * o["ends_on_tonic"])
        s *= (0.7 + 0.3 * o["repetition"]) * np.exp(-max(f[5] - 0.3, 0) / 0.2)
        return float(s)

    def render_plot(self, x, ax):
        notes, p, root = self.notes(x)
        for k in range(self.n_steps + 1):
            ax.axvline(k, color="#E3E7EC" if k % 4 else "#BFC7D0", lw=0.6, zorder=0)
        for s, L, m in notes:
            ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
                (s + 0.05, m - 0.4), L - 0.1, 0.8, fc="#285780", ec="#14304A"))
        ax.set_xlim(0, self.n_steps)
        ax.set_ylim(root - 3, root + 27)
        ax.set_yticks([root, root + 12, root + 24])
        ax.set_yticklabels([_NAMES[(root) % 12] + str(root // 12 - 1), "", ""], fontsize=6)
        ax.set_xticks([])
        ax.set_title(f"{list(_SCALES)[p['scale']]} · {int(p['tempo'])} bpm", fontsize=7)

    def describe(self, x):
        notes, p, root = self.notes(x)
        txt = " ".join(f"{_NAMES[m % 12]}{m // 12 - 1}({L})" for s, L, m in notes)
        return (f"{_NAMES[root % 12]} {list(_SCALES)[p['scale']]}, {int(p['tempo'])} bpm, 16 steps; notes with lengths in "
                f"steps: {txt}")

    def to_audio(self, x, sr: int = 22050) -> np.ndarray:
        """Mono float waveform in ``[-1, 1]`` (additive synthesis with an ADSR envelope)."""
        notes, p, _ = self.notes(x)
        step = 60.0 / p["tempo"] / 2
        y = np.zeros(int(sr * step * self.n_steps) + sr // 4)
        for s, L, m in notes:
            f = 440.0 * 2 ** ((m - 69) / 12)
            n = int(sr * step * L)
            t = np.arange(n) / sr
            env = np.minimum(1, t / 0.01) * np.exp(-2.5 * t / max(step * L, 1e-3))
            w = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)) * env
            i0 = int(sr * step * s)
            y[i0:i0 + n] += w
        return y / (np.abs(y).max() + 1e-9) * 0.9

    def wav_bytes(self, x, sr: int = 22050) -> bytes:
        """The melody as a 16-bit PCM WAV file (bytes)."""
        y = (self.to_audio(x, sr) * 32767).astype(np.int16)
        bio = io.BytesIO()
        with wave.open(bio, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(y.tobytes())
        return bio.getvalue()
