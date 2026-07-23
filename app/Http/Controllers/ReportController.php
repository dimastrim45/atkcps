<?php

namespace App\Http\Controllers;
use App\Models\Item;
use App\Models\User;
use App\Models\BarangMasuk;
use App\Models\Permintaan;
use App\Models\Pengeluaran;
use App\Models\Selisih;
use App\Models\MovingAverage;
use App\Models\StockBatch;
use App\Exports\ItemListReportExport;
use App\Exports\UserListReportExport;
use App\Exports\BMByDateReportExport;
use App\Exports\PermintaanByDateReportExport;
use App\Exports\PermintaanByReqReportExport;
use App\Exports\PengeluaranByDateReportExport;
use App\Exports\PengeluaranByReqReportExport;
use App\Exports\SelisihByDateReportExport;
use App\Exports\MinimumQtyReportExport;
use App\Exports\MovingAvgReportExport;
use App\Exports\MovingAvgByItemReportExport;
use App\Exports\InventoryInWhsReportExport;
use App\Exports\InventoryBatchReportExport;
use App\Support\SortsIndexQueries;
use Maatwebsite\Excel\Facades\Excel;
use Illuminate\Http\Request;
use PDF;


class ReportController extends Controller
{
    use SortsIndexQueries;

    // show reports pagw
    public function index()
    {
        $users = User::all();
        $items = Item::all();
        return view('it_admin.report-index', [
            'title' => 'reports',
            'users' => $users,
            'items' => $items,
        ]);
    }


    // item list report
    public function itemList(Request $request){
        $items = $this->applyCollectionSort(
            $this->itemInventorySummaryQuery()->get(),
            $request,
            $this->itemReportSortColumns()
        );
        return view('it_admin.report-item-index', [
            'title' => 'Item List Report',
            'items' => $items,
        ]);
    }
    public function itemList_print_pdf()
    {
        $items = $this->itemInventorySummaryQuery()->get();
    
        $pdf = PDF::loadview('it_admin.report-item-index-pdf',[
            'items'=>$items,
            'title' => 'Item List Report',
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelItemList()
    {
        return Excel::download(new ItemListReportExport, 'item.xlsx');
    }


    // userlist report
    public function userList(Request $request){
        $users = $this->applyCollectionSort(
            User::with('plant')->get(),
            $request,
            [
                'id' => 'id',
                'name' => 'name',
                'email' => 'email',
                'branch' => 'plant.name',
                'department' => 'department',
                'license' => 'license',
                'created_at' => 'created_at',
                'updated_at' => 'updated_at',
            ]
        );
        return view('it_admin.report-userlist-index', [
            'title' => 'User List Report',
            'users' => $users,
        ]);
    }
    public function userList_print_pdf()
    {
        $users = User::all();
    
        $pdf = PDF::loadview('it_admin.report-userlist-index-pdf',[
            'title' => 'User List Report',
            'users' => $users,
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelUserList()
    {
        return Excel::download(new UserListReportExport, 'User List.xlsx');
    }


    // Barang Masuk Report
    public function BMByDate(Request $request){
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the BarangMasuk model to retrieve data within the date range
        $barangMasuks = $this->applyCollectionSort(
            BarangMasuk::with('item')->whereBetween('docdate', [$fromDate, $toDate])->get(),
            $request,
            $this->barangMasukReportSortColumns()
        );

        return view('it_admin.report-bm-bydate-index', [
            'title' => 'BM List By Date Report',
            'barangmasuks' => $barangMasuks,
            'fromDate' => $fromDate,
            'toDate' => $toDate,
        ]);
    }
    public function BMByDate_print_pdf(Request $request)
    {
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the BarangMasuk model to retrieve data within the date range
        $barangMasuks = BarangMasuk::whereBetween('docdate', [$fromDate, $toDate])->get();
        
        $pdf = PDF::loadview('it_admin.report-bm-bydate-pdf',[
            'title' => 'BM List By Date Report',
            'barangmasuks' => $barangMasuks,
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelBMByDate(Request $request)
    {
        return Excel::download(new BMByDateReportExport($request), 'BMByDateReport.xlsx');
    }



    // Permintaan Report
    public function PermintaanByDate(Request $request){
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Permintaan model to retrieve data within the date range
        $permintaans = $this->applyCollectionSort(
            Permintaan::with(['user', 'item'])->whereBetween('docdate', [$fromDate, $toDate])->get(),
            $request,
            $this->permintaanReportSortColumns()
        );

        return view('it_admin.report-permintaan-bydate-index', [
            'title' => 'Permintaan List By Date Report',
            'permintaans' => $permintaans,
            'fromDate' => $fromDate,
            'toDate' => $toDate,
        ]);
    }
    public function PermintaanByDate_print_pdf(Request $request)
    {
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Permintaan model to retrieve data within the date range
        $permintaans = Permintaan::whereBetween('docdate', [$fromDate, $toDate])->get();
    
        $pdf = PDF::loadview('it_admin.report-permintaan-bydate-pdf',[
            'title' => 'Permintaan List By Date Report',
            'permintaans' => $permintaans,
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelPermintaanByDate(Request $request)
    {
        return Excel::download(new PermintaanByDateReportExport($request), 'PermintaanByDateReport.xlsx');
    }
    public function PermintaanByReq(Request $request){
        $filters = $this->validateRequesterDateFilters($request);
        $requester = User::findOrFail($filters['requester_id']);

        $permintaans = $this->applyCollectionSort(
            Permintaan::with(['user', 'item'])
                ->where('user_id', $requester->id)
                ->whereBetween('docdate', [$filters['fromDate'], $filters['toDate']])
                ->get(),
            $request,
            $this->permintaanReportSortColumns()
        );

        if ($permintaans->isEmpty()) {
            // Redirect to 'reports' route with an error message
            return redirect()->back()->with('error', 'Data Not Found');
            
        }

        return view('it_admin.report-permintaan-byreq-index', [
            'title' => 'Permintaan List By Requester Report',
            'permintaans' => $permintaans,
            'requester' => $requester,
            'fromDate' => $filters['fromDate'],
            'toDate' => $filters['toDate'],
        ]);
    }
    public function PermintaanByReq_print_pdf(Request $request)
    {
        $filters = $this->validateRequesterDateFilters($request);
        $requester = User::findOrFail($filters['requester_id']);

        $permintaans = Permintaan::with(['user', 'item'])
            ->where('user_id', $requester->id)
            ->whereBetween('docdate', [$filters['fromDate'], $filters['toDate']])
            ->get();
    
        $pdf = PDF::loadview('it_admin.report-permintaan-byreq-pdf',[
            'title' => 'Permintaan List By Requester Report',
            'permintaans' => $permintaans,
            'requester' => $requester,
            'fromDate' => $filters['fromDate'],
            'toDate' => $filters['toDate'],
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelPermintaanByReq(Request $request)
    {
        $this->validateRequesterDateFilters($request);

        return Excel::download(new PermintaanByReqReportExport($request), 'PermintaanByReqReport.xlsx');
    }
    

    // Pengeluaran Report
    public function PengeluaranByDate(Request $request){
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Pengeluaran model to retrieve data within the date range
        $pengeluarans = $this->applyCollectionSort(
            Pengeluaran::whereBetween('docdate', [$fromDate, $toDate])
                ->with(['item', 'requester.plant', 'pengeluaranBatchAllocations.stockBatch'])
                ->get(),
            $request,
            $this->pengeluaranReportSortColumns()
        );

        return view('it_admin.report-pengeluaran-bydate-index', [
            'title' => 'Pengeluaran List By Date Report',
            'pengeluarans' => $pengeluarans,
            'fromDate' => $fromDate,
            'toDate' => $toDate,
        ]);
    }
    public function PengeluaranByDate_print_pdf(Request $request)
    {
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Pengeluaran model to retrieve data within the date range
        $pengeluarans = Pengeluaran::whereBetween('docdate', [$fromDate, $toDate])
            ->with(['item', 'requester.plant', 'pengeluaranBatchAllocations.stockBatch'])
            ->get();
    
        $pdf = PDF::loadview('it_admin.report-pengeluaran-bydate-pdf',[
            'title' => 'Pengeluaran List By Date Report',
            'pengeluarans' => $pengeluarans,
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelPengeluaranByDate(Request $request)
    {
        return Excel::download(new PengeluaranByDateReportExport($request), 'PengeluaranByDateReport.xlsx');
    }
    public function PengeluaranByReq(Request $request){
        $filters = $this->validateRequesterDateFilters($request);
        $requester = User::findOrFail($filters['requester_id']);

        $pengeluarans = $this->applyCollectionSort(
            Pengeluaran::where('requester_id', $requester->id)
                ->whereBetween('docdate', [$filters['fromDate'], $filters['toDate']])
                ->with(['item', 'requester.plant', 'pengeluaranBatchAllocations.stockBatch'])
                ->get(),
            $request,
            $this->pengeluaranReportSortColumns()
        );

        if ($pengeluarans->isEmpty()) {
            // Redirect to 'reports' route with an error message
            return redirect()->back()->with('error', 'Data Not Found');
            
        }
    
        return view('it_admin.report-pengeluaran-byreq-index', [
            'title' => 'Pengeluaran List By Requester Report',
            'pengeluarans' => $pengeluarans,
            'requester' => $requester,
            'fromDate' => $filters['fromDate'],
            'toDate' => $filters['toDate'],
        ]);
    }
    public function PengeluaranByReq_print_pdf(Request $request)
    {
        $filters = $this->validateRequesterDateFilters($request);
        $requester = User::findOrFail($filters['requester_id']);
        $pengeluarans = Pengeluaran::where('requester_id', $requester->id)
            ->whereBetween('docdate', [$filters['fromDate'], $filters['toDate']])
            ->with(['item', 'requester.plant', 'pengeluaranBatchAllocations.stockBatch'])
            ->get();
    
        $pdf = PDF::loadview('it_admin.report-pengeluaran-byreq-pdf',[
            'title' => 'Pengeluaran List By Requester Report',
            'pengeluarans' => $pengeluarans,
            'requester' => $requester,
            'fromDate' => $filters['fromDate'],
            'toDate' => $filters['toDate'],
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelPengeluaranByReq(Request $request)
    {
        $this->validateRequesterDateFilters($request);

        return Excel::download(new PengeluaranByReqReportExport($request), 'PengeluaranByReqReport.xlsx');
    }



    // Selisih Report
    public function SelisihByDate(Request $request){
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Selisih model to retrieve data within the date range
        $selisihs = $this->applyCollectionSort(
            Selisih::with('item')->whereBetween('docdate', [$fromDate, $toDate])->get(),
            $request,
            $this->selisihReportSortColumns()
        );

        return view('it_admin.report-selisih-bydate-index', [
            'title' => 'Selisih List By Date Report',
            'selisihs' => $selisihs,
            'fromDate' => $fromDate,
            'toDate' => $toDate,
        ]);
    }
    public function SelisihByDate_print_pdf(Request $request)
    {
        // Get the "from-date" and "to-date" values from the request
        $fromDate = $request->input('fromDate');
        $toDate = $request->input('toDate');

        // Query the Selisih model to retrieve data within the date range
        $selisihs = Selisih::whereBetween('docdate', [$fromDate, $toDate])->get();
    
        $pdf = PDF::loadview('it_admin.report-selisih-bydate-pdf',[
            'title' => 'Selisih List By Date Report',
            'selisihs' => $selisihs,
        ])->setOptions(['defaultFont' => 'sans-serif']);
        return $pdf->stream();
    }
    public function exportToExcelSelisihByDate(Request $request)
    {
        return Excel::download(new SelisihByDateReportExport($request), 'SelisihByDateReport.xlsx');
    }

    // Minimum Qty Item report
    public function minimumQty(Request $request){
        $items = $this->itemInventorySummaryQuery()
            ->get()
            ->filter(fn (Item $item) => (int) ($item->available_stock ?? 0) <= (int) $item->min_qty);
        $items = $this->applyCollectionSort($items, $request, $this->itemReportSortColumns());
        return view('it_admin.report-minimumqty-index', [
            'title' => 'Minimum Qty Report',
            'items' => $items,
        ]);
    }
    public function exportToExcelMinimumQty()
    {
        return Excel::download(new MinimumQtyReportExport, 'MinimumQtyItem.xlsx');
    }

    // Moving Avergage report
    public function movingAvg(Request $request){
        $movingavgs = MovingAverage::orderBy('itemSaldo_id')
            ->orderBy('created_at', 'asc')
            ->with('item')
            ->get();
        $movingavgs = $this->applyCollectionSort(
            $movingavgs,
            $request,
            $this->movingAverageReportSortColumns()
        );
        return view('it_admin.report-movingavg-index', [
            'title' => 'Minimum Qty Report',
            'movingavgs' => $movingavgs,
        ]);
    }
    public function exportToExcelMovingAvg()
    {
        return Excel::download(new MovingAvgReportExport, 'MovingAverage.xlsx');
    }

    // inventory in warehouse report
    public function inventoryInWhs(Request $request) {
        $inventoryData = $this->applyCollectionSort(
            collect($this->inventoryInWhsData()),
            $request,
            [
                'item_name' => 'item_name',
                'uom' => 'uom',
                'nearest_expiry_date' => 'nearest_expiry_date',
                'active_batches' => 'active_batches',
                'in_stock' => 'in_stock',
                'permintaan' => 'permintaan',
                'available' => 'available',
                'item_price_per_uom' => 'item_price_per_uom',
                'total' => 'total',
            ]
        );

        return view('it_admin.report-inventoryinwhs-index', [
            'title' => 'Inventory in Warehouse',
            'inventoryData' => $inventoryData,
        ]);
    }

    public function inventoryInWhs_print_pdf()
    {
        $pdf = PDF::loadview('it_admin.report-inventoryinwhs-pdf', [
            'title' => 'Inventory in Warehouse',
            'inventoryData' => $this->inventoryInWhsData(),
            'printedAt' => now(),
        ])->setOptions(['defaultFont' => 'sans-serif'])
            ->setPaper('a4', 'landscape');

        return $pdf->stream();
    }

    public function exportToExcelInventoryInWhs()
    {
        return Excel::download(
            new InventoryInWhsReportExport($this->inventoryInWhsData()),
            'InventoryInWarehouse.xlsx'
        );
    }

    private function inventoryInWhsData(): array
    {
        $items = $this->itemInventorySummaryQuery()->get();
    
        // Initialize an array to store the inventory data for each item
        $inventoryData = [];
    
        // Loop through each item and calculate the inventory information
        foreach ($items as $item) {
            // Calculate the total Permintaan quantity with "Open" status for the item
            $totalPermintaan = Permintaan::where('item_id', $item->id)
                ->where('status', 'Open')
                ->sum('openqty');
    
            // Calculate the total Pengeluaran quantity with "Open" status for the item
            $totalPengeluaran = Pengeluaran::where('item_id', $item->id)
                ->where('status', 'Open')
                ->sum('qty');
    
            // Calculate the Available quantity for the item
            $inStock = (int) ($item->available_stock ?? 0);
            $available = $inStock - $totalPermintaan;
    
            // Calculate the Total value for the item
            $totalValue = $item->price * $inStock;
    
            // Create an array with the calculated inventory data for the item
            $inventoryItemData = [
                'item_name' => $item->name,
                'uom' => $item->uom,
                'nearest_expiry_date' => $item->nearest_expiry_date,
                'active_batches' => (int) $item->active_batches_count,
                'in_stock' => $inStock,
                'permintaan' => $totalPermintaan,
                'pengeluaran_barang' => $totalPengeluaran,
                'available' => $available,
                'item_price_per_uom' => $item->price,
                'total' => $totalValue,
            ];
    
            // Add the item's inventory data to the inventoryData array
            $inventoryData[] = $inventoryItemData;
        }

        return $inventoryData;
    }

    public function inventoryBatch(Request $request)
    {
        $inventoryBatches = $this->applyCollectionSort(
            collect($this->inventoryBatchData()),
            $request,
            [
                'item_name' => 'item_name',
                'item_group' => 'item_group',
                'uom' => 'uom',
                'batch_no' => 'batch_no',
                'source' => 'source',
                'received_date' => 'received_date',
                'expiry_date' => 'expiry_date',
                'initial_qty' => 'initial_qty',
                'remaining_qty' => 'remaining_qty',
                'unit_cost' => 'unit_cost',
                'batch_value' => 'batch_value',
                'status' => 'status',
            ]
        );

        return view('it_admin.report-inventory-batch-index', [
            'title' => 'Inventory Batch Report',
            'inventoryBatches' => $inventoryBatches,
        ]);
    }

    public function inventoryBatch_print_pdf()
    {
        $pdf = PDF::loadview('it_admin.report-inventory-batch-pdf', [
            'title' => 'Inventory Batch Report',
            'inventoryBatches' => $this->inventoryBatchData(),
            'printedAt' => now(),
        ])->setOptions(['defaultFont' => 'sans-serif'])
            ->setPaper('a3', 'landscape');

        return $pdf->stream();
    }

    public function exportToExcelInventoryBatch()
    {
        return Excel::download(
            new InventoryBatchReportExport($this->inventoryBatchData()),
            'InventoryBatch.xlsx'
        );
    }

    private function inventoryBatchData(): array
    {
        return StockBatch::query()
            ->with(['item.itemgroup', 'barangMasuk'])
            ->where('remaining_qty', '>', 0)
            ->orderBy('item_id')
            ->fefo()
            ->get()
            ->map(function (StockBatch $batch) {
                $source = $batch->barangMasuk?->docnum
                    ?? $batch->source_type.($batch->source_id ? ' #'.$batch->source_id : '');

                return [
                    'item_name' => $batch->item->name,
                    'item_group' => $batch->item->itemgroup?->code,
                    'uom' => $batch->item->uom,
                    'batch_no' => $batch->batch_no,
                    'source' => $source,
                    'received_date' => $batch->received_date?->format('Y-m-d'),
                    'expiry_date' => $batch->expiry_date?->format('Y-m-d'),
                    'initial_qty' => $batch->initial_qty,
                    'remaining_qty' => $batch->remaining_qty,
                    'unit_cost' => (float) $batch->unit_cost,
                    'batch_value' => (float) $batch->unit_cost * $batch->remaining_qty,
                    'status' => $batch->status,
                ];
            })
            ->all();
    }

    private function itemInventorySummaryQuery()
    {
        return Item::query()
            ->with('itemgroup')
            ->withSum([
                'stockBatches as available_stock' => fn ($query) => $query->available(),
            ], 'remaining_qty')
            ->withMin([
                'stockBatches as nearest_expiry_date' => fn ($query) => $query
                    ->available()
                    ->whereNotNull('expiry_date'),
            ], 'expiry_date')
            ->withCount([
                'stockBatches as active_batches_count' => fn ($query) => $query->available(),
            ]);
    }

    // Moving Avergage report
    public function movingAvgByItem(Request $request){
        // Retrieve the item ID from the request
        $item_id = $request->input('item_id');

        // Query the MovingAverage records based on the item ID and order by created_at in descending order
        $movingavgs = MovingAverage::where('itemSaldo_id', $item_id)
            ->orderBy('created_at', 'asc')
            ->with('item')
            ->get();
        $movingavgs = $this->applyCollectionSort(
            $movingavgs,
            $request,
            $this->movingAverageReportSortColumns()
        );

        return view('it_admin.report-movingavg-byitem-index', [
            'title' => 'Minimum Qty Report',
            'movingavgs' => $movingavgs,
        ]);
    }
    public function exportToExcelMovingAvgByItem()
    {
        return Excel::download(new MovingAvgByItemReportExport, 'MovingAverageByItem.xlsx');
    }

    private function itemReportSortColumns(): array
    {
        return [
            'id' => 'id',
            'name' => 'name',
            'item_group' => 'itemgroup.code',
            'uom' => 'uom',
            'price' => 'price',
            'nearest_expiry_date' => 'nearest_expiry_date',
            'available_stock' => 'available_stock',
            'active_batches' => 'active_batches_count',
            'min_qty' => 'min_qty',
            'status' => 'status',
            'created_at' => 'created_at',
            'updated_at' => 'updated_at',
        ];
    }

    private function barangMasukReportSortColumns(): array
    {
        return [
            'id' => 'id',
            'docnum' => 'docnum',
            'docdate' => 'docdate',
            'item' => 'item.name',
            'qty' => 'qty',
            'expdate' => 'expdate',
            'price' => 'price',
            'admin' => 'admin',
            'po_docnum' => 'po_docnum',
            'remarks' => 'remarks',
        ];
    }

    private function permintaanReportSortColumns(): array
    {
        return [
            'id' => 'id',
            'docnum' => 'docnum',
            'requester' => 'user.name',
            'docdate' => 'docdate',
            'duedate' => 'duedate',
            'item' => 'item.name',
            'qty' => 'qty',
            'openqty' => 'openqty',
            'price' => 'price',
            'remarks' => 'remarks',
        ];
    }

    private function pengeluaranReportSortColumns(): array
    {
        return [
            'id' => 'id',
            'docnum' => 'docnum',
            'status' => 'status',
            'admin' => 'admin',
            'requester' => 'requester_name',
            'branch' => 'requester.plant.name',
            'docdate' => 'docdate',
            'item' => 'item.name',
            'qty' => 'qty',
            'allocated_batches' => 'allocated_batch_summary',
            'price' => 'price',
            'remarks' => 'remarks',
        ];
    }

    private function selisihReportSortColumns(): array
    {
        return [
            'id' => 'id',
            'docnum' => 'docnum',
            'status' => 'status',
            'admin' => 'admin',
            'docdate' => 'docdate',
            'item' => 'item.name',
            'qty' => 'qty',
            'remarks' => 'remarks',
        ];
    }

    private function movingAverageReportSortColumns(): array
    {
        return [
            'item' => 'item.name',
            'qty_in' => 'qtyIn',
            'total_in' => 'totalIn',
            'doctype_in' => 'DocTypeIn',
            'docnum_in' => 'DocNumIn',
            'qty_out' => 'qtyOut',
            'total_out' => 'totalOut',
            'doctype_out' => 'DocTypeOut',
            'docnum_out' => 'DocNumOut',
            'qty_saldo' => 'qtySaldo',
            'total_saldo' => 'totalSaldo',
            'date' => 'docdate',
            'time' => 'created_at',
        ];
    }

    private function validateRequesterDateFilters(Request $request): array
    {
        return $request->validate([
            'fromDate' => ['required', 'date'],
            'toDate' => ['required', 'date', 'after_or_equal:fromDate'],
            'requester_id' => ['required', 'integer', 'exists:users,id'],
        ], [
            'toDate.after_or_equal' => 'Date To must be on or after Date From.',
        ]);
    }
}
