<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class StockBatchPaginationTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_user_can_select_how_many_stock_batches_are_shown_per_page(): void
    {
        $administrator = $this->createInventoryUser();
        $item = $this->createInventoryItem();

        foreach (range(1, 35) as $index) {
            $this->createBatch($item, [
                'batch_no' => 'PAGE-'.str_pad((string) $index, 3, '0', STR_PAD_LEFT),
            ]);
        }

        $this->actingAs($administrator)
            ->get(route('stock-batches.index', [
                'per_page' => 10,
                'sort' => 'batch_no',
                'direction' => 'asc',
            ]))
            ->assertOk()
            ->assertViewHas('batches', function ($batches): bool {
                return $batches->perPage() === 10
                    && $batches->count() === 10
                    && $batches->total() === 35;
            })
            ->assertSee('id="stockBatchesPerPage"', false)
            ->assertSee('<option value="10" selected>', false)
            ->assertSee('Showing 1–10 of 35')
            ->assertSee('per_page=10', false)
            ->assertSeeInOrder(['PAGE-001', 'PAGE-010']);
    }

    public function test_invalid_stock_batch_page_size_falls_back_to_thirty(): void
    {
        $administrator = $this->createInventoryUser();
        $item = $this->createInventoryItem();

        foreach (range(1, 35) as $index) {
            $this->createBatch($item, [
                'batch_no' => 'FALLBACK-'.str_pad((string) $index, 3, '0', STR_PAD_LEFT),
            ]);
        }

        $this->actingAs($administrator)
            ->get(route('stock-batches.index', ['per_page' => 10000]))
            ->assertOk()
            ->assertViewHas('batches', function ($batches): bool {
                return $batches->perPage() === 30
                    && $batches->count() === 30
                    && $batches->total() === 35;
            })
            ->assertSee('<option value="30" selected>', false);
    }
}
