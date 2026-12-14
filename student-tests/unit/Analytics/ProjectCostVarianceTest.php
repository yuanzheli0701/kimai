<?php

/*
 * This file is part of the Kimai time-tracking app.
 *
 * For the full copyright and license information, please view the LICENSE
 * file that was distributed with this source code.
 */

namespace App\Tests\Student\Analytics;

use App\Analytics\ProjectCostVariance;
use PHPUnit\Framework\TestCase;

final class ProjectCostVarianceTest extends TestCase
{
    public function testCostVarianceIsCalculatedAsPercentage(): void
    {
        $variance = new ProjectCostVariance();

        self::assertSame(20.0, $variance->calculate(10000.0, 12000.0));
    }

    public function testCostVarianceIsNegativeWhenActualIsLower(): void
    {
        $variance = new ProjectCostVariance();

        self::assertSame(-20.0, $variance->calculate(10000.0, 8000.0));
    }

    public function testCostVarianceIsZeroWhenCostsAreEqual(): void
    {
        $variance = new ProjectCostVariance();

        self::assertSame(0.0, $variance->calculate(10000.0, 10000.0));
    }

    public function testCostVarianceIsRoundedToTwoDecimals(): void
    {
        $variance = new ProjectCostVariance();

        self::assertSame(16.67, $variance->calculate(3000.0, 3500.0));
    }

    public function testZeroPlannedCostIsRejected(): void
    {
        $variance = new ProjectCostVariance();

        $this->expectException(\InvalidArgumentException::class);

        $variance->calculate(0.0, 12000.0);
    }
}
