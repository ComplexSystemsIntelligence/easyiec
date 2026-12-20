> Harmonograph drawings: two damped pendulums per axis. x(t)=big[(1-m_x)sin(f_1t+p_1)+m_xsin(f_2t+p_2)big]e^-dt, and the same for y with the third and fourth pendulum.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Harmonograph.html

# easyiec.problems.Harmonograph

classeasyiec.problems.Harmonograph(*n_points=5000*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/generative.html#Harmonograph)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Harmonograph drawings: two damped pendulums per axis.

$x(t)=\big[(1-m_x)\sin(f_1t+p_1)+m_x\sin(f_2t+p_2)\big]e^{-dt}$, and the same for $y$ with the third and fourth pendulum. Frequencies are small integers plus a common detuning, which produces the classical slowly precessing rosettes. Harmonograph-like generators are a current test bed for VLM aesthetic judges (Krol and McCormack, 2026).

## Examples using `easyiec.problems.Harmonograph`

!

[Seven ways to answer: feedback protocols](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_02_protocols.html)

Seven ways to answer: feedback protocols

!

[Generative art: CPPNs, harmonographs, superformula and cellular automata](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_02_generative_art.html)

Generative art: CPPNs, harmonographs, superformula and cellular automata
