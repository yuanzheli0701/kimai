# CI baseline — original Kimai test suite

This document records the **baseline** of the original Kimai test suite, measured on the project pipeline.
The original test suite is not counted as student work; it is used to separate the existing application
tests from the tests written by our team.

## Measurement

| Item | Value |
|---|---|
| Date (UTC) | 2026-12-14 |
| Pipeline | `Kimai Quality Pipeline` (`.github/workflows/quality-pipeline.yml`) |
| Run | [#1](https://github.com/yuanzheli0701/kimai/actions/runs/49256016131) |
| Commit | `96c36d7` on `ci/quality-pipeline` (Kimai code base `main` @ `8db457a`, 2026-12-13) |
| Runner | `ubuntu-latest` |
| PHP | 8.2.36 (NTS) with pcov |
| Composer | 2.11.4 |
| PHPUnit | 10.5.67 |
| Database | MySQL 8.4.13 |
| Job duration | 3 min 31 s |

## Results — original Kimai test suite

| Suite | Tests | Passed | Failures | Errors | Skipped | Pass rate | Duration (wall) |
|---|---|---|---|---|---|---|---|
| Unit (`--exclude-group integration`) | 4,169 | 4,165 | 0 | 0 | 4 | 99.90% | 20 s |
| Integration (`--group integration`) | 1,584 | 1,580 | 0 | 0 | 4 | 99.75% | 133 s |
| **Total** | **5,753** | **5,745** | **0** | **0** | **8** | **99.86%** | **153 s** |

Notes:

- "Tests" includes skipped tests; the pass rate is `(tests - failures - errors - skipped) / tests`.
- PHPUnit timings report 8.12 s (unit) and 115.85 s (integration); the wall-clock timings above
  include PHPUnit start-up, database bootstrap and coverage collection.
- The suite reports deprecation notices (37 direct, 6 other in the unit run) but no failures.

## Code coverage

| Metric | Value |
|---|---|
| Statements (merged unit + integration Clover reports) | 29,451 |
| Covered statements | 26,544 |
| Overall coverage | **90.13%** |

Coverage is measured by PHPUnit with pcov and reported per suite, then merged by
`scripts/ci/metrics.py`. The merged figure covers `src/` and `templates/` as configured in
`phpunit.xml.dist`.

## How to reproduce

```bash
# local
composer install
composer tests-unit
composer tests-integration

# CI
gh workflow run quality-pipeline.yml --repo yuanzheli0701/kimai
```

Artifacts from the pipeline run: `junit-unit.xml`, `junit-integration.xml`, `coverage-unit.xml`,
`coverage-integration.xml`, `metrics.json`, `dashboard.html`, `environment.txt` and the raw
PHPUnit logs (`logs/unit.log`, `logs/integration.log`).

## Interpretation for the project

- The original suite is large (5,753 tests) and already passes; it is our regression baseline.
- The baseline is fast enough for CI: unit + integration + coverage take about 3.5 minutes in total
  (including build and setup).
- Student tests will be added as a **separate suite and separate metrics** so that the distinction
  between original work and our work stays visible in every report.
