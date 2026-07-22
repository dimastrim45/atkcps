<?php

namespace Tests\Feature;

use App\Models\Selisih;
use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class SelisihBatchWorkflowTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        Carbon::setTestNow('2026-07-22 10:00:00');
    }

    public function test_positive_adjustment_creates_a_batch(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 0]);
        $line = $this->createSelisih($item->id, 6, 'ADJ-IN');

        $this->actingAs($user)->put(route('selisih.approve', $line->docnum));

        $batch = StockBatch::firstOrFail();
        $this->assertSame('stock_adjustment', $batch->source_type);
        $this->assertSame($line->id, $batch->source_id);
        $this->assertSame('ADJ-IN', $batch->batch_no);
        $this->assertSame(6, $batch->remaining_qty);
        $this->assertSame(6, $item->fresh()->qty);
        $this->assertSame('Approved', $line->fresh()->status);
    }

    public function test_negative_adjustment_uses_fefo_without_negative_batch_stock(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 10]);
        $near = $this->createBatch($item, ['expiry_date' => '2026-08-01', 'initial_qty' => 4, 'remaining_qty' => 4]);
        $far = $this->createBatch($item, ['expiry_date' => '2026-09-01', 'initial_qty' => 6, 'remaining_qty' => 6]);
        $line = $this->createSelisih($item->id, -7, null);

        $this->actingAs($user)->put(route('selisih.approve', $line->docnum));

        $this->assertSame(0, $near->fresh()->remaining_qty);
        $this->assertSame(3, $far->fresh()->remaining_qty);
        $this->assertSame(3, $item->fresh()->qty);
        $this->assertSame([$near->id, $far->id], $line->stockBatchMovements()->orderBy('id')->pluck('stock_batch_id')->all());
    }

    public function test_repeated_approval_does_not_duplicate_positive_adjustment_stock(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 0]);
        $line = $this->createSelisih($item->id, 6, 'ADJ-ONCE');

        $this->actingAs($user)->put(route('selisih.approve', $line->docnum));
        $this->actingAs($user)
            ->put(route('selisih.approve', $line->docnum))
            ->assertSessionHas('error');

        $this->assertSame(6, $item->fresh()->qty);
        $this->assertDatabaseCount('stock_batches', 1);
        $this->assertDatabaseCount('stock_batch_movements', 1);
        $this->assertDatabaseCount('moving_averages', 1);
    }

    public function test_insufficient_negative_adjustment_rolls_back_the_complete_document(): void
    {
        $user = $this->createInventoryUser();
        $positiveItem = $this->createInventoryItem(['qty' => 0]);
        $negativeItem = $this->createInventoryItem(['qty' => 1]);
        $originalBatch = $this->createBatch($negativeItem, [
            'initial_qty' => 1,
            'remaining_qty' => 1,
        ]);
        $docnum = 'SEL-ROLLBACK';
        $positiveLine = $this->createSelisih($positiveItem->id, 3, 'ROLLBACK-IN', $docnum);
        $negativeLine = $this->createSelisih($negativeItem->id, -2, null, $docnum);

        $this->actingAs($user)
            ->from(route('selisihs'))
            ->put(route('selisih.approve', $docnum))
            ->assertSessionHasErrors('qty');

        $this->assertSame('Open', $positiveLine->fresh()->status);
        $this->assertSame('Open', $negativeLine->fresh()->status);
        $this->assertSame(0, $positiveItem->fresh()->qty);
        $this->assertSame(1, $negativeItem->fresh()->qty);
        $this->assertSame(1, $originalBatch->fresh()->remaining_qty);
        $this->assertDatabaseCount('stock_batches', 1);
        $this->assertDatabaseCount('stock_batch_movements', 0);
        $this->assertDatabaseCount('moving_averages', 0);
    }

    private function createSelisih(
        int $itemId,
        int $qty,
        ?string $batchNo,
        ?string $docnum = null
    ): Selisih
    {
        return Selisih::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => $docnum ?? 'SEL-'.uniqid(),
            'docdate' => '2026-07-22',
            'qty' => $qty,
            'batch_no' => $batchNo,
            'expiry_date' => $qty > 0 ? '2026-12-31' : null,
            'admin' => 'Admin',
            'remarks' => 'Adjustment',
            'status' => 'Open',
        ]);
    }
}
