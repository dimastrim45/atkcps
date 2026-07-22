<?php

namespace Tests\Feature;

use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class StockBatchModelTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        Carbon::setTestNow('2026-07-22 10:00:00');
    }

    protected function tearDown(): void
    {
        Carbon::setTestNow();

        parent::tearDown();
    }

    public function test_available_scope_only_returns_usable_non_expired_stock(): void
    {
        $item = $this->createInventoryItem();
        $today = $this->createBatch($item, [
            'batch_no' => 'TODAY',
            'expiry_date' => '2026-07-22',
            'initial_qty' => 2,
            'remaining_qty' => 2,
        ]);
        $future = $this->createBatch($item, [
            'batch_no' => 'FUTURE',
            'expiry_date' => '2026-08-01',
            'initial_qty' => 3,
            'remaining_qty' => 3,
        ]);
        $nonExpiring = $this->createBatch($item, [
            'batch_no' => 'NO-EXPIRY',
            'expiry_date' => null,
            'initial_qty' => 4,
            'remaining_qty' => 4,
        ]);
        $this->createBatch($item, ['batch_no' => 'EXPIRED', 'expiry_date' => '2026-07-21']);
        $this->createBatch($item, ['batch_no' => 'QUARANTINED', 'status' => StockBatch::STATUS_QUARANTINED]);
        $this->createBatch($item, ['batch_no' => 'CANCELLED', 'status' => StockBatch::STATUS_CANCELLED]);
        $this->createBatch($item, [
            'batch_no' => 'DEPLETED',
            'initial_qty' => 1,
            'remaining_qty' => 0,
            'status' => StockBatch::STATUS_DEPLETED,
        ]);

        $available = StockBatch::query()->available()->get();

        $this->assertEqualsCanonicalizing(
            [$today->id, $future->id, $nonExpiring->id],
            $available->pluck('id')->all()
        );
        $this->assertSame(9, $available->sum('remaining_qty'));
    }

    public function test_fefo_scope_orders_expiry_receipt_date_id_and_non_expiring_last(): void
    {
        $item = $this->createInventoryItem();
        $nonExpiring = $this->createBatch($item, [
            'batch_no' => 'NO-EXPIRY',
            'expiry_date' => null,
            'received_date' => '2026-01-01',
        ]);
        $laterExpiry = $this->createBatch($item, [
            'batch_no' => 'LATER-EXPIRY',
            'expiry_date' => '2026-09-01',
        ]);
        $sameDateFirst = $this->createBatch($item, [
            'batch_no' => 'SAME-FIRST',
            'expiry_date' => '2026-08-01',
            'received_date' => '2026-07-01',
        ]);
        $sameDateSecond = $this->createBatch($item, [
            'batch_no' => 'SAME-SECOND',
            'expiry_date' => '2026-08-01',
            'received_date' => '2026-07-01',
        ]);
        $newerReceipt = $this->createBatch($item, [
            'batch_no' => 'NEWER-RECEIPT',
            'expiry_date' => '2026-08-01',
            'received_date' => '2026-07-02',
        ]);

        $this->assertSame(
            [
                $sameDateFirst->id,
                $sameDateSecond->id,
                $newerReceipt->id,
                $laterExpiry->id,
                $nonExpiring->id,
            ],
            StockBatch::query()->fefo()->pluck('id')->all()
        );
    }
}
