<?php

namespace Tests\Feature;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class PermintaanStoreValidationTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();

        parent::tearDown();
    }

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

    public function test_past_due_date_is_rejected_but_today_is_allowed(): void
    {
        Carbon::setTestNow(Carbon::parse('2026-07-22 09:00:00', 'Asia/Jakarta'));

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
        $payload = [
            'item_id' => [$item->id],
            'qty' => [1],
            'price' => [1000],
            'remarks' => 'Due date validation test',
        ];

        $this->actingAs($user)
            ->from(route('permintaanadd'))
            ->post(route('permintaanadd.store'), $payload + [
                'duedate' => '2026-07-21',
            ])
            ->assertRedirect(route('permintaanadd'))
            ->assertSessionHasErrors([
                'duedate' => 'The due date has already passed. Please enter today or a future date.',
            ]);

        $this->assertDatabaseCount('permintaans', 0);

        $this->get(route('permintaanadd'))
            ->assertOk()
            ->assertSee('min="2026-07-22"', false);

        $this->post(route('permintaanadd.store'), $payload + [
            'duedate' => '2026-07-22',
        ])
            ->assertRedirect(route('permintaans'))
            ->assertSessionHasNoErrors();

        $this->assertDatabaseHas('permintaans', [
            'item_id' => $item->id,
            'duedate' => '2026-07-22',
        ]);
    }
}
