<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class BarangMasukStoreValidationTest extends TestCase
{
    use RefreshDatabase;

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
}
