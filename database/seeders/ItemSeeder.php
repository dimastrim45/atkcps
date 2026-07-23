<?php

namespace Database\Seeders;

use App\Models\Item;
use App\Models\ItemGroup;
use Illuminate\Database\Seeder;

class ItemSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        $itemGroups = ItemGroup::query()->get()->keyBy('code');

        if (! $itemGroups->has('ATK') || ! $itemGroups->has('RTU')) {
            throw new \RuntimeException('ItemGroupSeeder must run before ItemSeeder.');
        }

        $items = [
            ['Pulpen Biru', 'ATK', 'PCS', 4500, 20],
            ['Pulpen Hitam', 'ATK', 'PCS', 4500, 20],
            ['Pensil 2B', 'ATK', 'PCS', 3500, 20],
            ['Penghapus Putih', 'ATK', 'PCS', 2500, 15],
            ['Penggaris 30 cm', 'ATK', 'PCS', 6000, 10],
            ['Buku Tulis A5', 'ATK', 'BUKU', 8500, 25],
            ['Buku Agenda', 'ATK', 'BUKU', 28000, 10],
            ['Kertas HVS A4', 'ATK', 'RIM', 68000, 15],
            ['Kertas HVS F4', 'ATK', 'RIM', 72000, 15],
            ['Map Dokumen', 'ATK', 'PCS', 5000, 20],
            ['Amplop Cokelat', 'ATK', 'PCS', 3000, 30],
            ['Stapler Sedang', 'ATK', 'PCS', 35000, 8],
            ['Isi Staples', 'ATK', 'KOTAK', 7000, 20],
            ['Gunting Kantor', 'ATK', 'PCS', 18000, 8],
            ['Lem Kertas', 'ATK', 'BOTOL', 9000, 12],
            ['Spidol Papan Tulis', 'ATK', 'PCS', 11000, 20],
            ['Tinta Printer Hitam', 'ATK', 'BOTOL', 95000, 8],
            ['Tinta Printer Warna', 'ATK', 'BOTOL', 115000, 8],
            ['Lakban Bening', 'ATK', 'GULUNG', 14000, 12],
            ['Pita Koreksi', 'ATK', 'PCS', 12000, 10],
            ['Klip Kertas', 'ATK', 'KOTAK', 6500, 20],
            ['Kertas Catatan Tempel', 'ATK', 'PAD', 13000, 15],
            ['Ordner Besar', 'ATK', 'PCS', 32000, 10],
            ['Cutter Besar', 'ATK', 'PCS', 17000, 10],
            ['Baterai Alkalin AA', 'RTU', 'PASANG', 18000, 12],
        ];

        foreach ($items as [$name, $groupCode, $uom, $price, $minimumQty]) {
            Item::firstOrCreate(
                ['name' => $name],
                [
                    'itemgroup_id' => $itemGroups[$groupCode]->id,
                    'uom' => $uom,
                    'price' => $price,
                    'expdate' => null,
                    'qty' => 0,
                    'min_qty' => $minimumQty,
                    'status' => 'active',
                ]
            );
        }
    }
}
