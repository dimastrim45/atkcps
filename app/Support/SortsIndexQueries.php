<?php

namespace App\Support;

use Closure;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Http\Request;

trait SortsIndexQueries
{
    protected function applyIndexSort(
        Builder $query,
        Request $request,
        array $columns,
        string $defaultColumn = 'id',
        string $defaultDirection = 'asc'
    ): Builder {
        $column = $request->query('sort', $defaultColumn);
        $column = array_key_exists($column, $columns) ? $column : $defaultColumn;
        $direction = strtolower((string) $request->query('direction', $defaultDirection));
        $direction = in_array($direction, ['asc', 'desc'], true) ? $direction : $defaultDirection;
        $sort = $columns[$column];

        if ($sort instanceof Closure) {
            $sort($query, $direction);

            return $query;
        }

        return $query->orderBy($sort, $direction);
    }
}
