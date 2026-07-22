<?php

namespace Tests\Unit\Support;

use App\Support\SortsIndexQueries;
use Illuminate\Http\Request;
use Illuminate\Support\Collection;
use PHPUnit\Framework\TestCase;

class SortsIndexQueriesTest extends TestCase
{
    public function test_collection_sort_supports_nested_fields_and_both_directions(): void
    {
        $rows = collect([
            ['name' => 'Item 10', 'stock' => ['qty' => 10]],
            ['name' => 'Item 2', 'stock' => ['qty' => 2]],
            ['name' => 'Item 1', 'stock' => ['qty' => 1]],
        ]);
        $sorter = $this->sorter();

        $ascending = $sorter->sort(
            $rows,
            Request::create('/', 'GET', ['sort' => 'name', 'direction' => 'asc']),
            ['name' => 'name', 'qty' => 'stock.qty']
        );
        $descending = $sorter->sort(
            $rows,
            Request::create('/', 'GET', ['sort' => 'qty', 'direction' => 'desc']),
            ['name' => 'name', 'qty' => 'stock.qty']
        );

        $this->assertSame(['Item 1', 'Item 2', 'Item 10'], $ascending->pluck('name')->all());
        $this->assertSame([10, 2, 1], $descending->pluck('stock.qty')->all());
    }

    public function test_invalid_column_preserves_order_and_invalid_direction_defaults_to_ascending(): void
    {
        $rows = collect([
            ['name' => 'Zulu'],
            ['name' => 'Alpha'],
        ]);
        $sorter = $this->sorter();

        $invalidColumn = $sorter->sort(
            $rows,
            Request::create('/', 'GET', ['sort' => 'drop-table']),
            ['name' => 'name']
        );
        $invalidDirection = $sorter->sort(
            $rows,
            Request::create('/', 'GET', ['sort' => 'name', 'direction' => 'sideways']),
            ['name' => 'name']
        );

        $this->assertSame(['Zulu', 'Alpha'], $invalidColumn->pluck('name')->all());
        $this->assertSame(['Alpha', 'Zulu'], $invalidDirection->pluck('name')->all());
    }

    private function sorter(): object
    {
        return new class
        {
            use SortsIndexQueries;

            public function sort(Collection $collection, Request $request, array $columns): Collection
            {
                return $this->applyCollectionSort($collection, $request, $columns);
            }
        };
    }
}
