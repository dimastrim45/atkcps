<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class SelisihStoreValidationTest extends TestCase
{
    use RefreshDatabase;

    public function test_remarks_is_required_when_creating_a_selisih(): void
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
            'price' => 1000,
            'status' => 'active',
        ]);

        $response = $this
            ->actingAs($user)
            ->from(route('selisih.add'))
            ->post(route('selisih.store'), [
                'item_id' => [$item->id],
                'uom' => [$item->uom],
                'qty' => [1],
                'remarks' => '',
            ]);

        $response
            ->assertRedirect(route('selisih.add'))
            ->assertSessionHasErrors('remarks');

        $this->assertDatabaseCount('selisihs', 0);

        $this->get(route('selisih.add'))
            ->assertOk()
            ->assertSee('text-danger', false)
            ->assertSee('is-invalid', false)
            ->assertSee('invalid-feedback', false);
    }
}
