<?php

namespace Tests\Feature;

use App\Exports\InventoryBatchReportExport;
use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Maatwebsite\Excel\Facades\Excel;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class InventoryBatchReportTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_inventory_batch_pdf_shows_printed_date_above_the_report_title(): void
    {
        $html = view('it_admin.report-inventory-batch-pdf', [
            'inventoryBatches' => [],
            'printedAt' => Carbon::parse('2026-07-23 10:15:00', 'Asia/Jakarta'),
        ])->render();

        $this->assertStringContainsString('Printed Date: 23-07-2026', $html);
        $this->assertLessThan(
            strpos($html, 'Inventory Batch Report'),
            strpos($html, 'Printed Date: 23-07-2026')
        );
    }

    public function test_report_only_shows_batches_with_remaining_warehouse_quantity(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 7]);
        $active = $this->createBatch($item, [
            'batch_no' => 'ACTIVE-BATCH',
            'initial_qty' => 5,
            'remaining_qty' => 5,
        ]);
        $quarantined = $this->createBatch($item, [
            'batch_no' => 'QUARANTINED-BATCH',
            'initial_qty' => 2,
            'remaining_qty' => 2,
            'status' => StockBatch::STATUS_QUARANTINED,
        ]);
        $this->createBatch($item, [
            'batch_no' => 'EMPTY-BATCH',
            'initial_qty' => 3,
            'remaining_qty' => 0,
            'status' => StockBatch::STATUS_DEPLETED,
        ]);

        $response = $this->actingAs($user)->get(route('inventory-batch-report'));

        $response
            ->assertOk()
            ->assertSee($active->batch_no)
            ->assertSee($quarantined->batch_no)
            ->assertDontSee('EMPTY-BATCH')
            ->assertSee(route('inventory-batch-report.print-pdf'), false)
            ->assertSee(route('inventory-batch-report.export-excel'), false);

        $this->actingAs($user)
            ->get(route('inventory-batch-report.print-pdf'))
            ->assertOk()
            ->assertHeader('content-type', 'application/pdf');
    }

    public function test_inventory_batch_can_be_exported_to_excel(): void
    {
        $user = $this->createInventoryUser();
        $item = $this->createInventoryItem(['qty' => 4]);
        $this->createBatch($item, [
            'batch_no' => 'EXCEL-BATCH',
            'initial_qty' => 4,
            'remaining_qty' => 4,
            'unit_cost' => 125.50,
        ]);

        Excel::fake();

        $this->actingAs($user)
            ->get(route('inventory-batch-report.export-excel'))
            ->assertOk();

        Excel::assertDownloaded('InventoryBatch.xlsx', function (InventoryBatchReportExport $export) {
            $row = $export->collection()->first();

            return $export->headings()[3] === 'Batch Number'
                && $row[3] === 'EXCEL-BATCH'
                && $row[8] === 4
                && $row[10] === 502.0;
        });
    }
}
