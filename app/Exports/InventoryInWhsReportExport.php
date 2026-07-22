<?php

namespace App\Exports;

use Illuminate\Support\Collection;
use Maatwebsite\Excel\Concerns\FromCollection;
use Maatwebsite\Excel\Concerns\ShouldAutoSize;
use Maatwebsite\Excel\Concerns\WithColumnFormatting;
use Maatwebsite\Excel\Concerns\WithHeadings;
use Maatwebsite\Excel\Concerns\WithStrictNullComparison;
use Maatwebsite\Excel\Concerns\WithStyles;
use PhpOffice\PhpSpreadsheet\Shared\Date;
use PhpOffice\PhpSpreadsheet\Style\NumberFormat;
use PhpOffice\PhpSpreadsheet\Worksheet\Worksheet;

class InventoryInWhsReportExport implements FromCollection, ShouldAutoSize, WithColumnFormatting, WithHeadings, WithStrictNullComparison, WithStyles
{
    public function __construct(private array $inventoryData) {}

    public function collection(): Collection
    {
        return collect($this->inventoryData)->map(function (array $item) {
            return [
                $item['item_name'],
                $item['uom'],
                $item['expired_date'] ? Date::dateTimeToExcel(new \DateTime($item['expired_date'])) : null,
                $item['in_stock'],
                $item['permintaan'],
                $item['available'],
                $item['item_price_per_uom'],
                $item['total'],
            ];
        });
    }

    public function headings(): array
    {
        return [
            'Item Name',
            'UoM',
            'Expired Date',
            'In Stock',
            'Permintaan',
            'Available',
            'Item Price Per UoM',
            'Total',
        ];
    }

    public function columnFormats(): array
    {
        return [
            'C' => 'yyyy-mm-dd',
            'G' => NumberFormat::FORMAT_NUMBER_COMMA_SEPARATED2,
            'H' => NumberFormat::FORMAT_NUMBER_COMMA_SEPARATED2,
        ];
    }

    public function styles(Worksheet $sheet): array
    {
        return [
            1 => ['font' => ['bold' => true]],
        ];
    }
}
