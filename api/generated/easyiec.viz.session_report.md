> Write an HTML report of a finished session (Result or Session) and return its path.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.session_report.html

# easyiec.viz.session_report

easyiec.viz.session_report(*result*, *path*, ***, *evaluator=None*, *title=None*, *max_history=12*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/viz/report.html#session_report)

Write an HTML report of a finished session (`Result` or `Session`) and return its path.

Sections: summary and effort, the session film strip, the best candidate and its lineage, ground-truth curves (when an oracle was recorded), the genealogy, the search trajectory, gene trajectories, position bias of the answers, and the escalation timeline of hybrid evaluators.

## Examples using `easyiec.viz.session_report`

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session
