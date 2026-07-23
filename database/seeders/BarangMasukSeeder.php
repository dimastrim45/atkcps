<?php

namespace Database\Seeders;

use App\Models\BarangMasuk;
use App\Models\Item;
use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Database\Seeder;

class BarangMasukSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        $items = Item::query()
            ->whereIn('name', [
                'Pulpen Biru',
                'Pulpen Hitam',
                'Pensil 2B',
                'Penghapus Putih',
                'Penggaris 30 cm',
                'Buku Tulis A5',
                'Buku Agenda',
                'Kertas HVS A4',
                'Kertas HVS F4',
                'Map Dokumen',
                'Amplop Cokelat',
                'Stapler Sedang',
                'Isi Staples',
                'Gunting Kantor',
                'Lem Kertas',
                'Spidol Papan Tulis',
                'Tinta Printer Hitam',
                'Tinta Printer Warna',
                'Lakban Bening',
                'Pita Koreksi',
                'Klip Kertas',
                'Kertas Catatan Tempel',
                'Ordner Besar',
                'Cutter Besar',
                'Baterai Alkalin AA',
            ])
            ->orderBy('id')
            ->get()
            ->values();

        if ($items->count() !== 25) {
            throw new \RuntimeException('ItemSeeder must create all 25 items before BarangMasukSeeder runs.');
        }

        $administrator = User::query()
            ->where('license', 'administrator')
            ->orderBy('id')
            ->firstOrFail();
        $today = CarbonImmutable::today();
        $expiryOffsetsInDays = [
            5,
            9,
            14,
            21,
            29,
            45,
            60,
            75,
            90,
            120,
            150,
            180,
            240,
            300,
            365,
            450,
            540,
            720,
        ];

        for ($documentIndex = 1; $documentIndex <= 30; $documentIndex++) {
            $documentNumber = 'BM-SEED-'.$today->format('Ym').'-'
                .str_pad((string) $documentIndex, 3, '0', STR_PAD_LEFT);

            for ($lineIndex = 0; $lineIndex < 3; $lineIndex++) {
                $itemIndex = (($documentIndex - 1) * 3 + $lineIndex) % $items->count();
                $item = $items[$itemIndex];
                $quantity = 5 + (($documentIndex * 7 + $lineIndex * 11) % 46);
                $seedLineIndex = (($documentIndex - 1) * 3) + $lineIndex;
                $expiryDate = $today->addDays(
                    $expiryOffsetsInDays[$seedLineIndex % count($expiryOffsetsInDays)]
                );
                $identity = [
                    'docnum' => $documentNumber,
                    'item_id' => $item->id,
                ];
                $attributes = [
                        'DocId' => $documentIndex,
                        'docdate' => $today->toDateString(),
                        'expdate' => $expiryDate->toDateString(),
                        'batch_no' => null,
                        'qty' => $quantity,
                        'price' => $item->price,
                        'subtotal' => $quantity * (float) $item->price,
                        'admin' => $administrator->name,
                        'po_docnum' => 'PO-SEED-'
                            .str_pad((string) $documentIndex, 3, '0', STR_PAD_LEFT),
                        'remarks' => 'Data contoh barang masuk untuk persetujuan manual.',
                        'status' => 'Open',
                ];
                $existingLine = BarangMasuk::query()
                    ->where($identity)
                    ->first();

                if (! $existingLine) {
                    BarangMasuk::create($identity + $attributes);
                } elseif (
                    $existingLine->status === 'Open'
                    && ! $existingLine->stockBatch()->exists()
                ) {
                    $existingLine->update([
                        'expdate' => $attributes['expdate'],
                    ]);
                }
            }
        }
    }
}
