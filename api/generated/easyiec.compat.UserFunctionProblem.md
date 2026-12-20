> Wrap a MATLAB-style user function userfun(chrom, axes) as a problem. userfun receives one chromosome and a list of subfigrows axes (the column of subplots of that individual) and draws on them, exactly like the user functions of…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.compat.UserFunctionProblem.html

# easyiec.compat.UserFunctionProblem

classeasyiec.compat.UserFunctionProblem(*LB*, *UB*, *userfun*, *subfigrows=1*, *names=None*, *goal=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/compat/matlab.html#UserFunctionProblem)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Wrap a MATLAB-style user function `userfun(chrom,axes)` as a problem.

`userfun` receives one chromosome and a list of `subfigrows` axes (the column of subplots of that individual) and draws on them, exactly like the user functions of EASY-IEC.

## Examples using `easyiec.compat.UserFunctionProblem`

!

[From the MATLAB toolbox: the popu workflow](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_05_matlab_workflow.html)

From the MATLAB toolbox: the popu workflow
