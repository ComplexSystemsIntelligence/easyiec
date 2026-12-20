> Sixteen-step melodies in a chosen scale. Each step gene is a scale degree (two octaves), a hold (the previous note continues) or a rest; further genes choose the scale, the root and the tempo.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Melody.html

# easyiec.problems.Melody

classeasyiec.problems.Melody(*n_steps=16*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Sixteen-step melodies in a chosen scale.

Each step gene is a scale degree (two octaves), a *hold* (the previous note continues) or a *rest*; further genes choose the scale, the root and the tempo. Heuristic objectives describe singability: the share of stepwise motion, the mean interval, the range, whether the tune ends on the tonic, and repetition of motifs.

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.describe)

Text description of a candidate (for text-only judges).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.features)

Phenotype features in psychological space (default: image features).

notes(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.notes)

List of `(start_step,length,midi_pitch)` and the decoded parameters.

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.objectives)

Key performance indicators (engineering problems); empty by default.

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

to_audio(*x*, *sr=22050*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.to_audio)

Mono float waveform in `[-1,1]` (additive synthesis with an ADSR envelope).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

wav_bytes(*x*, *sr=22050*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/music.html#Melody.wav_bytes)

The melody as a 16-bit PCM WAV file (bytes).

## Examples using `easyiec.problems.Melody`

!

[Beyond images: melodies and slogans](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_06_music_and_text.html)

Beyond images: melodies and slogans
