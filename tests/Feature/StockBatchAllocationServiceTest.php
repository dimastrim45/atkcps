<?php

namespace Tests\Feature;

use App\Exceptions\InsufficientBatchStockException;
use App\Models\StockBatch;
use App\Services\StockBatchAllocationService;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class StockBatchAllocationServiceTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        Carbon::setTestNow('2026-07-22 10:00:00');
    }

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public function test_nearest_expiry_is_consumed_first_across_multiple_batches(): void
    {
        $item = $this->createInventoryItem(['qty' => 100]);
        $user = $this->createInventoryUser();
        $batchA = $this->createBatch($item, ['batch_no' => 'A', 'expiry_date' => '2026-08-01', 'initial_qty' => 30, 'remaining_qty' => 30]);
        $batchB = $this->createBatch($item, ['batch_no' => 'B', 'expiry_date' => '2026-09-15', 'initial_qty' => 50, 'remaining_qty' => 50]);
        $batchC = $this->createBatch($item, ['batch_no' => 'C', 'expiry_date' => '2026-07-25', 'initial_qty' => 20, 'remaining_qty' => 20]);
        $line = $this->createPengeluaranLine($item, $user, ['qty' => 45, 'subtotal' => 4500]);

        app(StockBatchAllocationService::class)->allocate($item, 45, $line);

        $this->assertSame([20, 25], $line->pengeluaranBatchAllocations()->orderBy('id')->pluck('qty')->all());
        $this->assertSame([$batchC->id, $batchA->id], $line->pengeluaranBatchAllocations()->orderBy('id')->pluck('stock_batch_id')->all());
        $this->assertSame(5, $batchA->fresh()->remaining_qty);
        $this->assertSame(50, $batchB->fresh()->remaining_qty);
        $this->assertSame(0, $batchC->fresh()->remaining_qty);
        $this->assertSame(StockBatch::STATUS_DEPLETED, $batchC->fresh()->status);
        $this->assertStringContainsString('C / 2026-07-25 / qty 20', $line->fresh()->allocated_batch_summary);
        $this->assertStringContainsString('A / 2026-08-01 / qty 25', $line->fresh()->allocated_batch_summary);
    }

    public function test_equal_expiry_uses_oldest_receipt_and_null_expiry_is_last(): void
    {
        $item = $this->createInventoryItem(['qty' => 15]);
        $user = $this->createInventoryUser();
        $nonExpiring = $this->createBatch($item, ['expiry_date' => null, 'received_date' => '2026-01-01', 'initial_qty' => 5, 'remaining_qty' => 5]);
        $newer = $this->createBatch($item, ['expiry_date' => '2026-08-01', 'received_date' => '2026-07-10', 'initial_qty' => 5, 'remaining_qty' => 5]);
        $older = $this->createBatch($item, ['expiry_date' => '2026-08-01', 'received_date' => '2026-07-01', 'initial_qty' => 5, 'remaining_qty' => 5]);
        $line = $this->createPengeluaranLine($item, $user, ['qty' => 11, 'subtotal' => 1100]);

        app(StockBatchAllocationService::class)->allocate($item, 11, $line);

        $this->assertSame(
            [$older->id, $newer->id, $nonExpiring->id],
            $line->pengeluaranBatchAllocations()->orderBy('id')->pluck('stock_batch_id')->all()
        );
        $this->assertStringContainsString('Non-expiring', $line->fresh()->allocated_batch_summary);
    }

    public function test_expired_quarantined_and_cancelled_batches_are_excluded(): void
    {
        $item = $this->createInventoryItem(['qty' => 13]);
        $user = $this->createInventoryUser();
        $eligible = $this->createBatch($item, ['initial_qty' => 3, 'remaining_qty' => 3]);
        $expired = $this->createBatch($item, ['expiry_date' => '2026-07-21']);
        $quarantined = $this->createBatch($item, ['status' => StockBatch::STATUS_QUARANTINED]);
        $cancelled = $this->createBatch($item, ['status' => StockBatch::STATUS_CANCELLED]);
        $line = $this->createPengeluaranLine($item, $user, ['qty' => 4, 'subtotal' => 400]);

        try {
            app(StockBatchAllocationService::class)->allocate($item, 4, $line);
            $this->fail('Expected insufficient stock exception.');
        } catch (InsufficientBatchStockException $exception) {
            $this->assertSame(3, $exception->availableQty);
        }

        $this->assertSame(3, $eligible->fresh()->remaining_qty);
        $this->assertSame(10, $expired->fresh()->remaining_qty);
        $this->assertSame(10, $quarantined->fresh()->remaining_qty);
        $this->assertSame(10, $cancelled->fresh()->remaining_qty);
        $this->assertDatabaseCount('pengeluaran_batch_allocations', 0);
    }

    public function test_non_positive_requested_quantity_is_rejected_without_mutating_stock(): void
    {
        $item = $this->createInventoryItem(['qty' => 5]);
        $user = $this->createInventoryUser();
        $batch = $this->createBatch($item, [
            'initial_qty' => 5,
            'remaining_qty' => 5,
        ]);
        $line = $this->createPengeluaranLine($item, $user);

        $this->expectException(\InvalidArgumentException::class);
        $this->expectExceptionMessage('Requested quantity must be at least 1.');

        try {
            app(StockBatchAllocationService::class)->allocate($item, 0, $line);
        } finally {
            $this->assertSame(5, $batch->fresh()->remaining_qty);
            $this->assertDatabaseCount('pengeluaran_batch_allocations', 0);
        }
    }

    public function test_available_quantity_and_synchronization_use_only_available_batches(): void
    {
        $item = $this->createInventoryItem(['qty' => 999]);
        $this->createBatch($item, [
            'expiry_date' => '2026-08-01',
            'initial_qty' => 4,
            'remaining_qty' => 4,
        ]);
        $this->createBatch($item, [
            'expiry_date' => null,
            'initial_qty' => 3,
            'remaining_qty' => 3,
        ]);
        $this->createBatch($item, [
            'expiry_date' => '2026-07-21',
            'initial_qty' => 5,
            'remaining_qty' => 5,
        ]);
        $this->createBatch($item, [
            'status' => StockBatch::STATUS_QUARANTINED,
            'initial_qty' => 6,
            'remaining_qty' => 6,
        ]);
        $service = app(StockBatchAllocationService::class);

        $this->assertSame(7, $service->availableQuantity($item));
        $this->assertSame(7, $service->availableQuantity($item->id));
        $this->assertSame(7, $service->synchronizeItemQuantity($item));
        $this->assertSame(7, $item->fresh()->qty);
    }
}
