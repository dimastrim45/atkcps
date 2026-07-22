<?php

namespace App\Support;

use Closure;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Http\Request;
use Illuminate\Support\Collection;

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

    protected function applyCollectionSort(
        Collection $collection,
        Request $request,
        array $columns
    ): Collection {
        $column = (string) $request->query('sort', '');

        if (! array_key_exists($column, $columns)) {
            return $collection;
        }

        $direction = strtolower((string) $request->query('direction', 'asc'));
        $direction = in_array($direction, ['asc', 'desc'], true) ? $direction : 'asc';
        $sort = $columns[$column];
        $callback = $sort instanceof Closure
            ? $sort
            : fn ($row) => data_get($row, $sort);
        $options = SORT_NATURAL | SORT_FLAG_CASE;

        return ($direction === 'desc'
            ? $collection->sortByDesc($callback, $options)
            : $collection->sortBy($callback, $options))
            ->values();
    }
}
