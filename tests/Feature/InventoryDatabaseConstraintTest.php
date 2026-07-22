<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\PengeluaranBatchAllocation;
use App\Models\StockBatchMovement;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class InventoryDatabaseConstraintTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_one_barang_masuk_line_cannot_create_multiple_stock_batches(): void
    {
        $item = $this->createInventoryItem();
        $barangMasuk = $this->createBarangMasuk($item->id);
        $this->createBatch($item, [
            'barang_masuk_id' => $barangMasuk->id,
            'source_type' => 'barang_masuk',
            'source_id' => $barangMasuk->id,
        ]);

        try {
            $this->createBatch($item, [
                'barang_masuk_id' => $barangMasuk->id,
                'source_type' => 'return',
                'source_id' => 999,
            ]);
            $this->fail('Expected the Barang Masuk batch uniqueness constraint to fail.');
        } catch (QueryException) {
            $this->assertDatabaseCount('stock_batches', 1);
        }
    }

    public function test_pengeluaran_line_cannot_allocate_the_same_batch_twice(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem();
        $batch = $this->createBatch($item);
        $pengeluaran = $this->createPengeluaranLine($item, $user);
        $values = [
            'pengeluaran_id' => $pengeluaran->id,
            'stock_batch_id' => $batch->id,
            'qty' => 1,
            'unit_cost' => 100,
        ];
        PengeluaranBatchAllocation::create($values);

        try {
            PengeluaranBatchAllocation::create($values);
            $this->fail('Expected the allocation uniqueness constraint to fail.');
        } catch (QueryException) {
            $this->assertDatabaseCount('pengeluaran_batch_allocations', 1);
        }
    }

    public function test_adjustment_cannot_record_the_same_batch_movement_twice(): void
    {
        $item = $this->createInventoryItem();
        $batch = $this->createBatch($item);
        $values = [
            'item_id' => $item->id,
            'stock_batch_id' => $batch->id,
            'source_type' => 'stock_adjustment',
            'source_id' => 77,
            'movement_type' => 'out',
            'qty' => 1,
            'unit_cost' => 100,
        ];
        StockBatchMovement::create($values);

        try {
            StockBatchMovement::create($values);
            $this->fail('Expected the stock movement uniqueness constraint to fail.');
        } catch (QueryException) {
            $this->assertDatabaseCount('stock_batch_movements', 1);
        }
    }

    private function createBarangMasuk(int $itemId): BarangMasuk
    {
        return BarangMasuk::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => 'BM-CONSTRAINT',
            'docdate' => '2026-07-22',
            'expdate' => '2026-12-31',
            'qty' => 10,
            'price' => 100,
            'subtotal' => 1000,
            'admin' => 'Admin',
            'po_docnum' => 'PO-CONSTRAINT',
            'remarks' => 'Constraint test',
            'status' => 'Approved',
        ]);
    }
}
