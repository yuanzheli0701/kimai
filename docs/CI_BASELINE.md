# First run of the Kimai tests

Before we added any test of our own, we ran Kimai's test suite in GitHub Actions to have a reference
point. The numbers below are for Kimai's tests only, not for our tests.

| | |
|---|---|
| Date | 2026-12-14 |
| Workflow | Kimai Quality Pipeline |
| Run | [#1](https://github.com/yuanzheli0701/kimai/actions/runs/49256016131) |
| Commit | `96c36d7` on `ci/quality-pipeline` (Kimai code at `main` `8db457a`) |
| Runner | ubuntu-latest |
| PHP | 8.2.36 with pcov |
| Composer | 2.11.4 |
| PHPUnit | 10.5.67 |
| MySQL | 8.4.13 |
| Job time | 3 min 31 s |

## Results

| Suite | Tests | Passed | Failures | Errors | Skipped | Pass rate | Time |
|---|---|---|---|---|---|---|---|
| Unit | 4,169 | 4,165 | 0 | 0 | 4 | 99.90% | 20 s |
| Integration | 1,584 | 1,580 | 0 | 0 | 4 | 99.75% | 133 s |
| **Total** | **5,753** | **5,745** | **0** | **0** | **8** | **99.86%** | **153 s** |

"Tests" includes the skipped tests, so we computed the pass rate as `(tests - skipped) / tests`.

The PHPUnit output says 8.12 s for unit and 115.85 s for integration. The times in the table are wall
clock and also include the start up, the database reset and the coverage collection.

The unit run printed 37 direct deprecation notices and 6 other notices. There were no failures.

## Coverage

| | |
|---|---|
| Statements | 29,451 |
| Covered statements | 26,544 |
| Coverage | 90.13% |

We get the coverage with pcov on both suites and merge the two Clover files in `scripts/ci/metrics.py`.
The source configuration in `phpunit.xml.dist` covers `src/` and `templates/`.

A second run on the same commit gave 90.03%, so the exact number moves a little between runs. We use
about 90% as our reference.

## Running it again

```bash
composer install
composer tests-unit
composer tests-integration
```

Or from GitHub:

```bash
gh workflow run quality-pipeline.yml --repo yuanzheli0701/kimai
```

The artifacts of a run are the JUnit files, the two coverage files, `metrics.json`, `dashboard.html`,
`environment.txt` and the PHPUnit logs.

## What we take from this

The Kimai suite is big (5,753 tests) and passes. A full run with coverage takes about 3.5 minutes on
GitHub Actions, which is fast enough to keep in CI.

We use this run only as a reference. Our own tests will be a separate suite with their own report, so
the two do not get mixed.
