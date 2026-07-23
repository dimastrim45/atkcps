<?php

namespace App\Exports;

use App\Models\Pengeluaran;
use Illuminate\Http\Request; // Import the Request class
use Maatwebsite\Excel\Concerns\FromCollection;
use Maatwebsite\Excel\Concerns\WithHeadings;

class PengeluaranByReqReportExport implements FromCollection, WithHeadings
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
        $pengeluarans = Pengeluaran::where('requester_id', $this->requester_id)
            ->whereBetween('docdate', [$this->fromDate, $this->toDate])
            ->with(['item', 'requester.plant', 'pengeluaranBatchAllocations.stockBatch'])
            ->get();

        // Modify the data structure to include the desired columns
        $data = $pengeluarans->map(function ($pengeluaran) {
            return [
                $pengeluaran->docnum,
                $pengeluaran->docdate,
                $pengeluaran->admin,
                $pengeluaran->requester_name,
                $pengeluaran->requester->plant->name,
                $pengeluaran->item->name,
                $pengeluaran->allocated_batch_summary,
                $pengeluaran->qty,
                $pengeluaran->item->price,
                $pengeluaran->remarks,
                $pengeluaran->status,
            ];
        });

        return $data;
    }

    public function headings(): array
    {
        return [
            'Document Number',
            'Document Date',
            'Admin',
            'Requester',
            'Branch',
            'Item Name',
            'Allocated Batches (batch / expiry / qty)',
            'Qty',
            'Price',
            'Remarks',
            'Status'
        ];
    }
}
