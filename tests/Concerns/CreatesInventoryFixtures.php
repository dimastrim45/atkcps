<?php

namespace Tests\Concerns;

use App\Models\Item;
use App\Models\ItemGroup;
use App\Models\Pengeluaran;
use App\Models\Permintaan;
use App\Models\StockBatch;
use App\Models\User;

trait CreatesInventoryFixtures
{
    protected function createInventoryUser(array $attributes = []): User
    {
        return User::factory()->create(array_merge([
            'plant_id' => null,
            'license' => 'administrator',
        ], $attributes));
    }

    protected function createInventoryItem(array $attributes = []): Item
    {
        $group = ItemGroup::create([
            'name' => 'Group '.uniqid(),
            'code' => strtoupper(substr(uniqid(), -6)),
        ]);

        return Item::create(array_merge([
            'name' => 'Item '.uniqid(),
            'itemgroup_id' => $group->id,
            'uom' => 'PCS',
            'price' => 100,
            'qty' => 0,
            'status' => 'active',
        ], $attributes));
    }

    protected function createBatch(Item $item, array $attributes = []): StockBatch
    {
        return StockBatch::create(array_merge([
            'item_id' => $item->id,
            'barang_masuk_id' => null,
            'source_type' => 'opening_balance',
            'source_id' => null,
            'batch_no' => 'B-'.uniqid(),
            'received_date' => '2026-07-01',
            'expiry_date' => '2026-12-31',
            'initial_qty' => 10,
            'remaining_qty' => 10,
            'unit_cost' => 100,
            'status' => StockBatch::STATUS_ACTIVE,
        ], $attributes));
    }

    protected function createPermintaan(Item $item, User $requester, array $attributes = []): Permintaan
    {
        return Permintaan::create(array_merge([
            'user_id' => $requester->id,
            'DocId' => 1,
            'requester' => $requester->name,
            'item_id' => $item->id,
            'qty' => 10,
            'openqty' => 10,
            'price' => $item->price,
            'expdate' => null,
            'docnum' => 'REQ-'.uniqid(),
            'docdate' => '2026-07-22',
            'duedate' => '2026-07-23',
            'status' => 'Open',
            'remarks' => 'Test request',
        ], $attributes));
    }

    protected function createPengeluaranLine(Item $item, User $user, array $attributes = []): Pengeluaran
    {
        $permintaan = $attributes['permintaan'] ?? $this->createPermintaan($item, $user);
        unset($attributes['permintaan']);

        return Pengeluaran::create(array_merge([
            'DocId' => 1,
            'permintaan_id' => $permintaan->id,
            'user_id' => $user->id,
            'requester_id' => $user->id,
            'requester_name' => $user->name,
            'admin' => $user->name,
            'item_id' => $item->id,
            'qty' => 1,
            'price' => $item->price,
            'subtotal' => $item->price,
            'expdate' => null,
            'docnum' => 'OUT-'.uniqid(),
            'docdate' => '2026-07-22',
            'status' => 'Open',
            'remarks' => 'Test issue',
        ], $attributes));
    }
}
