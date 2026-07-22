<?php

namespace App\Http\Controllers;

use App\Models\BarangMasuk;
use App\Models\Item;
use App\Models\MovingAverage;
use App\Models\StockBatch;
use Illuminate\Http\Request;
use App\Http\Requests\StoreBarangMasukRequest;
use App\Http\Requests\UpdateBarangMasukRequest;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\DB;
use Carbon\Carbon;
use App\Support\SortsIndexQueries;

class BarangMasukController extends Controller
{
    use SortsIndexQueries;

    /**
     * Display a listing of the resource.
     */
    public function index(Request $request)
    {
        $query = BarangMasuk::whereIn('id', function($query) {
            $query->selectRaw('MIN(id)')
                ->from('barang_masuks')
                ->groupBy('docnum');
        });
        $this->applyIndexSort($query, $request, [
            'id' => 'barang_masuks.id',
            'docnum' => 'barang_masuks.docnum',
            'admin' => 'barang_masuks.admin',
            'po_docnum' => 'barang_masuks.po_docnum',
            'docdate' => 'barang_masuks.docdate',
            'status' => 'barang_masuks.status',
            'remarks' => 'barang_masuks.remarks',
        ]);
        $barangmasuks = $query->paginate(20)->withQueryString();
        
        return view('it_admin.barang-masuk-index', [
            'title' => 'barangmasuks',
            'barangmasuks' => $barangmasuks,
        ]);
    }

    /**
     * Create a new Permintaan (Request) for a Barang (Item).
     *
     * This method retrieves all items with an "Active" status from the database
     * and passes them to the 'it_admin.barang-masuk-add' view for creating a new Permintaan.
     *
     * @return \Illuminate\View\View
     */
    public function create()
    {
        // Retrieve all items with an "Active" status
        $items = Item::where('status', 'active')->get();

        // Load the 'it_admin.barang-masuk-add' view with the filtered items
        return view('it_admin.barang-masuk-add', [
            'title' => 'barangmasukadd',
            "items" => $items,
        ]);
    }

    /**
     * Store a newly created resource in storage.
     */
    public function store(StoreBarangMasukRequest $request)
    {
        // dd($request);
        // Get the current year and month
        $currentYear = date('Y');
        $currentMonth = date('m');

        $latestBarangMasuk = BarangMasuk::orderBy('created_at', 'desc')->first();

        if ($latestBarangMasuk) {
            // Extract the current month and year from the created_at timestamp
            $storedMonth = date('m', strtotime($latestBarangMasuk->created_at));
            $storedYear = date('Y', strtotime($latestBarangMasuk->created_at));

            if ($currentYear != $storedYear || $currentMonth != $storedMonth) {
                // If the current month and year are different, reset DocId to 1
                $nextID = 1;
            } else {
                // Increment the maximum DocId within the current month and year by 1
                $nextID = $latestBarangMasuk->DocId + 1;
            }
        } else {
            // If there are no existing records, start with DocId 1
            $nextID = 1;
        }

        // Format the next ID as a three-digit string (e.g., 001)
        $formattedID = str_pad($nextID, 3, '0', STR_PAD_LEFT);

        // Loop through the items and insert them into the "barang_masuks" table
        $itemIds = $request->input('item_id');
        $prices = $request->input('price');
        $subtotals = $request->input('subtotal');
        $expDates = $request->input('expdate');
        $qtys = $request->input('qty');

        foreach ($itemIds as $key => $itemId) {
            // Create a new instance of the BarangMasuk model for each item
            $barangMasuk = new BarangMasuk();
            $barangMasuk->docnum = $currentYear . $currentMonth . $formattedID;
            $barangMasuk->DocId = $nextID;
            // Convert the docdate to the desired format (dd-mm-yyyy)
            $currentDate = Carbon::now()->format('Y-m-d');
            $barangMasuk->docdate = $currentDate;
            $barangMasuk->status = "Open";
            $barangMasuk->remarks = $request->input('remarks');
            $barangMasuk->admin = auth()->user()->name; // Assuming you're storing the admin's name
            $barangMasuk->po_docnum = $request->input('nomorpo'); // You may need to adjust this field

            // Set the item-specific data
            $barangMasuk->item_id = $itemId;
            $barangMasuk->qty = $qtys[$key];
            $barangMasuk->expdate = $expDates[$key];
            $barangMasuk->price = $prices[$key];
            $barangMasuk->subtotal = $subtotals[$key];

            // Save the current item to the database
            $barangMasuk->save();

            // Update the corresponding item in the "Item" table:
            // - Increment the quantity ("qty") by the quantity of the new "BarangMasuk."
            // - Update the expiration date ("expdate") with the new value.
            // - Calculate and set the average price by averaging the existing price and the new price.
            // - Save the changes to the "Item" model in the database.
            // $item = Item::find($itemId);
            // if ($item) {
            //     // Add the added quantity to the current "qty"
            //     $item->qty += $qtys[$key];
            //     $item->expdate = $expDates[$key];
            //     $averagePrice = ($item->price + $prices[$key]) / 2;
            //     $item->price = $averagePrice;
            //     $item->save();
            // }

            //below code is updating Moving Average
            // $lastMovingAverage = MovingAverage::where('itemSaldo_id', $barangmasukInstance->item_id)
            // ->latest('created_at')
            // ->first();

            // if ($lastMovingAverage) {
            //     $lastQtySaldo = $lastMovingAverage->qtySaldo;
            //     $lastTotalSaldo = $lastMovingAverage->totalSaldo;
            // } else {
            //     $lastQtySaldo = 0;
            //     $lastTotalSaldo = 0;
            // }

            // $movingAverage = new MovingAverage();
            // $movingAverage->itemIn_id = $itemId;
            // $movingAverage->qtyIn = $qtys[$key];
            // $movingAverage->totalIn = $subtotals[$key];
            // $movingAverage->DocTypeIn = $subtotals[$key];
            // $movingAverage->DocNumIn = $currentYear . $currentMonth . $formattedID;
            // $movingAverage->itemSaldo_id = $itemId;
            // $movingAverage->qtySaldo = $lastQtySaldo + $qtys[$key];
            // $movingAverage->totalSaldo = $lastTotalSaldo + $subtotals[$key];
            // $movingAverage->docdate = $currentDate;
            // $movingAverage->save();
        }

        // Redirect back or to a success page
        return redirect()->route('barangmasuks')->with('success', 'Barang Masuk Created.');
    }

    /**
     * Display the specified resource.
     */
    public function show(BarangMasuk $barangmasuk)
    {
        $barangmasukdoc = BarangMasuk::where('docnum', $barangmasuk->docnum)->get();

        // Format the date as dd-mm-yyyy using Carbon
        $docDate = Carbon::parse($barangmasukdoc->first()->docdate)->format('d-m-Y');

        return view('it_admin.barang-masuk-show', [
                    'title' => 'barangmasuk-show',
                    'barangmasuks' => $barangmasukdoc,
                    'docDate' => $docDate, // Pass the formatted date to the view
        ]);
    }

    /**
     * Show the form for editing the specified resource.
     */
    public function edit(BarangMasuk $barangMasuk)
    {
        //
    }

    /**
     * Update the specified resource in storage.
     */
    public function update(UpdateBarangMasukRequest $request, BarangMasuk $barangMasuk)
    {
        //
    }

    /**
     * Remove the specified resource from storage.
     */
    public function destroy(BarangMasuk $barangMasuk)
    {
        //
    }

    public function search(Request $request)
    {
        if ($request->ajax()) {
            $output = '';
            $query = $request->get('query');

            if ($query != '') {
                // Perform a search based on multiple columns
                $barangmasuks = BarangMasuk::where('docnum', 'like', '%' . $query . '%')
                    ->orWhere('admin', 'like', '%' . $query . '%')
                    ->orWhere('remarks', 'like', '%' . $query . '%')
                    ->orWhere('po_docnum', 'like', '%' . $query . '%')
                    ->get();
                // dd($barangmasuks);

                // $barangmasuks = $foundBarangmasuks->groupBy('docnum');
            } else {
                // If the query is empty, retrieve all BarangMasuk and paginate them
                $barangmasuks = BarangMasuk::whereIn('id', function($query) {
                    $query->selectRaw('MIN(id)')
                        ->from('barang_masuks')
                        ->groupBy('docnum');
                })->paginate(20);
            }

            foreach ($barangmasuks as $barangmasuk) {
                // Build the HTML for each row
                $output .= view('it_admin.barang-masuk-row')->with('barangmasuk', $barangmasuk)->render();
            }

            return $output;
        }
    }

    /**
     * Update the specified resource in storage.
     */
    public function cancel(Request $request, BarangMasuk $barangmasuk)
    {
        try {
            DB::transaction(function () use ($barangmasuk) {
                $lines = BarangMasuk::where('docnum', $barangmasuk->docnum)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get();

                if ($lines->isEmpty()) {
                    throw new \DomainException('No BarangMasuk found with the specified docnum.');
                }

                if ($lines->every(fn (BarangMasuk $line) => $line->status === 'Canceled')) {
                    return;
                }

                if ($lines->contains(fn (BarangMasuk $line) => $line->status !== 'Open')) {
                    throw new \DomainException('Only an Open Barang Masuk document can be cancelled here.');
                }

                foreach ($lines as $line) {
                    $line->update(['status' => 'Canceled']);
                }
            });
        } catch (\DomainException $exception) {
            return redirect(route('barangmasuks'))->with('error', $exception->getMessage());
        }

        return redirect(route('barangmasuks'))->with('success', 'BarangMasuk updated.');
    }

    public function approve(Request $request, BarangMasuk $barangmasuk)
    {
        try {
            DB::transaction(function () use ($barangmasuk) {
                $lines = BarangMasuk::where('docnum', $barangmasuk->docnum)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get();

                if ($lines->isEmpty()) {
                    throw new \DomainException('No BarangMasuk found with the specified docnum.');
                }

                if ($lines->every(fn (BarangMasuk $line) => $line->status === 'Approved')) {
                    throw new \DomainException('Barang Masuk has already been approved. No stock was added.');
                }

                if ($lines->contains(fn (BarangMasuk $line) => $line->status !== 'Open')) {
                    throw new \DomainException('Only an Open Barang Masuk document can be approved.');
                }

                foreach ($lines as $line) {
                    $item = Item::whereKey($line->item_id)->lockForUpdate()->firstOrFail();
                    [$lastQty, $lastTotal] = $this->lastValuation($item);
                    $newQty = $lastQty + (int) $line->qty;
                    $newTotal = $lastTotal + (float) $line->subtotal;
                    $batchNumber = $this->generateBatchNumber($line);

                    StockBatch::create([
                        'item_id' => $item->id,
                        'barang_masuk_id' => $line->id,
                        'source_type' => 'barang_masuk',
                        'source_id' => $line->id,
                        'batch_no' => $batchNumber,
                        'received_date' => $line->docdate,
                        'expiry_date' => $line->expdate,
                        'initial_qty' => $line->qty,
                        'remaining_qty' => $line->qty,
                        'unit_cost' => $line->price,
                        'status' => StockBatch::STATUS_ACTIVE,
                    ]);

                    MovingAverage::create([
                        'itemIn_id' => $item->id,
                        'qtyIn' => $line->qty,
                        'totalIn' => $line->subtotal,
                        'DocTypeIn' => 'Barang Masuk',
                        'DocNumIn' => $line->docnum,
                        'itemSaldo_id' => $item->id,
                        'qtySaldo' => $newQty,
                        'totalSaldo' => $newTotal,
                        'docdate' => now()->toDateString(),
                    ]);

                    $item->qty = (int) $item->qty + (int) $line->qty;
                    $item->price = $newQty > 0 ? $newTotal / $newQty : 0;
                    $item->save();
                    $line->update([
                        'batch_no' => $batchNumber,
                        'status' => 'Approved',
                    ]);
                }
            });
        } catch (\DomainException $exception) {
            return redirect(route('barangmasuks'))->with('error', $exception->getMessage());
        }

        return redirect(route('barangmasuks'))->with('success', 'BarangMasuk approved and stock batches created.');
    }

    public function cancellation(Request $request, BarangMasuk $barangmasuk)
    {
        try {
            DB::transaction(function () use ($barangmasuk) {
                $lines = BarangMasuk::where('docnum', $barangmasuk->docnum)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get();

                if ($lines->isEmpty()) {
                    throw new \DomainException('No BarangMasuk found with the specified docnum.');
                }

                if ($lines->every(fn (BarangMasuk $line) => $line->status === 'Canceled')) {
                    return;
                }

                if ($lines->contains(fn (BarangMasuk $line) => $line->status !== 'Approved')) {
                    throw new \DomainException('Only an Approved Barang Masuk document can use stock cancellation.');
                }

                $batches = StockBatch::whereIn('barang_masuk_id', $lines->pluck('id'))
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get()
                    ->keyBy('barang_masuk_id');

                foreach ($lines as $line) {
                    $batch = $batches->get($line->id);

                    if (! $batch || $batch->remaining_qty !== $batch->initial_qty) {
                        throw new \DomainException(
                            "Barang Masuk {$line->docnum} cannot be cancelled because one or more batches have been consumed."
                        );
                    }
                }

                foreach ($lines as $line) {
                    $batch = $batches->get($line->id);
                    $item = Item::whereKey($line->item_id)->lockForUpdate()->firstOrFail();
                    [$lastQty, $lastTotal] = $this->lastValuation($item);
                    $newQty = max(0, $lastQty - (int) $line->qty);
                    $newTotal = max(0, $lastTotal - (float) $line->subtotal);

                    MovingAverage::create([
                        'itemOut_id' => $item->id,
                        'qtyOut' => $line->qty,
                        'totalOut' => $line->subtotal,
                        'DocTypeOut' => 'Barang Masuk Cancellation',
                        'DocNumOut' => $line->docnum,
                        'itemSaldo_id' => $item->id,
                        'qtySaldo' => $newQty,
                        'totalSaldo' => $newTotal,
                        'docdate' => now()->toDateString(),
                    ]);

                    $batch->update([
                        'remaining_qty' => 0,
                        'status' => StockBatch::STATUS_CANCELLED,
                    ]);
                    $item->qty = max(0, (int) $item->qty - (int) $line->qty);
                    $item->price = $newQty > 0 ? $newTotal / $newQty : 0;
                    $item->save();
                    $line->update(['status' => 'Canceled']);
                }
            });
        } catch (\DomainException $exception) {
            return redirect(route('barangmasuks'))->with('error', $exception->getMessage());
        }

        return redirect(route('barangmasuks'))->with('success', 'BarangMasuk cancellation completed.');
    }

    private function lastValuation(Item $item): array
    {
        $lastMovingAverage = MovingAverage::where('itemSaldo_id', $item->id)
            ->latest('id')
            ->lockForUpdate()
            ->first();

        return $lastMovingAverage
            ? [(int) $lastMovingAverage->qtySaldo, (float) $lastMovingAverage->totalSaldo]
            : [(int) $item->qty, (float) $item->qty * (float) $item->price];
    }

    private function generateBatchNumber(BarangMasuk $line): string
    {
        return 'BM-'.$line->docnum.'-'.str_pad((string) $line->id, 6, '0', STR_PAD_LEFT);
    }
}
