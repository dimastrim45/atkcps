<?php

namespace Tests\Feature;

use App\Exports\InventoryInWhsReportExport;
use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\StockBatch;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Maatwebsite\Excel\Facades\Excel;
use PhpOffice\PhpSpreadsheet\Shared\Date;
use Tests\TestCase;

class InventoryInWhsReportTest extends TestCase
{
    use RefreshDatabase;

    public function test_inventory_pdf_shows_the_printed_date_on_the_first_page_header(): void
    {
        $html = view('it_admin.report-inventoryinwhs-pdf', [
            'inventoryData' => [],
            'printedAt' => Carbon::parse('2026-07-22 14:30:00', 'Asia/Jakarta'),
        ])->render();

        $this->assertStringContainsString('Printed Date: 22-07-2026', $html);
        $this->assertLessThan(
            strpos($html, 'Inventory In Warehouse Report'),
            strpos($html, 'Printed Date: 22-07-2026')
        );
    }

    public function test_inventory_report_displays_batch_summary_and_uses_its_own_output_routes(): void
    {
        $user = User::factory()->create();
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1250.50,
            'expdate' => '2026-08-31',
            'qty' => 10,
            'status' => 'active',
        ]);
        StockBatch::create([
            'item_id' => $item->id,
            'source_type' => 'opening_balance',
            'batch_no' => 'OPEN-A',
            'received_date' => '2026-07-01',
            'expiry_date' => '2026-08-31',
            'initial_qty' => 10,
            'remaining_qty' => 10,
            'unit_cost' => 1250.50,
            'status' => StockBatch::STATUS_ACTIVE,
        ]);

        $response = $this
            ->actingAs($user)
            ->get(route('inventoryinwhs-report'));

        $response
            ->assertOk()
            ->assertSeeInOrder(['UoM', 'Nearest Active Expiry', 'Active Batches', 'In Stock'])
            ->assertSee('2026-08-31')
            ->assertSee(route('inventoryinwhs-report.print-pdf'), false)
            ->assertSee(route('inventoryinwhs-report.export-excel'), false);

        $this->get(route('inventoryinwhs-report.print-pdf'))
            ->assertOk()
            ->assertHeader('content-type', 'application/pdf');
    }

    public function test_inventory_excel_export_contains_batch_expiry_summary(): void
    {
        $user = User::factory()->create();
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1250.50,
            'expdate' => '2026-08-31',
            'qty' => 10,
            'status' => 'active',
        ]);
        StockBatch::create([
            'item_id' => $item->id,
            'source_type' => 'opening_balance',
            'batch_no' => 'OPEN-A',
            'received_date' => '2026-07-01',
            'expiry_date' => '2026-08-31',
            'initial_qty' => 10,
            'remaining_qty' => 10,
            'unit_cost' => 1250.50,
            'status' => StockBatch::STATUS_ACTIVE,
        ]);

        Excel::fake();

        $this->actingAs($user)
            ->get(route('inventoryinwhs-report.export-excel'))
            ->assertOk();

        Excel::assertDownloaded(
            'InventoryInWarehouse.xlsx',
            function (InventoryInWhsReportExport $export) {
                $rows = $export->collection();

                return $export->headings()[2] === 'Nearest Active Expiry'
                    && $export->headings()[3] === 'Active Batches'
                    && Date::excelToDateTimeObject($rows->first()[2])->format('Y-m-d') === '2026-08-31'
                    && $rows->first()[3] === 1
                    && $rows->first()[5] === 0;
            }
        );
    }
}
