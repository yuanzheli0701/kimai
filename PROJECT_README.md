# II3525 Final Project — Automated Testing Campaign and Quality Assurance for Kimai

[![Kimai Quality Pipeline](https://github.com/yuanzheli0701/kimai/actions/workflows/quality-pipeline.yml/badge.svg)](https://github.com/yuanzheli0701/kimai/actions/workflows/quality-pipeline.yml)

This repository is a **fork of [kimai/kimai](https://github.com/kimai/kimai)** used for our II3525 Final Project.
Kimai is an open-source time-tracking and project-management application written in PHP and Symfony (AGPL-3.0).
We do not rebuild Kimai from scratch: we keep the existing application, add our own automated test suite,
three new features developed with TDD, and a CI/CD quality pipeline.

## Repository and version

| Item | Value |
|---|---|
| Upstream repository | https://github.com/kimai/kimai |
| Fork | https://github.com/yuanzheli0701/kimai |
| Version under test | `8db457a923c75492d3f165dde7bd46ee8b8dd051` (`main`, 2026-12-13, "Release 2.75" commit) |
| Latest published upstream tag at fork time | `2.74.0` (2026-11-28) |
| Date of the last commit in the original repository (at fork time) | 2026-12-13 |
| Licence | AGPL-3.0 |
| Backend stack | PHP >= 8.2, Symfony, Doctrine, MySQL / MariaDB |
| Frontend stack | Twig, JavaScript, HTML, CSS |

## Test suites: original vs student work

Kimai already ships with its own PHPUnit test suite. Those tests are a **baseline for regression checks**
and are **not counted as our own work**.

| Suite | Location | How to run | Counted as student work? |
|---|---|---|---|
| Original Kimai test suite | `tests/` | `composer tests`, `composer tests-unit`, `composer tests-integration` | **No** — baseline only |
| Student unit / integration tests | `student-tests/unit/`, `student-tests/integration/` | to be added | **Yes** |
| Student UI tests | `student-tests/ui/` | to be added | **Yes** |
| Student API tests | `student-tests/api/` | to be added | **Yes** |
| Student BDD scenarios | `student-tests/bdd/` | to be added | **Yes** |

## Planned student testing scope

| ID | Functional area | Planned manual cases |
|---|---|---|
| F1 | Authentication | 5 |
| F2 | Customer Management | 5 |
| F3 | Project Management | 7 |
| F4 | Activity Management | 5 |
| F5 | Timesheet Management | 12 |
| F6 | Rate Calculation | 12 |
| F7 | Budget Management | 8 |
| F8 | Role and Permissions | 6 |
| | **Total** | **60** |

Target: at least 70% of the manual cases (42) mapped to unit tests, plus integration, UI (Playwright),
API (Postman / Newman) and BDD (Gherkin / Behave) tests.

## Planned new features (TDD)

| ID | Feature | Rule |
|---|---|---|
| T1 | Project Budget Forecast | Forecast the final cost from the current spending rate (€6,500 in 15 of 30 days → €13,000). |
| T2 | Timesheet Anomaly Detection | Daily hours thresholds: 0–8h Normal, 8–12h Warning, more than 12h Critical. |
| T3 | Project Cost Variance | Variance between planned and actual cost (€10,000 planned, €12,000 actual → +20%). |

Each feature is developed with the Red → Green → Refactor cycle.

## CI/CD

The project pipeline is `.github/workflows/quality-pipeline.yml`. It runs on:

- every `push` (tests after code changes),
- a nightly schedule (`cron: '0 2 * * *'`, 02:00 UTC),
- manual execution through `workflow_dispatch` (used during the defense).

Pipeline stages: build and setup → unit tests → integration tests → (API / UI / BDD tests will be added
when the student test suites are ready) → collect results → reports and dashboard → publish artifacts.

The pipeline prints a summary, uploads all reports and logs as GitHub Actions artifacts, and uploads
failure logs even when tests fail (`if: always()`). The current version runs the original Kimai unit and
integration suites to establish the baseline; student test steps will be added without mixing the two reports.

## Original Kimai baseline (measured 2026-12-14)

The original Kimai test suite was measured on the project pipeline before any student test was added:

| Metric | Value |
|---|---|
| Tests (unit + integration) | 5,753 (4,169 unit + 1,584 integration) |
| Failures / errors | 0 / 0 |
| Skipped | 8 |
| Pass rate | 99.86% |
| Code coverage (statements) | 90.13% (26,544 / 29,451) |
| Execution time | 153 s (20 s unit + 133 s integration); job total 3 min 31 s |
| Environment | PHP 8.2.36, PHPUnit 10.5.67, MySQL 8.4.13, pcov |
| Pipeline run | [#1](https://github.com/yuanzheli0701/kimai/actions/runs/49256016131) |

Details and reproduction commands: [docs/CI_BASELINE.md](docs/CI_BASELINE.md).

## Branches and pull requests

- `main` — stable branch with the tested version of Kimai.
- Feature work happens on feature branches (`feature/<topic>`, `testing/<topic>`, `ci/<topic>`).
- Changes are integrated through Pull Requests; the pipeline must pass before merging.

## Local execution

Requirements: PHP >= 8.2 with the extensions listed in `composer.json`, Composer, MySQL / MariaDB.

```bash
composer install
# configure the test database as described in phpunit.xml.dist
composer tests-unit
composer tests-integration
```

Full test suite:

```bash
composer tests
```

The test database is configured in `phpunit.xml.dist` (`DATABASE_URL`, default
`mysql://kimai2_test:kimai2_test@127.0.0.1:3306/kimai2_test`). In CI, `DATABASE_URL` and
`APP_ENV=test` are provided by the workflow and a MySQL service container is used.

## Team

- Repository owner: `yuanzheli0701`
- Team members: `HongdaoNoah`, `Hiba2004-1956`
- Instructor contact: maurras.togbe@isep.fr

## Upstream documentation

Original Kimai documentation, installation and configuration instructions remain available in the
upstream repository: https://github.com/kimai/kimai and https://www.kimai.org/documentation/.
