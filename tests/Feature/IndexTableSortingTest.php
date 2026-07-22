<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\Plant;
use App\Models\Selisih;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class IndexTableSortingTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_all_index_tables_support_clickable_server_side_sorting(): void
    {
        $adminPlant = $this->createPlant('ADMIN', 'Admin Branch');
        $admin = $this->createInventoryUser([
            'name' => 'Sorting Admin',
            'plant_id' => $adminPlant->id,
            'license' => 'administrator',
        ]);
        $aPlant = $this->createPlant('AAA', 'AAA Branch');
        $zPlant = $this->createPlant('ZZZ', 'ZZZ Branch');
        $aRequester = $this->createInventoryUser(['name' => 'AAA Requester', 'plant_id' => $aPlant->id]);
        $zRequester = $this->createInventoryUser(['name' => 'ZZZ Requester', 'plant_id' => $zPlant->id]);
        $highStockItem = $this->createInventoryItem(['name' => 'AAA High Stock', 'qty' => 9]);
        $lowStockItem = $this->createInventoryItem(['name' => 'ZZZ Low Stock', 'qty' => 2]);
        $highBatch = $this->createBatch($highStockItem, [
            'batch_no' => 'BATCH-HIGH',
            'initial_qty' => 9,
            'remaining_qty' => 9,
        ]);
        $lowBatch = $this->createBatch($lowStockItem, [
            'batch_no' => 'BATCH-LOW',
            'initial_qty' => 2,
            'remaining_qty' => 2,
        ]);

        $this->createBarangMasuk($highStockItem->id, 'BM-AAA');
        $this->createBarangMasuk($lowStockItem->id, 'BM-ZZZ');
        $aRequest = $this->createPermintaan($highStockItem, $aRequester, ['docnum' => 'REQ-AAA']);
        $zRequest = $this->createPermintaan($lowStockItem, $zRequester, ['docnum' => 'REQ-ZZZ']);
        $this->createPengeluaranLine($highStockItem, $admin, [
            'permintaan' => $aRequest,
            'docnum' => 'OUT-AAA',
            'requester_id' => $aRequester->id,
            'requester_name' => $aRequester->name,
        ]);
        $this->createPengeluaranLine($lowStockItem, $admin, [
            'permintaan' => $zRequest,
            'docnum' => 'OUT-ZZZ',
            'requester_id' => $zRequester->id,
            'requester_name' => $zRequester->name,
        ]);
        $this->createSelisih($highStockItem->id, 'SEL-AAA');
        $this->createSelisih($lowStockItem->id, 'SEL-ZZZ');

        $this->actingAs($admin)
            ->get(route('items', ['sort' => 'available_stock', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder([$highStockItem->name, $lowStockItem->name])
            ->assertSee('sort=name', false);

        $this->get(route('barangmasuks', ['sort' => 'docnum', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder(['BM-AAA', 'BM-ZZZ']);

        $this->get(route('permintaans', ['sort' => 'branch', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['ZZZ Branch', 'AAA Branch']);

        $this->get(route('pengeluarans', ['sort' => 'branch', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder(['AAA Branch', 'ZZZ Branch']);

        $this->get(route('selisihs', ['sort' => 'docnum', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['SEL-ZZZ', 'SEL-AAA']);

        $this->get(route('stock-batches.index', ['sort' => 'remaining_qty', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder([$lowBatch->batch_no, $highBatch->batch_no]);

        $this->get(route('items', ['sort' => 'invalid-column', 'direction' => 'invalid-direction']))
            ->assertOk();
    }

    private function createPlant(string $code, string $name): Plant
    {
        return Plant::create([
            'code' => $code,
            'name' => $name,
            'city' => 'Test City',
            'province' => 'Test Province',
            'address' => 'Test Address',
        ]);
    }

    private function createBarangMasuk(int $itemId, string $docnum): BarangMasuk
    {
        return BarangMasuk::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => $docnum,
            'docdate' => '2026-07-22',
            'expdate' => '2026-12-31',
            'qty' => 1,
            'price' => 100,
            'subtotal' => 100,
            'admin' => 'Sorting Admin',
            'po_docnum' => 'PO-'.$docnum,
            'remarks' => 'Sorting test',
            'status' => 'Open',
        ]);
    }

    private function createSelisih(int $itemId, string $docnum): Selisih
    {
        return Selisih::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => $docnum,
            'docdate' => '2026-07-22',
            'qty' => 1,
            'admin' => 'Sorting Admin',
            'remarks' => 'Sorting test',
            'status' => 'Open',
        ]);
    }
}
