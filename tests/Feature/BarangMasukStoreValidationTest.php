<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class BarangMasukStoreValidationTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();

        parent::tearDown();
    }

    public function test_remarks_is_required_when_creating_barang_masuk(): void
    {
        $user = User::factory()->create(['plant_id' => null]);
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1000,
            'qty' => 0,
            'status' => 'active',
        ]);

        $response = $this
            ->actingAs($user)
            ->from(route('barangmasukadd'))
            ->post(route('barangmasukadd.store'), [
                'nomorpo' => 'PO-001',
                'item_id' => [$item->id],
                'uom' => [$item->uom],
                'price' => [1000],
                'subtotal' => [1000],
                'expdate' => [null],
                'qty' => [1],
                'remarks' => '',
            ]);

        $response
            ->assertRedirect(route('barangmasukadd'))
            ->assertSessionHasErrors('remarks');

        $this->assertDatabaseCount('barang_masuks', 0);

        $this->get(route('barangmasukadd'))
            ->assertOk()
            ->assertSee('text-danger', false)
            ->assertSee('required', false)
            ->assertSee('invalid-feedback', false);
    }

    public function test_expired_item_date_is_rejected_but_today_is_allowed(): void
    {
        Carbon::setTestNow(Carbon::parse('2026-07-22 09:00:00', 'Asia/Jakarta'));

        $user = User::factory()->create(['plant_id' => null]);
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1000,
            'qty' => 0,
            'status' => 'active',
        ]);
        $payload = [
            'nomorpo' => 'PO-EXPIRY',
            'item_id' => [$item->id],
            'uom' => [$item->uom],
            'price' => [1000],
            'subtotal' => [1000],
            'qty' => [1],
            'remarks' => 'Expiry validation test',
        ];

        $this->actingAs($user)
            ->from(route('barangmasukadd'))
            ->post(route('barangmasukadd.store'), $payload + [
                'expdate' => ['2026-07-21'],
            ])
            ->assertRedirect(route('barangmasukadd'))
            ->assertSessionHasErrors([
                'expdate.0' => 'The expiry date has already passed. Please enter today or a future date.',
            ]);

        $this->assertDatabaseCount('barang_masuks', 0);

        $this->get(route('barangmasukadd'))
            ->assertOk()
            ->assertSee('min="2026-07-22"', false);

        $this->post(route('barangmasukadd.store'), $payload + [
            'expdate' => ['2026-07-22'],
        ])
            ->assertRedirect(route('barangmasuks'))
            ->assertSessionHasNoErrors();

        $this->assertDatabaseHas('barang_masuks', [
            'item_id' => $item->id,
            'expdate' => '2026-07-22',
        ]);
    }
}
