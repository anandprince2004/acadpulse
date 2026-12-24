# AcadPulse Classification Rules

The [classifier](../services/classifier.py) answers two questions for each student. How far does each indicator fall below its target? How many indicators raise concerns? Faculty use the resulting priority to decide whom to contact first.

A higher score means greater concern. A score of 6 out of 6 means that all three indicators fall below their severe thresholds.

## Default Thresholds

| Indicator | Preferred Threshold | Severe Threshold |
|---|---:|---:|
| Attendance | 75% | 60% |
| Examination marks | 60% | 40% |
| Assignment completion | 80% | 50% |

## Indicator Scoring

- Score 0: Value is at or above the preferred threshold.
- Score 1: Value is below the preferred threshold but at or
  above the severe threshold.
- Score 2: Value is below the severe threshold.

All academic indicators must be finite numeric percentages
between 0 and 100.

Attendance represents the student's attendance percentage.
Examination marks represent marks normalized to a percentage.
Assignment completion represents the percentage of assigned
work completed, rather than marks obtained in assignments.

Invalid or missing academic indicators are rejected rather
than assigned a support score.

## Overall Support Score

The **support score** adds the three indicator scores and ranges from 0 to 6. The **concern count** counts indicators scoring 1 or 2 and ranges from 0 to 3. A single severe indicator contributes two points but counts as one concern.

## Classification Logic

| Condition | Support Priority |
|---|---|
| Total score equals 0 | Low |
| Total score is 1–2 and concern count is 1 | Moderate |
| Total score is at least 3 or concern count is at least 2 | High |

The multiple-indicator safeguard ensures that students
with concerns across two academic indicators are assigned
High Support Priority even when their total score is 2.

A single severe concern results in Moderate Support Priority
and must remain visible in the individual explanation.

## Example Classifications

These rows use the [sample dataset](../data/sample_students.csv) and
default thresholds. The three scores follow the same order as the
percentage columns.

| Student ID | Attendance | Exam marks | Assignment completion | Scores | Total | Concerns | Priority |
|---|---:|---:|---:|---|---:|---:|---|
| STU008 | 75% | 60% | 80% | 0 + 0 + 0 | 0 | 0 | Low |
| STU009 | 59.99% | 85% | 95% | 2 + 0 + 0 | 2 | 1 | Moderate |
| STU010 | 70% | 55% | 85% | 1 + 1 + 0 | 2 | 2 | High |
| STU003 | 54% | 35% | 40% | 2 + 2 + 2 | 6 | 3 | High |

STU009 and STU010 both score 2. Only attendance raises a concern for
STU009. For STU010, both attendance and exam marks raise concerns.

### Try a what-if scenario

Load STU010 in **What-If Analysis** and keep attendance at 70% and assignment completion at 85%. Raise exam marks from 55% to 60%. At exactly 60%, the exam score becomes 0. Attendance contributes the remaining point, so the simulated priority becomes Moderate. The original record stays unchanged.

## Explainability

Every analyzed record contains:

- Individual indicator scores.
- Total support score.
- Indicator concern count.
- Support priority.
- Indicator-wise explanations.
- Overall classification reason.
- Suggested academic support actions.

## Configurability

Faculty can change the thresholds in **Settings**. A saved change applies across student analysis, dashboard summaries, reports and simulations. It leaves the recorded percentages intact. See the [rules API](API_CONTRACT.md#configurable-classification-rules) for the request format.

Thresholds are persisted in SQLite. Classification
results are generated dynamically using current rules.

Each severe threshold must be lower than its corresponding
preferred threshold. Both thresholds must be between
0 and 100.

## Limitations

- Default thresholds are prototype assumptions, not
  academically validated or official institutional criteria.
- The system does not establish the causes of academic difficulties.
- What-if analysis illustrates rule-based scenarios and
  does not predict future academic performance.
- Recommendations are supportive suggestions, not automatic
  intervention decisions.
- Final academic decisions remain with faculty.
