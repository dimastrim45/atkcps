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

    private function createSelisih(int $itemId, int $qty, ?string $batchNo): Selisih
    {
        return Selisih::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => 'SEL-'.uniqid(),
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
