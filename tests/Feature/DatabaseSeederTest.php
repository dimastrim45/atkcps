<?php

namespace Tests\Feature;

use App\Models\BarangMasuk;
use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\Plant;
use App\Models\StockBatch;
use App\Models\User;
use Carbon\CarbonImmutable;
use Database\Seeders\DatabaseSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class DatabaseSeederTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        CarbonImmutable::setTestNow();

        parent::tearDown();
    }

    public function test_database_seeder_creates_users_items_and_open_barang_masuk_documents(): void
    {
        CarbonImmutable::setTestNow('2026-07-23 09:00:00');

        $this->seed(DatabaseSeeder::class);

        $this->assertSame(51, User::count());
        $this->assertSame(1, User::where('license', 'administrator')->count());
        $this->assertSame(10, User::where('license', 'manager')->count());
        $this->assertSame(9, User::where('license', 'hradmin')->count());
        $this->assertSame(31, User::where('license', 'staff')->count());

        $this->assertSame(25, Item::count());
        $this->assertTrue(Item::where('name', 'Pulpen Biru')->exists());
        $this->assertTrue(Item::where('name', 'Kertas HVS A4')->exists());
        $this->assertTrue(Item::where('name', 'Baterai Alkalin AA')->exists());
        $this->assertSame(0, (int) Item::sum('qty'));

        $this->assertSame(90, BarangMasuk::count());
        $this->assertSame(30, BarangMasuk::distinct('docnum')->count('docnum'));
        $this->assertSame(90, BarangMasuk::where('status', 'Open')->count());
        $this->assertSame(90, BarangMasuk::whereDate('expdate', '>', '2026-07-23')->count());
        $this->assertSame(
            25,
            BarangMasuk::whereDate('expdate', '>', '2026-07-23')
                ->whereDate('expdate', '<', '2026-08-22')
                ->count()
        );
        $this->assertSame(18, BarangMasuk::distinct('expdate')->count('expdate'));
        $this->assertSame(90, BarangMasuk::whereNull('batch_no')->count());
        $this->assertSame(0, StockBatch::count());

        BarangMasuk::query()
            ->selectRaw('docnum, COUNT(*) as line_count, COUNT(DISTINCT item_id) as item_count')
            ->groupBy('docnum')
            ->get()
            ->each(function (BarangMasuk $document): void {
                $this->assertSame(3, (int) $document->line_count);
                $this->assertSame(3, (int) $document->item_count);
            });

        $this->seed(DatabaseSeeder::class);

        $this->assertSame(8, Plant::count());
        $this->assertSame(4, ItemGroup::count());
        $this->assertSame(51, User::count());
        $this->assertSame(25, Item::count());
        $this->assertSame(90, BarangMasuk::count());
    }
}
