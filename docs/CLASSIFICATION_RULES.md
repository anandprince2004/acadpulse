# AcadPulse Classification Rules

## Overview

AcadPulse is an explainable rule-based academic decision-support
system. It identifies academic indicators that may warrant
additional faculty review.

It does not make automatic academic decisions.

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

Total Score = Attendance Score + Examination Score
              + Assignment Score

Possible total score: 0–6.

Concern Count is the number of indicators with a score
greater than zero.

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

Faculty can modify classification thresholds without
changing the source code.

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
