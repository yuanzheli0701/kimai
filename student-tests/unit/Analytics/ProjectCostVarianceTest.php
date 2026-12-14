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
}
