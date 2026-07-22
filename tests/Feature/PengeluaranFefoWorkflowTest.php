<?php

namespace Tests\Feature;

use App\Models\Pengeluaran;
use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class PengeluaranFefoWorkflowTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        Carbon::setTestNow('2026-07-22 10:00:00');
    }

    public function test_insufficient_stock_rolls_back_the_complete_document(): void
    {
        $user = $this->createInventoryUser();
        $firstItem = $this->createInventoryItem(['qty' => 5]);
        $secondItem = $this->createInventoryItem(['qty' => 1]);
        $this->createBatch($firstItem, ['initial_qty' => 5, 'remaining_qty' => 5]);
        $this->createBatch($secondItem, ['initial_qty' => 1, 'remaining_qty' => 1]);
        $docnum = 'REQ-ROLLBACK';
        $firstRequest = $this->createPermintaan($firstItem, $user, ['docnum' => $docnum, 'qty' => 2, 'openqty' => 2]);
        $secondRequest = $this->createPermintaan($secondItem, $user, ['docnum' => $docnum, 'qty' => 2, 'openqty' => 2]);

        $this->actingAs($user)
            ->from(route('pengeluaranadd', ['permintaan_docnum' => $docnum]))
            ->post(route('pengeluaranadd.store'), [
                'permintaan_docnum' => $docnum,
                'permintaan_id' => [$firstRequest->id, $secondRequest->id],
                'item_id' => [$firstItem->id, $secondItem->id],
                'qty' => [2, 2],
                'remarks' => 'Issue all or nothing',
            ])
            ->assertSessionHasErrors('qty');

        $this->assertDatabaseCount('pengeluarans', 0);
        $this->assertDatabaseCount('pengeluaran_batch_allocations', 0);
        $this->assertSame(5, $firstItem->fresh()->qty);
        $this->assertSame(1, $secondItem->fresh()->qty);
        $this->assertSame(2, $firstRequest->fresh()->openqty);
        $this->assertSame(2, $secondRequest->fresh()->openqty);
        $this->assertSame(5, StockBatch::where('item_id', $firstItem->id)->value('remaining_qty'));
    }

    public function test_cancellation_restores_exact_batches_and_is_idempotent(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 8]);
        $near = $this->createBatch($item, ['batch_no' => 'NEAR', 'expiry_date' => '2026-08-01', 'initial_qty' => 3, 'remaining_qty' => 3]);
        $far = $this->createBatch($item, ['batch_no' => 'FAR', 'expiry_date' => '2026-09-01', 'initial_qty' => 5, 'remaining_qty' => 5]);
        $permintaan = $this->createPermintaan($item, $user, ['docnum' => 'REQ-CANCEL', 'qty' => 5, 'openqty' => 5]);

        $this->actingAs($user)->post(route('pengeluaranadd.store'), [
            'permintaan_docnum' => $permintaan->docnum,
            'permintaan_id' => [$permintaan->id],
            'item_id' => [$item->id],
            'qty' => [5],
            'remarks' => 'FEFO issue',
        ])->assertRedirect(route('pengeluarans'));

        $line = Pengeluaran::firstOrFail();
        $this->assertSame(0, $near->fresh()->remaining_qty);
        $this->assertSame(StockBatch::STATUS_DEPLETED, $near->fresh()->status);
        $this->assertSame(3, $far->fresh()->remaining_qty);
        $this->assertSame(3, $item->fresh()->qty);
        $this->assertSame(0, $permintaan->fresh()->openqty);
        $this->assertSame('Closed', $permintaan->fresh()->status);

        $this->actingAs($user)->put(route('pengeluaran.cancel', $line->docnum));

        $this->assertSame(3, $near->fresh()->remaining_qty);
        $this->assertSame(StockBatch::STATUS_ACTIVE, $near->fresh()->status);
        $this->assertSame(5, $far->fresh()->remaining_qty);
        $this->assertSame(8, $item->fresh()->qty);
        $this->assertSame(5, $permintaan->fresh()->openqty);
        $this->assertSame('Open', $permintaan->fresh()->status);
        $this->assertSame('Canceled', $line->fresh()->status);

        $this->actingAs($user)->put(route('pengeluaran.cancel', $line->docnum));

        $this->assertSame(3, $near->fresh()->remaining_qty);
        $this->assertSame(5, $far->fresh()->remaining_qty);
        $this->assertSame(8, $item->fresh()->qty);
        $this->assertDatabaseCount('pengeluaran_batch_allocations', 2);
        $this->assertSame(1, \App\Models\MovingAverage::where('DocTypeIn', 'Barang Keluar Cancellation')->count());
    }
}
