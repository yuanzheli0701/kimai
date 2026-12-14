# II3525 Final Project: Testing Kimai

[![Quality pipeline](https://github.com/yuanzheli0701/kimai/actions/workflows/quality-pipeline.yml/badge.svg)](https://github.com/yuanzheli0701/kimai/actions/workflows/quality-pipeline.yml)

We use this fork of [kimai/kimai](https://github.com/kimai/kimai) for our II3525 final project.
Kimai is an open source time tracking and project management application written in PHP and Symfony
(AGPL-3.0). We did not write Kimai. Our part of the project is the testing work: a test plan, automated
tests for eight areas of the application, three small features developed with TDD, and a CI pipeline.

## Version

| | |
|---|---|
| Upstream | https://github.com/kimai/kimai |
| Our fork | https://github.com/yuanzheli0701/kimai |
| Commit we test | `8db457a923c75492d3f165dde7bd46ee8b8dd051` (main, 2026-12-13) |
| Kimai release when we forked | 2.74.0 (2026-11-28) |
| License | AGPL-3.0 |
| Stack | PHP 8.2, Symfony, Twig, JavaScript, MySQL / MariaDB |

## Tests

Kimai already has tests in `tests/`. Those tests are Kimai's, not ours, so we do not change them. We keep
them as a regression check and we report them separately from our tests.

Our tests go in `student-tests/`:

| Folder | Type |
|---|---|
| `student-tests/unit/` | PHPUnit unit tests |
| `student-tests/integration/` | PHPUnit integration tests |
| `student-tests/ui/` | Playwright |
| `student-tests/api/` | Postman / Newman |
| `student-tests/bdd/` | Behave |

We started with the unit tests for Project Cost Variance (T3). The other suites will be added as we go.

## What we test

| Area | Manual cases |
|---|---|
| Authentication | 5 |
| Customer Management | 5 |
| Project Management | 7 |
| Activity Management | 5 |
| Timesheet Management | 12 |
| Rate Calculation | 12 |
| Budget Management | 8 |
| Role and Permissions | 6 |
| **Total** | **60** |

The course asks for at least 42 of the 60 manual cases covered by unit tests, so we plan to reach 70%.
The rest is covered by integration, UI, API and BDD tests.

## New features

| Feature | Behaviour |
|---|---|
| Project budget forecast | Forecast the final cost from the current spending rate (€6,500 spent in 15 of 30 days gives €13,000). |
| Timesheet anomaly detection | Classify a day of work: 0-8h Normal, 8-12h Warning, more than 12h Critical. |
| Project cost variance | Compare planned and actual cost (€10,000 planned and €12,000 actual gives +20%). |

We develop each feature with TDD: write a failing test, make it pass, then clean up the code.

T3 is done, the report with the Red, Green and Refactor steps is in
[docs/TDD_Report.md](docs/TDD_Report.md). T1 and T2 are still to do.

## Pipeline

The pipeline is `.github/workflows/quality-pipeline.yml`. It runs on push, every night at 02:00 UTC, and
manually from the Actions tab.

At the moment it installs Kimai, starts MySQL, runs Kimai's unit and integration tests and our unit
tests, then saves the reports as artifacts. The API, UI and BDD stages will be added when our tests are
ready.

Each run uploads:

- `junit-unit.xml` and `junit-integration.xml`
- `coverage-unit.xml` and `coverage-integration.xml`
- `junit-student-unit.xml` and `coverage-student-unit.xml`
- `metrics.json` and `dashboard.html`
- `logs/unit.log`, `logs/integration.log` and `logs/student-unit.log`

The upload step also runs when a test fails, so the logs are not lost.

## First run of the Kimai tests (2026-12-14)

Before we added any test of our own we ran Kimai's suite once, to have a reference point.

| | |
|---|---|
| Tests | 5,753 (4,169 unit + 1,584 integration) |
| Failures / errors | 0 / 0 |
| Skipped | 8 |
| Pass rate | 99.86% |
| Coverage | 90.13% of statements (26,544 / 29,451) |
| Execution time | 153 s (20 s unit + 133 s integration) |
| Environment | PHP 8.2.36, PHPUnit 10.5.67, MySQL 8.4.13, pcov |
| Run | [#1](https://github.com/yuanzheli0701/kimai/actions/runs/49256016131) |

The details are in [docs/CI_BASELINE.md](docs/CI_BASELINE.md).

## Branches

We work on short branches (`feature/...`, `testing/...`, `ci/...`) and merge them into `main` with a pull
request after the pipeline passes.

## Running the tests locally

You need PHP 8.2 with the extensions listed in `composer.json`, Composer and MySQL.

```bash
composer install
composer tests-unit
composer tests-integration
```

For the full suite:

```bash
composer tests
```

The test database is set in `phpunit.xml.dist` (`DATABASE_URL`, default
`mysql://kimai2_test:kimai2_test@127.0.0.1:3306/kimai2_test`). In CI the workflow sets `DATABASE_URL` and
`APP_ENV=test` and starts a MySQL container.

## Team

- `yuanzheli0701`
- `HongdaoNoah`
- `Hiba2004-1956`
