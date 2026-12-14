<?php

/*
 * This file is part of the Kimai time-tracking app.
 *
 * For the full copyright and license information, please view the LICENSE
 * file that was distributed with this source code.
 */

namespace App\Analytics;

final class ProjectCostVariance
{
    public function calculate(float $plannedCost, float $actualCost): float
    {
        if ($plannedCost <= 0.0) {
            throw new \InvalidArgumentException('Planned cost must be greater than zero.');
        }

        return round(($actualCost - $plannedCost) / $plannedCost * 100, 2);
    }
}
