# TDD report: Project Cost Variance (T3)

T3 compares the planned cost and the actual cost of a project and returns the difference in percent.

Formula: `(actual - planned) / planned * 100`

Files:

- `src/Analytics/ProjectCostVariance.php`
- `student-tests/unit/Analytics/ProjectCostVarianceTest.php`
- `phpunit.student.xml`

## Red

Commit `28230465`: the test was written before the class existed.

```php
$variance = new ProjectCostVariance();

self::assertSame(20.0, $variance->calculate(10000.0, 12000.0));
```

Pipeline run [#1 of the branch](https://github.com/yuanzheli0701/kimai/actions/runs/49267462696) failed:

```
1) App\Tests\Student\Analytics\ProjectCostVarianceTest::testCostVarianceIsCalculatedAsPercentage
Error: Class "App\Analytics\ProjectCostVariance" not found

Tests: 1, Assertions: 0, Errors: 1.
```

The student unit step already runs in the quality pipeline, so the failure shows up as a failed run.

## Green

Commit `498d7ab1`: added the class with the smallest code that makes the test pass.

```php
public function calculate(float $plannedCost, float $actualCost): float
{
    return round(($actualCost - $plannedCost) / $plannedCost * 100, 2);
}
```

Pipeline run [#2](https://github.com/yuanzheli0701/kimai/actions/runs/49268269867) passed:

```
OK (1 test, 1 assertion)
```

The dashboard of that run shows 5,754 tests in total: 5,753 from Kimai and 1 from our project.

## Refactor

Commit `f9070ab2`: added the check for a planned cost of zero or less and more tests.

| Planned | Actual | Expected | Case |
|---|---|---|---|
| 10,000 | 12,000 | 20.0 | over budget |
| 10,000 | 8,000 | -20.0 | under budget |
| 10,000 | 10,000 | 0.0 | no difference |
| 3,000 | 3,500 | 16.67 | rounding to two decimals |
| 0 | 12,000 | InvalidArgumentException | planned cost not set |

Pipeline run [#3](https://github.com/yuanzheli0701/kimai/actions/runs/49268888047): 5 tests, 0 failures.

## Data source

For now `calculate()` takes the planned and the actual cost as arguments. To use it with real data, the
planned cost can come from the project budget and the actual cost from the sum of the internal costs of
the project timesheets. Kimai's own budget report uses billable values, so we keep this calculation
separate.

## What is left

- Connect the class to a report or an endpoint, once we know which data source we want to use.
- T1 (budget forecast) and T2 (timesheet anomaly detection) are not implemented yet.
