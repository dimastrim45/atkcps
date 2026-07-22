<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class PermintaanStoreValidationTest extends TestCase
{
    use RefreshDatabase;

    public function test_remarks_is_required_when_creating_a_permintaan(): void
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
            ->from(route('permintaanadd'))
            ->post(route('permintaanadd.store'), [
                'duedate' => now()->addDay()->toDateString(),
                'item_id' => [$item->id],
                'qty' => [1],
                'price' => [1000],
                'expdate' => [null],
                'remarks' => '',
            ]);

        $response
            ->assertRedirect(route('permintaanadd'))
            ->assertSessionHasErrors('remarks');

        $this->assertDatabaseCount('permintaans', 0);

        $this->get(route('permintaanadd'))
            ->assertOk()
            ->assertSee('text-danger', false)
            ->assertSee('is-invalid', false)
            ->assertSee('invalid-feedback', false);
    }
}
