<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\PengeluaranBatchAllocation;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class InventoryRelationshipsTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_inventory_document_batch_and_allocation_relationships_are_connected(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem();
        $barangMasuk = BarangMasuk::create([
            'DocId' => 1,
            'item_id' => $item->id,
            'docnum' => 'BM-RELATION',
            'docdate' => '2026-07-22',
            'expdate' => '2026-12-31',
            'qty' => 10,
            'price' => 100,
            'subtotal' => 1000,
            'admin' => $user->name,
            'po_docnum' => 'PO-RELATION',
            'remarks' => 'Relationship test',
            'status' => 'Approved',
        ]);
        $batch = $this->createBatch($item, [
            'barang_masuk_id' => $barangMasuk->id,
            'source_type' => 'barang_masuk',
            'source_id' => $barangMasuk->id,
            'batch_no' => 'RELATION-BATCH',
        ]);
        $permintaan = $this->createPermintaan($item, $user);
        $pengeluaran = $this->createPengeluaranLine($item, $user, [
            'permintaan' => $permintaan,
        ]);
        $allocation = PengeluaranBatchAllocation::create([
            'pengeluaran_id' => $pengeluaran->id,
            'stock_batch_id' => $batch->id,
            'qty' => 1,
            'unit_cost' => 100,
        ]);

        $this->assertTrue($item->barangMasuks->contains($barangMasuk));
        $this->assertTrue($item->permintaans->contains($permintaan));
        $this->assertTrue($item->pengeluarans->contains($pengeluaran));
        $this->assertTrue($item->stockBatches->contains($batch));
        $this->assertTrue($barangMasuk->stockBatch->is($batch));
        $this->assertTrue($batch->item->is($item));
        $this->assertTrue($batch->barangMasuk->is($barangMasuk));
        $this->assertTrue($batch->pengeluaranBatchAllocations->contains($allocation));
        $this->assertTrue($pengeluaran->pengeluaranBatchAllocations->contains($allocation));
        $this->assertTrue($allocation->pengeluaran->is($pengeluaran));
        $this->assertTrue($allocation->stockBatch->is($batch));
    }
}
