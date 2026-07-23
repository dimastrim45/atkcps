<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\MovingAverage;
use App\Models\Plant;
use App\Models\Selisih;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class ReportTableSortingTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_every_report_result_table_supports_validated_clickable_sorting(): void
    {
        $adminPlant = $this->createPlant('ADMIN', 'Admin Branch');
        $aPlant = $this->createPlant('AAA', 'AAA Branch');
        $zPlant = $this->createPlant('ZZZ', 'ZZZ Branch');
        $admin = $this->createInventoryUser([
            'name' => 'Report Admin',
            'plant_id' => $adminPlant->id,
            'license' => 'administrator',
        ]);
        $aRequester = $this->createInventoryUser([
            'name' => 'AAA Requester',
            'plant_id' => $aPlant->id,
        ]);
        $zRequester = $this->createInventoryUser([
            'name' => 'ZZZ Requester',
            'plant_id' => $zPlant->id,
        ]);
        $highItem = $this->createInventoryItem([
            'name' => 'AAA High Stock',
            'qty' => 9,
            'min_qty' => 10,
        ]);
        $lowItem = $this->createInventoryItem([
            'name' => 'ZZZ Low Stock',
            'qty' => 2,
            'min_qty' => 10,
        ]);
        $highBatch = $this->createBatch($highItem, [
            'batch_no' => 'BATCH-HIGH',
            'initial_qty' => 9,
            'remaining_qty' => 9,
        ]);
        $lowBatch = $this->createBatch($lowItem, [
            'batch_no' => 'BATCH-LOW',
            'initial_qty' => 2,
            'remaining_qty' => 2,
        ]);
        $this->createBarangMasuk($highItem->id, 'BM-AAA', 9);
        $this->createBarangMasuk($lowItem->id, 'BM-ZZZ', 2);
        $requestA1 = $this->createPermintaan($highItem, $aRequester, [
            'docnum' => 'REQ-AAA-1',
            'qty' => 9,
            'openqty' => 9,
        ]);
        $requestA2 = $this->createPermintaan($lowItem, $aRequester, [
            'docnum' => 'REQ-AAA-2',
            'qty' => 2,
            'openqty' => 2,
        ]);
        $requestZ = $this->createPermintaan($lowItem, $zRequester, [
            'docnum' => 'REQ-ZZZ',
            'qty' => 1,
            'openqty' => 1,
        ]);
        $this->createPengeluaranLine($highItem, $admin, [
            'permintaan' => $requestA1,
            'docnum' => 'OUT-AAA-1',
            'requester_id' => $aRequester->id,
            'requester_name' => $aRequester->name,
            'qty' => 9,
        ]);
        $this->createPengeluaranLine($lowItem, $admin, [
            'permintaan' => $requestA2,
            'docnum' => 'OUT-AAA-2',
            'requester_id' => $aRequester->id,
            'requester_name' => $aRequester->name,
            'qty' => 2,
        ]);
        $this->createPengeluaranLine($lowItem, $admin, [
            'permintaan' => $requestZ,
            'docnum' => 'OUT-ZZZ',
            'requester_id' => $zRequester->id,
            'requester_name' => $zRequester->name,
            'qty' => 1,
        ]);
        $this->createSelisih($highItem->id, 'SEL-AAA', 9);
        $this->createSelisih($lowItem->id, 'SEL-ZZZ', 2);
        $this->createMovingAverage($highItem->id, 'MOVE-LOW', 100);
        $this->createMovingAverage($highItem->id, 'MOVE-HIGH', 900);

        $dateFilters = ['fromDate' => '2026-07-01', 'toDate' => '2026-07-31'];

        $this->actingAs($admin)
            ->get(route('itemlist-report', ['sort' => 'available_stock', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder([$highItem->name, $lowItem->name])
            ->assertSee('sort=name', false);

        $this->get(route('userlist-report', ['sort' => 'branch', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['ZZZ Branch', 'Admin Branch', 'AAA Branch'])
            ->assertSee('sort=email', false);

        $this->get(route('bm-bydate-report', $dateFilters + ['sort' => 'qty', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder(['BM-ZZZ', 'BM-AAA'])
            ->assertSee('sort=docnum', false);

        $this->get(route('permintaan-bydate-report', $dateFilters + ['sort' => 'qty', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['REQ-AAA-1', 'REQ-AAA-2', 'REQ-ZZZ'])
            ->assertSee('sort=duedate', false);

        $this->get(route('permintaan-byreq-report', $dateFilters + [
            'requester_id' => $aRequester->id,
            'sort' => 'docnum',
            'direction' => 'desc',
        ]))
            ->assertOk()
            ->assertSeeInOrder(['REQ-AAA-2', 'REQ-AAA-1'])
            ->assertSee('sort=openqty', false);

        $this->get(route('pengeluaran-bydate-report', $dateFilters + ['sort' => 'branch', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['OUT-ZZZ', 'OUT-AAA-1'])
            ->assertSee('sort=allocated_batches', false);

        $this->get(route('pengeluaran-byreq-report', $dateFilters + [
            'requester_id' => $aRequester->id,
            'sort' => 'qty',
            'direction' => 'asc',
        ]))
            ->assertOk()
            ->assertSeeInOrder(['OUT-AAA-2', 'OUT-AAA-1'])
            ->assertSee('sort=remarks', false);

        $this->get(route('selisih-bydate-report', $dateFilters + ['sort' => 'qty', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder(['SEL-ZZZ', 'SEL-AAA'])
            ->assertSee('sort=status', false);

        $this->get(route('minimumqty-report', ['sort' => 'available_stock', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder([$highItem->name, $lowItem->name])
            ->assertSee('sort=min_qty', false);

        $this->get(route('movingavg-report', ['sort' => 'total_saldo', 'direction' => 'desc']))
            ->assertOk()
            ->assertSeeInOrder(['MOVE-HIGH', 'MOVE-LOW'])
            ->assertSee('sort=total_in', false);

        $this->get(route('inventoryinwhs-report', ['sort' => 'in_stock', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder([$lowItem->name, $highItem->name])
            ->assertSee('sort=total', false);

        $this->get(route('inventory-batch-report', ['sort' => 'remaining_qty', 'direction' => 'asc']))
            ->assertOk()
            ->assertSeeInOrder([$lowBatch->batch_no, $highBatch->batch_no])
            ->assertSee('sort=batch_value', false);

        $this->get(route('movingavg-byitem-report', [
            'item_id' => $highItem->id,
            'sort' => 'total_saldo',
            'direction' => 'desc',
        ]))
            ->assertOk()
            ->assertSeeInOrder(['MOVE-HIGH', 'MOVE-LOW'])
            ->assertSee('sort=time', false);

        $this->get(route('itemlist-report', [
            'sort' => 'invalid-column',
            'direction' => 'invalid-direction',
        ]))->assertOk();

        $this->get(route('itemlist-report', [
            'sort' => 'name',
            'direction' => 'invalid-direction',
        ]))->assertOk();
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

    private function createBarangMasuk(int $itemId, string $docnum, int $qty): BarangMasuk
    {
        return BarangMasuk::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => $docnum,
            'docdate' => '2026-07-22',
            'expdate' => '2026-12-31',
            'qty' => $qty,
            'price' => 100,
            'subtotal' => $qty * 100,
            'admin' => 'Report Admin',
            'po_docnum' => 'PO-'.$docnum,
            'remarks' => 'Report sorting test',
            'status' => 'Open',
        ]);
    }

    private function createSelisih(int $itemId, string $docnum, int $qty): Selisih
    {
        return Selisih::create([
            'DocId' => 1,
            'item_id' => $itemId,
            'docnum' => $docnum,
            'docdate' => '2026-07-22',
            'qty' => $qty,
            'admin' => 'Report Admin',
            'remarks' => 'Report sorting test',
            'status' => 'Open',
        ]);
    }

    private function createMovingAverage(int $itemId, string $docnum, int $total): MovingAverage
    {
        return MovingAverage::create([
            'itemIn_id' => $itemId,
            'qtyIn' => 1,
            'totalIn' => $total,
            'DocTypeIn' => 'Barang Masuk',
            'DocNumIn' => $docnum,
            'itemSaldo_id' => $itemId,
            'qtySaldo' => 1,
            'totalSaldo' => $total,
            'docdate' => '2026-07-22',
        ]);
    }
}
