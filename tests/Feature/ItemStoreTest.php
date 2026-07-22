<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class ItemStoreTest extends TestCase
{
    use RefreshDatabase;

    public function test_create_form_omits_expiry_and_stores_zero_for_an_empty_price(): void
    {
        $administrator = User::factory()->create();
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);

        $this->actingAs($administrator)
            ->get(route('itemadd'))
            ->assertOk()
            ->assertDontSee('name="expdate"', false)
            ->assertDontSee('Expired Date')
            ->assertSee('type="number" name="price" step="0.01" min="0"', false);

        $response = $this->actingAs($administrator)
            ->post(route('itemadd.store'), [
                'name' => 'Item Without Price',
                'min_qty' => 0,
                'uom' => 'PCS',
                'price' => '',
                'status' => 'active',
                'itemgroup_id' => $itemGroup->id,
            ]);

        $response
            ->assertRedirect(route('items'))
            ->assertSessionHasNoErrors();

        $item = Item::where('name', 'Item Without Price')->firstOrFail();

        $this->assertEquals('0.00', $item->price);
        $this->assertNull($item->expdate);

        $this->actingAs($administrator)
            ->get(route('items'))
            ->assertOk()
            ->assertSee('<td>0.00</td>', false);

        $this->actingAs($administrator)
            ->post(route('itemadd.store'), [
                'name' => 'Item With Price',
                'min_qty' => 0,
                'uom' => 'PCS',
                'price' => '1250.75',
                'status' => 'active',
                'itemgroup_id' => $itemGroup->id,
            ])
            ->assertRedirect(route('items'))
            ->assertSessionHasNoErrors();

        $this->assertEquals(
            '1250.75',
            Item::where('name', 'Item With Price')->firstOrFail()->price
        );
    }
}
