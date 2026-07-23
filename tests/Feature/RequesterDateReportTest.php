<?php

namespace Tests\Feature;

use App\Exports\PengeluaranByReqReportExport;
use App\Exports\PermintaanByReqReportExport;
use App\Models\Plant;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Maatwebsite\Excel\Facades\Excel;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class RequesterDateReportTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_report_menu_has_date_range_and_user_fields_for_both_requester_reports(): void
    {
        $admin = $this->createInventoryUser();

        $this->actingAs($admin)
            ->get(route('reports'))
            ->assertOk()
            ->assertSee('id="permintaanRequesterFromDate"', false)
            ->assertSee('id="permintaanRequesterToDate"', false)
            ->assertSee('id="permintaanRequesterUser"', false)
            ->assertSee('id="pengeluaranRequesterFromDate"', false)
            ->assertSee('id="pengeluaranRequesterToDate"', false)
            ->assertSee('id="pengeluaranRequesterUser"', false);
    }

    public function test_requester_reports_filter_by_inclusive_date_range_and_selected_user(): void
    {
        [$admin, $requester, $otherRequester, $item] = $this->createReportFixtures();

        $includedRequest = $this->createPermintaan($item, $requester, [
            'docnum' => 'REQ-IN-RANGE',
            'docdate' => '2026-07-10',
        ]);
        $outsideRequest = $this->createPermintaan($item, $requester, [
            'docnum' => 'REQ-OUTSIDE-RANGE',
            'docdate' => '2026-06-30',
        ]);
        $otherRequest = $this->createPermintaan($item, $otherRequester, [
            'docnum' => 'REQ-OTHER-USER',
            'docdate' => '2026-07-10',
        ]);

        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $includedRequest,
            'docnum' => 'OUT-IN-RANGE',
            'docdate' => '2026-07-31',
            'requester_id' => $requester->id,
            'requester_name' => $requester->name,
        ]);
        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $outsideRequest,
            'docnum' => 'OUT-OUTSIDE-RANGE',
            'docdate' => '2026-08-01',
            'requester_id' => $requester->id,
            'requester_name' => $requester->name,
        ]);
        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $otherRequest,
            'docnum' => 'OUT-OTHER-USER',
            'docdate' => '2026-07-10',
            'requester_id' => $otherRequester->id,
            'requester_name' => $otherRequester->name,
        ]);

        $filters = [
            'fromDate' => '2026-07-01',
            'toDate' => '2026-07-31',
            'requester_id' => $requester->id,
        ];

        $this->actingAs($admin)
            ->get(route('permintaan-byreq-report', $filters))
            ->assertOk()
            ->assertSee('REQ-IN-RANGE')
            ->assertDontSee('REQ-OUTSIDE-RANGE')
            ->assertDontSee('REQ-OTHER-USER')
            ->assertSee('name="fromDate" value="2026-07-01"', false)
            ->assertSee('name="toDate" value="2026-07-31"', false);

        $this->get(route('pengeluaran-byreq-report', $filters))
            ->assertOk()
            ->assertSee('OUT-IN-RANGE')
            ->assertDontSee('OUT-OUTSIDE-RANGE')
            ->assertDontSee('OUT-OTHER-USER')
            ->assertSee('name="fromDate" value="2026-07-01"', false)
            ->assertSee('name="toDate" value="2026-07-31"', false);
    }

    public function test_requester_report_prints_and_exports_use_the_same_filters(): void
    {
        [$admin, $requester, $otherRequester, $item] = $this->createReportFixtures();

        $includedRequest = $this->createPermintaan($item, $requester, [
            'docnum' => 'REQ-EXPORT-IN',
            'docdate' => '2026-07-01',
        ]);
        $outsideRequest = $this->createPermintaan($item, $requester, [
            'docnum' => 'REQ-EXPORT-OUT',
            'docdate' => '2026-06-30',
        ]);
        $otherRequest = $this->createPermintaan($item, $otherRequester, [
            'docnum' => 'REQ-EXPORT-OTHER',
            'docdate' => '2026-07-01',
        ]);

        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $includedRequest,
            'docnum' => 'OUT-EXPORT-IN',
            'docdate' => '2026-07-31',
            'requester_id' => $requester->id,
            'requester_name' => $requester->name,
        ]);
        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $outsideRequest,
            'docnum' => 'OUT-EXPORT-OUT',
            'docdate' => '2026-08-01',
            'requester_id' => $requester->id,
            'requester_name' => $requester->name,
        ]);
        $this->createPengeluaranLine($item, $admin, [
            'permintaan' => $otherRequest,
            'docnum' => 'OUT-EXPORT-OTHER',
            'docdate' => '2026-07-31',
            'requester_id' => $otherRequester->id,
            'requester_name' => $otherRequester->name,
        ]);

        $filters = [
            'fromDate' => '2026-07-01',
            'toDate' => '2026-07-31',
            'requester_id' => $requester->id,
        ];

        $this->actingAs($admin)
            ->get(route('permintaan-byreq-report.print-pdf', $filters))
            ->assertOk()
            ->assertHeader('content-type', 'application/pdf');

        $this->get(route('pengeluaran-byreq-report.print-pdf', $filters))
            ->assertOk()
            ->assertHeader('content-type', 'application/pdf');

        Excel::fake();

        $this->get(route('permintaan-byreq-report.export-excel', $filters))->assertOk();
        Excel::assertDownloaded('PermintaanByReqReport.xlsx', function (PermintaanByReqReportExport $export) {
            return $export->collection()->pluck(0)->all() === ['REQ-EXPORT-IN'];
        });

        $this->get(route('pengeluaran-byreq-report.export-excel', $filters))->assertOk();
        Excel::assertDownloaded('PengeluaranByReqReport.xlsx', function (PengeluaranByReqReportExport $export) {
            return $export->collection()->pluck(0)->all() === ['OUT-EXPORT-IN'];
        });
    }

    public function test_requester_reports_require_a_valid_date_range_and_user(): void
    {
        $admin = $this->createInventoryUser();

        $this->actingAs($admin)
            ->from(route('reports'))
            ->get(route('permintaan-byreq-report'))
            ->assertRedirect(route('reports'))
            ->assertSessionHasErrors(['fromDate', 'toDate', 'requester_id']);

        $this->from(route('reports'))
            ->get(route('pengeluaran-byreq-report', [
                'fromDate' => '2026-07-31',
                'toDate' => '2026-07-01',
                'requester_id' => $admin->id,
            ]))
            ->assertRedirect(route('reports'))
            ->assertSessionHasErrors(['toDate']);
    }

    private function createReportFixtures(): array
    {
        $plant = Plant::create([
            'code' => 'RPT',
            'name' => 'Report Branch',
            'city' => 'Jakarta',
            'province' => 'DKI Jakarta',
            'address' => 'Test Address',
        ]);
        $admin = $this->createInventoryUser([
            'name' => 'Report Admin',
            'plant_id' => $plant->id,
        ]);
        $requester = $this->createInventoryUser([
            'name' => 'Selected Requester',
            'plant_id' => $plant->id,
        ]);
        $otherRequester = $this->createInventoryUser([
            'name' => 'Other Requester',
            'plant_id' => $plant->id,
        ]);
        $item = $this->createInventoryItem(['name' => 'Requester Report Item']);

        return [$admin, $requester, $otherRequester, $item];
    }
}
