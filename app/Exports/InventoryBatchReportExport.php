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

class InventoryBatchReportExport implements FromCollection, ShouldAutoSize, WithColumnFormatting, WithHeadings, WithStrictNullComparison, WithStyles
{
    public function __construct(private array $inventoryBatches) {}

    public function collection(): Collection
    {
        return collect($this->inventoryBatches)->map(function (array $batch) {
            return [
                $batch['item_name'],
                $batch['item_group'],
                $batch['uom'],
                $batch['batch_no'],
                $batch['source'],
                $batch['received_date'] ? Date::dateTimeToExcel(new \DateTime($batch['received_date'])) : null,
                $batch['expiry_date'] ? Date::dateTimeToExcel(new \DateTime($batch['expiry_date'])) : null,
                $batch['initial_qty'],
                $batch['remaining_qty'],
                $batch['unit_cost'],
                $batch['batch_value'],
                ucfirst($batch['status']),
            ];
        });
    }

    public function headings(): array
    {
        return [
            'Item Name',
            'Item Group',
            'UoM',
            'Batch Number',
            'Source',
            'Received Date',
            'Expiry Date',
            'Initial Qty',
            'Remaining Qty',
            'Unit Cost',
            'Batch Value',
            'Status',
        ];
    }

    public function columnFormats(): array
    {
        return [
            'F' => 'yyyy-mm-dd',
            'G' => 'yyyy-mm-dd',
            'J' => NumberFormat::FORMAT_NUMBER_COMMA_SEPARATED2,
            'K' => NumberFormat::FORMAT_NUMBER_COMMA_SEPARATED2,
        ];
    }

    public function styles(Worksheet $sheet): array
    {
        return [
            1 => ['font' => ['bold' => true]],
        ];
    }
}
