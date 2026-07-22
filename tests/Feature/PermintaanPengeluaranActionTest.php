<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\Permintaan;
use App\Models\Plant;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class PermintaanPengeluaranActionTest extends TestCase
{
    use RefreshDatabase;

    public function test_create_pengeluaran_action_is_only_visible_for_open_permintaans(): void
    {
        $plant = Plant::create([
            'code' => 'TEST',
            'name' => 'Test Plant',
            'city' => 'Test City',
            'province' => 'Test Province',
            'address' => 'Test Address',
        ]);
        $administrator = User::factory()->create([
            'plant_id' => $plant->id,
            'license' => 'administrator',
        ]);
        $requester = User::factory()->create(['plant_id' => $plant->id]);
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

        foreach (['Open', 'Closed', 'Rejected'] as $index => $status) {
            Permintaan::create([
                'user_id' => $requester->id,
                'DocId' => $index + 1,
                'requester' => $requester->name,
                'item_id' => $item->id,
                'qty' => 1,
                'openqty' => 1,
                'price' => 1000,
                'docnum' => 'REQ-'.$status,
                'docdate' => now()->toDateString(),
                'duedate' => now()->addDay()->toDateString(),
                'status' => $status,
                'remarks' => 'Test request',
            ]);
        }

        $openUrl = route('pengeluaranadd', ['permintaan_docnum' => 'REQ-Open']);
        $closedUrl = route('pengeluaranadd', ['permintaan_docnum' => 'REQ-Closed']);
        $rejectedUrl = route('pengeluaranadd', ['permintaan_docnum' => 'REQ-Rejected']);

        $response = $this
            ->actingAs($administrator)
            ->get(route('permintaans'));

        $response
            ->assertOk()
            ->assertSee('Create Pengeluaran')
            ->assertSeeInOrder(['Reject', 'Close', 'Create Pengeluaran'])
            ->assertSee($openUrl, false)
            ->assertDontSee($closedUrl, false)
            ->assertDontSee($rejectedUrl, false);

        $this->get($openUrl)
            ->assertOk()
            ->assertViewIs('it_admin.pengeluaran-add');
    }
}
