<?php

namespace App\Http\Controllers;

use App\Models\Selisih;
use App\Models\Item;
use App\Models\MovingAverage;
use App\Models\StockBatch;
use App\Models\StockBatchMovement;
use App\Exceptions\InsufficientBatchStockException;
use App\Services\StockBatchAllocationService;
use App\Http\Requests\StoreSelisihRequest;
use App\Http\Requests\UpdateSelisihRequest;
use Carbon\Carbon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\ValidationException;
use App\Support\SortsIndexQueries;

class SelisihController extends Controller
{
    use SortsIndexQueries;

    /**
     * Display a listing of the resource.
     */
    public function index(Request $request)
    {
        $query = Selisih::whereIn('id', function($query) {
            $query->selectRaw('MIN(id)')
                ->from('selisihs')
                ->groupBy('docnum');
        });
        $this->applyIndexSort($query, $request, [
            'id' => 'selisihs.id',
            'docnum' => 'selisihs.docnum',
            'docdate' => 'selisihs.docdate',
            'admin' => 'selisihs.admin',
            'remarks' => 'selisihs.remarks',
            'status' => 'selisihs.status',
        ]);
        $selisihs = $query->paginate(20)->withQueryString();
        
        return view('it_admin.selisih-index', [
            'title' => 'selisihs',
            'selisihs' => $selisihs,
        ]);
    }

    /**
     * Show the form for creating a new resource.
     */
    public function create()
    {
        // Retrieve all items with an "Active" status
        $items = Item::where('status', 'active')->get();

        // Load the 'it_admin.barang-masuk-add' view with the filtered items
        return view('it_admin.selisih-add', [
            'title' => 'selisihadd',
            "items" => $items,
        ]);
    }

    /**
     * Store a newly created resource in storage.
     */
    public function store(StoreSelisihRequest $request)
    {
        //
        // dd($request);

        // Get the current year and month
        $currentYear = date('Y');
        $currentMonth = date('m');

        $latestSelisih = Selisih::orderBy('created_at', 'desc')->first();

        if ($latestSelisih) {
            // Extract the current month and year from the created_at timestamp
            $storedMonth = date('m', strtotime($latestSelisih->created_at));
            $storedYear = date('Y', strtotime($latestSelisih->created_at));

            if ($currentYear != $storedYear || $currentMonth != $storedMonth) {
                // If the current month and year are different, reset DocId to 1
                $nextID = 1;
            } else {
                // Increment the maximum DocId within the current month and year by 1
                $nextID = $latestSelisih->DocId + 1;
            }
        } else {
            // If there are no existing records, start with DocId 1
            $nextID = 1;
        }


        // Format the next ID as a three-digit string (e.g., 001)
        $formattedID = str_pad($nextID, 3, '0', STR_PAD_LEFT);

        // Loop through the items and insert them into the "barang_masuks" table
        $itemIds = $request->input('item_id');
        $qtys = $request->input('qty');
        $batchNumbers = $request->input('batch_no', []);
        $expiryDates = $request->input('expiry_date', []);

        foreach ($itemIds as $key => $itemId) {
            // Create a new instance of the selisih model for each item
            $selisih = new Selisih();
            $selisih->docnum = $currentYear . $currentMonth . $formattedID;
            $selisih->DocId = $nextID;
            // Convert the docdate to the desired format (dd-mm-yyyy)
            $currentDate = Carbon::now()->format('Y-m-d');
            $selisih->docdate = $currentDate;
            $selisih->remarks = $request->input('remarks');
            $selisih->admin = auth()->user()->name; // Assuming you're storing the admin's name
            $selisih->status = 'Open';

            // Set the item-specific data
            $selisih->item_id = $itemId;
            $selisih->qty = $qtys[$key];
            $selisih->batch_no = $batchNumbers[$key] ?? null;
            $selisih->expiry_date = $expiryDates[$key] ?? null;

            // Save the current item to the database
            $selisih->save();
        }

        // Redirect back or to a success page
        return redirect()->route('selisihs')->with('success', 'Selisih Item Created');
    }

    /**
     * Display the specified resource.
     */
    public function show(Selisih $selisih)
    {
        //
        // dd($selisih);
        
    }

    /**
     * Show the form for editing the specified resource.
     */
    public function edit(Selisih $selisih)
    {
        //
        $selisihdoc = Selisih::where('docnum', $selisih->docnum)->get();
        $items = Item::where('status', 'active')->get();

        return view('it_admin.selisih-edit', [
                    'title' => 'selisih-edit',
                    'selisihs' => $selisihdoc,
                    'items' => $items,
        ]);
    }

    /**
     * Update the specified resource in storage.
     */
    public function update(UpdateSelisihRequest $request, Selisih $selisih)
    {
        $lineIds = $request->input('selisih_id', []);
        $itemIds = $request->input('item_id');
        $qtys = $request->input('qty');
        $batchNumbers = $request->input('batch_no', []);
        $expiryDates = $request->input('expiry_date', []);

        DB::transaction(function () use (
            $selisih,
            $lineIds,
            $itemIds,
            $qtys,
            $batchNumbers,
            $expiryDates,
            $request
        ) {
            $documentLines = Selisih::where('docnum', $selisih->docnum)
                ->lockForUpdate()
                ->get();

            if ($documentLines->isEmpty()
                || $documentLines->contains(fn (Selisih $line) => $line->status !== 'Open')) {
                throw ValidationException::withMessages([
                    'selisih_id' => 'Only an Open Selisih document can be edited.',
                ]);
            }

            $existingLines = $documentLines->keyBy('id');
            $keptIds = collect();

            foreach ($itemIds as $index => $itemId) {
                $lineId = isset($lineIds[$index]) && $lineIds[$index] !== '' ? (int) $lineIds[$index] : null;
                $line = $lineId ? $existingLines->get($lineId) : null;

                if ($lineId && ! $line) {
                    throw ValidationException::withMessages(['selisih_id' => 'Invalid Selisih line.']);
                }

                $values = [
                    'item_id' => $itemId,
                    'qty' => $qtys[$index],
                    'batch_no' => $batchNumbers[$index] ?? null,
                    'expiry_date' => $expiryDates[$index] ?? null,
                    'remarks' => $request->input('remarks'),
                ];

                if ($line) {
                    $line->update($values);
                    $keptIds->push($line->id);
                } else {
                    $created = Selisih::create(array_merge($values, [
                        'DocId' => $selisih->DocId,
                        'docnum' => $selisih->docnum,
                        'docdate' => $selisih->docdate,
                        'admin' => $selisih->admin,
                        'status' => 'Open',
                    ]));
                    $keptIds->push($created->id);
                }
            }

            $existingLines->whereNotIn('id', $keptIds)->each->delete();
        });
        
        return redirect(route('selisihs'))->with('success', 'Selisih stock updated');
    }

    /**
     * Remove the specified resource from storage.
     */
    public function destroy(Selisih $selisih)
    {
        //
    }

    /**
     * Update the specified resource in storage.
     */
    public function reject(Request $request, Selisih $selisih)
    {
        try {
            DB::transaction(function () use ($selisih) {
                $lines = Selisih::where('docnum', $selisih->docnum)->lockForUpdate()->get();

                if ($lines->every(fn (Selisih $line) => $line->status === 'Rejected')) {
                    return;
                }

                if ($lines->contains(fn (Selisih $line) => $line->status !== 'Open')) {
                    throw new \DomainException('Only an Open Selisih document can be rejected.');
                }

                foreach ($lines as $line) {
                    $line->update(['status' => 'Rejected']);
                }
            });
        } catch (\DomainException $exception) {
            return redirect(route('selisihs'))->with('error', $exception->getMessage());
        }

        return redirect(route("selisihs"))->with('success', 'Selisih updated.');
    }

    /**
     * Update the specified resource in storage.
     */
    public function approve(Request $request, Selisih $selisih, StockBatchAllocationService $batchService)
    {
        try {
            DB::transaction(function () use ($selisih, $batchService) {
                $lines = Selisih::where('docnum', $selisih->docnum)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get();

                if ($lines->every(fn (Selisih $line) => $line->status === 'Approved')) {
                    throw new \DomainException('Selisih has already been approved. No stock was changed.');
                }

                if ($lines->contains(fn (Selisih $line) => $line->status !== 'Open')) {
                    throw new \DomainException('Only an Open Selisih document can be approved.');
                }

                foreach ($lines as $line) {
                    $item = Item::whereKey($line->item_id)->lockForUpdate()->firstOrFail();
                    $qty = (int) $line->qty;
                    [$lastQty, $lastTotal] = $this->lastValuation($item);
                    $newQty = $lastQty + $qty;

                    if ($qty > 0) {
                        $batch = StockBatch::create([
                            'item_id' => $item->id,
                            'barang_masuk_id' => null,
                            'source_type' => 'stock_adjustment',
                            'source_id' => $line->id,
                            'batch_no' => $line->batch_no,
                            'received_date' => $line->docdate,
                            'expiry_date' => $line->expiry_date,
                            'initial_qty' => $qty,
                            'remaining_qty' => $qty,
                            'unit_cost' => 0,
                            'status' => StockBatch::STATUS_ACTIVE,
                        ]);

                        StockBatchMovement::create([
                            'item_id' => $item->id,
                            'stock_batch_id' => $batch->id,
                            'source_type' => 'stock_adjustment',
                            'source_id' => $line->id,
                            'movement_type' => 'in',
                            'qty' => $qty,
                            'unit_cost' => 0,
                        ]);
                    } else {
                        $batchService->consumeForAdjustment($item, abs($qty), $line);
                    }

                    MovingAverage::create([
                        'itemIn_id' => $qty > 0 ? $item->id : null,
                        'qtyIn' => $qty > 0 ? $qty : null,
                        'totalIn' => null,
                        'DocTypeIn' => $qty > 0 ? 'Selisih' : null,
                        'DocNumIn' => $qty > 0 ? $line->docnum : null,
                        'itemOut_id' => $qty < 0 ? $item->id : null,
                        'qtyOut' => $qty < 0 ? abs($qty) : null,
                        'totalOut' => null,
                        'DocTypeOut' => $qty < 0 ? 'Selisih' : null,
                        'DocNumOut' => $qty < 0 ? $line->docnum : null,
                        'itemSaldo_id' => $item->id,
                        'qtySaldo' => $newQty,
                        'totalSaldo' => $lastTotal,
                        'docdate' => now()->toDateString(),
                    ]);

                    $item->qty = (int) $item->qty + $qty;
                    $item->price = $newQty > 0 ? $lastTotal / $newQty : 0;
                    $item->save();
                    $line->update(['status' => 'Approved']);
                }
            });
        } catch (InsufficientBatchStockException $exception) {
            throw ValidationException::withMessages(['qty' => $exception->getMessage()]);
        } catch (\DomainException $exception) {
            return redirect(route('selisihs'))->with('error', $exception->getMessage());
        }

        return redirect(route('selisihs'))->with('success', 'Selisih updated.');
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


}
