<?php

namespace Tests\Feature;

use App\Models\Plant;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class AdministratorProfileTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_administrator_license_is_disabled_on_own_profile(): void
    {
        [$administrator] = $this->createAdministratorProfileFixtures();

        $this->actingAs($administrator)
            ->get(route('profile.showITAdmin'))
            ->assertOk()
            ->assertSee('id="license"', false)
            ->assertSee('disabled aria-disabled="true"', false)
            ->assertSee('<option value="administrator"', false)
            ->assertSee('Administrator');
    }

    public function test_profile_update_cannot_change_administrator_license(): void
    {
        [$administrator, $plant] = $this->createAdministratorProfileFixtures();

        $this->actingAs($administrator)
            ->put(route('profile.update'), [
                'name' => 'Updated Administrator',
                'email' => 'updated-admin@example.test',
                'plant_id' => $plant->id,
                'department' => 'WHS',
                'license' => 'staff',
            ])
            ->assertRedirect()
            ->assertSessionHas('success', 'Profile updated.');

        $administrator->refresh();

        $this->assertSame('Updated Administrator', $administrator->name);
        $this->assertSame('updated-admin@example.test', $administrator->email);
        $this->assertSame('administrator', $administrator->license);
    }

    private function createAdministratorProfileFixtures(): array
    {
        $plant = Plant::create([
            'code' => 'ADM',
            'name' => 'Administrator Branch',
            'city' => 'Jakarta',
            'province' => 'DKI Jakarta',
            'address' => 'Test Address',
        ]);

        $administrator = $this->createInventoryUser([
            'name' => 'Administrator',
            'email' => 'administrator@example.test',
            'plant_id' => $plant->id,
            'department' => 'MGM',
            'license' => 'administrator',
        ]);

        return [$administrator, $plant];
    }
}
