<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class ItemUpdateTest extends TestCase
{
    use RefreshDatabase;

    public function test_item_price_accepts_decimals_and_uom_cannot_be_updated(): void
    {
        $administrator = User::factory()->create();
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1000,
            'expdate' => '2030-01-01',
            'status' => 'active',
        ]);

        $response = $this
            ->actingAs($administrator)
            ->put(route('item.update', $item), [
                'item_id' => $item->id,
                'name' => $item->name,
                'min_qty' => 1,
                'uom' => 'KG',
                'price' => '1250.75',
                'expdate' => '2040-01-01',
                'status' => 'active',
                'itemgroup_id' => $itemGroup->id,
            ]);

        $response
            ->assertRedirect(route('items'))
            ->assertSessionHasNoErrors();

        $item->refresh();

        $this->assertEquals('1250.75', $item->price);
        $this->assertSame('PCS', $item->uom);
        $this->assertSame('2030-01-01', $item->expdate);
    }

    public function test_edit_form_disables_uom_configures_decimal_price_and_omits_expiry(): void
    {
        $administrator = User::factory()->create();
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1000,
            'status' => 'active',
        ]);

        $response = $this
            ->actingAs($administrator)
            ->get(route('item.edit', $item));

        $response
            ->assertOk()
            ->assertSee('disabled aria-disabled="true"', false)
            ->assertSee('type="number" name="price" step="0.01"', false)
            ->assertDontSee('name="expdate"', false)
            ->assertDontSee('Expired Date');
    }
}
