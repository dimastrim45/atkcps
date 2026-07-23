<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\CreatesInventoryFixtures;
use Tests\TestCase;

class CrudSubmitLoaderTest extends TestCase
{
    use CreatesInventoryFixtures;
    use RefreshDatabase;

    public function test_admin_pages_include_the_global_crud_submit_loader(): void
    {
        $administrator = $this->createInventoryUser();

        $this->actingAs($administrator)
            ->get(route('itemadd'))
            ->assertOk()
            ->assertSee('id="crud-submit-loader"', false)
            ->assertSee('crud-submit-loader__spinner', false)
            ->assertSee('Processing...')
            ->assertSee("event.defaultPrevented", false)
            ->assertSee("form.dataset.submitLoader === 'off'", false)
            ->assertSee("toUpperCase() !== 'GET'", false)
            ->assertSee('HTMLFormElement.prototype.submit', false);
    }

}
