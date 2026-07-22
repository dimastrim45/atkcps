<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\Permintaan;
use App\Models\Plant;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class PengeluaranStoreValidationTest extends TestCase
{
    use RefreshDatabase;

    public function test_remarks_is_required_when_creating_a_pengeluaran(): void
    {
        $plant = Plant::create([
            'code' => 'TEST',
            'name' => 'Test Plant',
            'city' => 'Test City',
            'province' => 'Test Province',
            'address' => 'Test Address',
        ]);
        $user = User::factory()->create(['plant_id' => $plant->id]);
        $itemGroup = ItemGroup::create([
            'name' => 'Test Group',
            'code' => 'TEST',
        ]);
        $item = Item::create([
            'name' => 'Test Item',
            'itemgroup_id' => $itemGroup->id,
            'uom' => 'PCS',
            'price' => 1000,
            'qty' => 10,
            'status' => 'active',
        ]);
        $permintaan = Permintaan::create([
            'user_id' => $user->id,
            'DocId' => 1,
            'requester' => $user->name,
            'item_id' => $item->id,
            'qty' => 1,
            'openqty' => 1,
            'price' => 1000,
            'docnum' => 'REQ-001',
            'docdate' => now()->toDateString(),
            'duedate' => now()->addDay()->toDateString(),
            'status' => 'Open',
            'remarks' => 'Test request',
        ]);
        $formUrl = route('pengeluaranadd', [
            'permintaan_docnum' => $permintaan->docnum,
        ]);

        $response = $this
            ->actingAs($user)
            ->from($formUrl)
            ->post(route('pengeluaranadd.store'), [
                'item_id' => [$item->id],
                'qty' => [1],
                'remarks' => '',
            ]);

        $response
            ->assertRedirect($formUrl)
            ->assertSessionHasErrors('remarks');

        $this->assertDatabaseCount('pengeluarans', 0);

        $this->get($formUrl)
            ->assertOk()
            ->assertSee('text-danger', false)
            ->assertSee('is-invalid', false)
            ->assertSee('invalid-feedback', false);
    }
}
