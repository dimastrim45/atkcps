<?php

namespace Tests\Feature;

use App\Models\StockBatch;
use Carbon\Carbon;
use Carbon\CarbonImmutable;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class DashboardInventoryAlertsTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        CarbonImmutable::setTestNow();

        parent::tearDown();
    }

    public function test_dashboard_shows_upcoming_batch_expiry_and_below_minimum_stock_tables(): void
    {
        $testNow = Carbon::parse('2026-07-22 09:00:00', 'Asia/Jakarta');
        Carbon::setTestNow($testNow);
        CarbonImmutable::setTestNow($testNow);

        $user = $this->createInventoryUser();
        $lowItem = $this->createInventoryItem([
            'name' => 'Low Stock Item',
            'min_qty' => 5,
            'qty' => 999,
        ]);
        $enoughItem = $this->createInventoryItem([
            'name' => 'Enough Stock Item',
            'min_qty' => 4,
            'qty' => 0,
        ]);
        $otherItem = $this->createInventoryItem([
            'name' => 'Other Item',
            'min_qty' => 0,
        ]);

        $this->createBatch($lowItem, [
            'batch_no' => 'EXPIRING-10',
            'expiry_date' => '2026-08-01',
            'initial_qty' => 2,
            'remaining_qty' => 2,
        ]);
        $this->createBatch($lowItem, [
            'batch_no' => 'EXPIRING-30',
            'expiry_date' => '2026-08-21',
            'initial_qty' => 1,
            'remaining_qty' => 1,
        ]);
        $this->createBatch($enoughItem, [
            'batch_no' => 'OUTSIDE-31',
            'expiry_date' => '2026-08-22',
            'initial_qty' => 4,
            'remaining_qty' => 4,
        ]);
        $this->createBatch($otherItem, [
            'batch_no' => 'ALREADY-EXPIRED',
            'expiry_date' => '2026-07-21',
            'initial_qty' => 2,
            'remaining_qty' => 2,
        ]);
        $this->createBatch($otherItem, [
            'batch_no' => 'QUARANTINED-SOON',
            'expiry_date' => '2026-07-25',
            'initial_qty' => 2,
            'remaining_qty' => 2,
            'status' => StockBatch::STATUS_QUARANTINED,
        ]);

        $response = $this->actingAs($user)->get(route('homeadminit'));

        $response
            ->assertOk()
            ->assertSee('Batches Expiring Within 30 Days')
            ->assertSeeInOrder(['EXPIRING-10', 'EXPIRING-30'])
            ->assertDontSee('OUTSIDE-31')
            ->assertDontSee('ALREADY-EXPIRED')
            ->assertDontSee('QUARANTINED-SOON')
            ->assertSee('Items Below Minimum Quantity')
            ->assertSee('Low Stock Item')
            ->assertDontSee('Enough Stock Item')
            ->assertSee('dashboard-table-scroll', false)
            ->assertSee('col-lg-6 col-12', false);
    }
}
