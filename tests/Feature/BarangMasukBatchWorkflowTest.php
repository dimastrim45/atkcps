<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class BarangMasukBatchWorkflowTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        Carbon::setTestNow('2026-07-22 10:00:00');
    }

    public function test_approval_creates_exactly_one_batch_and_repeated_approval_does_not_duplicate_stock(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 0, 'expdate' => '2030-01-01']);
        $line = $this->createBarangMasuk($item->id);

        $this->actingAs($user)
            ->put(route('barangmasuk.approve', $line->docnum))
            ->assertRedirect(route('barangmasuks'));

        $batch = StockBatch::first();
        $this->assertNotNull($batch);
        $this->assertSame($line->id, $batch->barang_masuk_id);
        $expectedBatchNumber = 'BM-'.$line->docnum.'-'.str_pad((string) $line->id, 6, '0', STR_PAD_LEFT);
        $this->assertSame($expectedBatchNumber, $batch->batch_no);
        $this->assertSame($expectedBatchNumber, $line->fresh()->batch_no);
        $this->assertSame(8, $batch->remaining_qty);
        $this->assertSame(8, $item->fresh()->qty);
        $this->assertSame('2030-01-01', $item->fresh()->expdate);
        $this->assertDatabaseCount('moving_averages', 1);

        $this->actingAs($user)
            ->put(route('barangmasuk.approve', $line->docnum))
            ->assertSessionHas('error');

        $this->assertDatabaseCount('stock_batches', 1);
        $this->assertDatabaseCount('moving_averages', 1);
        $this->assertSame(8, $item->fresh()->qty);
    }

    public function test_approved_barang_masuk_cannot_be_cancelled_after_partial_consumption(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 0]);
        $line = $this->createBarangMasuk($item->id);

        $this->actingAs($user)->put(route('barangmasuk.approve', $line->docnum));
        $batch = StockBatch::firstOrFail();
        $batch->update(['remaining_qty' => 7]);

        $this->actingAs($user)
            ->put(route('barangmasuk.cancellation', $line->docnum))
            ->assertSessionHas('error');

        $this->assertSame('Approved', $line->fresh()->status);
        $this->assertSame(7, $batch->fresh()->remaining_qty);
        $this->assertSame(8, $item->fresh()->qty);
    }

    public function test_unconsumed_approved_barang_masuk_cancellation_is_safe_and_idempotent(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 0]);
        $line = $this->createBarangMasuk($item->id);

        $this->actingAs($user)->put(route('barangmasuk.approve', $line->docnum));
        $this->actingAs($user)->put(route('barangmasuk.cancellation', $line->docnum));

        $batch = StockBatch::firstOrFail();
        $this->assertSame('Canceled', $line->fresh()->status);
        $this->assertSame(StockBatch::STATUS_CANCELLED, $batch->status);
        $this->assertSame(0, $batch->remaining_qty);
        $this->assertSame(0, $item->fresh()->qty);
        $this->assertEquals(0, $item->fresh()->price);
        $this->assertDatabaseCount('moving_averages', 2);

        $this->actingAs($user)->put(route('barangmasuk.cancellation', $line->docnum));

        $this->assertSame(0, $item->fresh()->qty);
        $this->assertDatabaseCount('moving_averages', 2);
    }

    private function createBarangMasuk(int $itemId): BarangMasuk
    {
        return BarangMasuk::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => 'BM-001',
            'docdate' => '2026-07-22',
            'expdate' => '2026-12-31',
            'qty' => 8,
            'price' => 125,
            'subtotal' => 1000,
            'admin' => 'Admin',
            'po_docnum' => 'PO-001',
            'remarks' => 'Receipt',
            'status' => 'Open',
        ]);
    }
}
