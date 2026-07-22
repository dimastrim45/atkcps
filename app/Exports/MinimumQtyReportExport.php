<?php

namespace App\Exports;

use App\Models\Item;
use Maatwebsite\Excel\Concerns\FromCollection;
use Maatwebsite\Excel\Concerns\WithHeadings;

class MinimumQtyReportExport implements FromCollection, WithHeadings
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
            ->filter(fn (Item $item) => (int) ($item->available_stock ?? 0) <= (int) $item->min_qty)
            ->map(fn (Item $item) => [
                $item->name,
                $item->itemgroup?->code,
                $item->uom,
                $item->price,
                $item->nearest_expiry_date,
                (int) $item->active_batches_count,
                $item->min_qty,
                (int) ($item->available_stock ?? 0),
                $item->status,
            ]);
    }

    public function headings(): array
    {
        return [
            'Item Name',
            'Item Group',
            'UoM',
            'Moving Average Price',
            'Nearest Active Expiry',
            'Active Batches',
            'Min. Qty',
            'Total Available Stock',
            'Status',
        ];
    }
}
