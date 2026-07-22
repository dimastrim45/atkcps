<?php

namespace App\Exports;

use App\Models\Item;
use Maatwebsite\Excel\Concerns\FromCollection;
use Maatwebsite\Excel\Concerns\ShouldAutoSize;
use Maatwebsite\Excel\Concerns\WithHeadings;

class ItemListReportExport implements FromCollection, ShouldAutoSize, WithHeadings
{
    public function collection()
    {
        return Item::query()
            ->with('itemgroup')
            ->withSum(['stockBatches as available_stock' => fn ($query) => $query->available()], 'remaining_qty')
            ->withMin([
                'stockBatches as nearest_expiry_date' => fn ($query) => $query->available()->whereNotNull('expiry_date'),
            ], 'expiry_date')
            ->withCount(['stockBatches as active_batches_count' => fn ($query) => $query->available()])
            ->get()
            ->map(fn (Item $item) => [
                $item->id,
                $item->name,
                $item->itemgroup?->code,
                $item->uom,
                $item->price,
                $item->nearest_expiry_date,
                (int) ($item->available_stock ?? 0),
                (int) $item->active_batches_count,
                $item->min_qty,
                $item->status,
            ]);
    }

    public function headings(): array
    {
        return [
            'ID',
            'Item Name',
            'Item Group',
            'UoM',
            'Moving Average Price',
            'Nearest Active Expiry',
            'Total Available Stock',
            'Active Batches',
            'Minimum Qty',
            'Status',
        ];
    }
}
