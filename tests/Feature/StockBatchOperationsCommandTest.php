<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class StockBatchOperationsCommandTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_reconciliation_reports_and_can_fix_cached_quantity_mismatches(): void
    {
        $item = $this->createInventoryItem(['qty' => 10]);
        $this->createBatch($item, ['initial_qty' => 8, 'remaining_qty' => 8]);

        $this->artisan('stock:reconcile')
            ->expectsOutputToContain('mismatch(es) found')
            ->assertFailed();
        $this->assertSame(10, $item->fresh()->qty);

        $this->artisan('stock:reconcile', ['--fix' => true])
            ->expectsOutputToContain('mismatch(es) corrected')
            ->assertSuccessful();
        $this->assertSame(8, $item->fresh()->qty);
    }

    public function test_opening_import_is_a_dry_run_until_commit_is_requested(): void
    {
        $item = $this->createInventoryItem(['qty' => 5]);
        $path = tempnam(sys_get_temp_dir(), 'opening-stock-');
        file_put_contents($path, implode("\n", [
            'item_id,batch_no,received_date,expiry_date,quantity,unit_cost',
            "{$item->id},OPEN-A,2026-07-01,2026-12-31,3,100.00",
            "{$item->id},OPEN-B,2026-07-02,,2,100.00",
        ]));

        try {
            $this->artisan('stock:import-opening', ['file' => $path])
                ->expectsOutputToContain('Dry run only')
                ->assertSuccessful();
            $this->assertDatabaseCount('stock_batches', 0);

            $this->artisan('stock:import-opening', ['file' => $path, '--commit' => true])
                ->expectsOutputToContain('Opening StockBatch records created')
                ->assertSuccessful();
            $this->assertDatabaseCount('stock_batches', 2);
            $this->assertSame(5, (int) \App\Models\StockBatch::sum('remaining_qty'));
        } finally {
            @unlink($path);
        }
    }

    public function test_opening_import_rejects_a_snapshot_that_does_not_match_cached_item_quantity(): void
    {
        $item = $this->createInventoryItem(['qty' => 5]);
        $path = tempnam(sys_get_temp_dir(), 'opening-stock-mismatch-');
        file_put_contents($path, implode("\n", [
            'item_id,batch_no,received_date,expiry_date,quantity,unit_cost',
            "{$item->id},OPEN-MISMATCH,2026-07-01,2026-12-31,4,100.00",
        ]));

        try {
            $this->artisan('stock:import-opening', ['file' => $path, '--commit' => true])
                ->expectsOutputToContain('does not match items.qty')
                ->assertFailed();

            $this->assertDatabaseCount('stock_batches', 0);
        } finally {
            @unlink($path);
        }
    }

    public function test_opening_import_rejects_items_that_already_have_batches(): void
    {
        $item = $this->createInventoryItem(['qty' => 5]);
        $this->createBatch($item, ['initial_qty' => 5, 'remaining_qty' => 5]);
        $path = tempnam(sys_get_temp_dir(), 'opening-stock-duplicate-');
        file_put_contents($path, implode("\n", [
            'item_id,batch_no,received_date,expiry_date,quantity,unit_cost',
            "{$item->id},OPEN-DUPLICATE,2026-07-01,2026-12-31,5,100.00",
        ]));

        try {
            $this->artisan('stock:import-opening', ['file' => $path, '--commit' => true])
                ->expectsOutputToContain('already has StockBatch records')
                ->assertFailed();

            $this->assertDatabaseCount('stock_batches', 1);
        } finally {
            @unlink($path);
        }
    }
}
