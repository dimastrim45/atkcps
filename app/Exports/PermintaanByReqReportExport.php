<?php

namespace App\Exports;

use App\Models\Permintaan;
use Illuminate\Http\Request; // Import the Request class
use Maatwebsite\Excel\Concerns\FromCollection;
use Maatwebsite\Excel\Concerns\WithHeadings;

class PermintaanByReqReportExport implements FromCollection, WithHeadings
{
    protected $requester_id;
    protected $fromDate;
    protected $toDate;

    public function __construct(Request $request)
    {
        // Get the requester values from the request
        $this->requester_id = $request->input('requester_id');
        $this->fromDate = $request->input('fromDate');
        $this->toDate = $request->input('toDate');
    }

    /**
     * @return \Illuminate\Support\Collection
     */
    public function collection()
    {
        $permintaans = Permintaan::where('user_id', $this->requester_id)
            ->whereBetween('docdate', [$this->fromDate, $this->toDate])
            ->with('item')
            ->get();

        // Modify the data structure to include the desired columns
        $data = $permintaans->map(function ($permintaan) {
            return [
                $permintaan->docnum,
                $permintaan->requester,
                $permintaan->docdate,
                $permintaan->duedate,
                $permintaan->item->name,
                $permintaan->qty,
                $permintaan->openqty,
                $permintaan->price,
                $permintaan->remarks,
                $permintaan->status,
            ];
        });

        return $data;
    }

    public function headings(): array
    {
        return [
            'Document Number',
            'Requester',
            'Document Date',
            'Due Date',
            'Item Name',
            'Qty',
            'Open Qty',
            'Price',
            'Remarks',
            'Status'
        ];
    }
}
