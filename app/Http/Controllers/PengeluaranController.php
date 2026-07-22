<?php

namespace App\Http\Controllers;

use App\Models\Pengeluaran;
use App\Models\Permintaan;
use App\Models\Item;
use App\Models\MovingAverage;
use App\Models\PengeluaranBatchAllocation;
use App\Models\StockBatch;
use App\Exceptions\InsufficientBatchStockException;
use App\Services\StockBatchAllocationService;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\ValidationException;
use Carbon\Carbon;
use App\Http\Requests\StorePengeluaranRequest;
use App\Http\Requests\UpdatePengeluaranRequest;
use App\Models\Plant;
use App\Support\SortsIndexQueries;


class PengeluaranController extends Controller
{
    use SortsIndexQueries;

    /**
     * Display a listing of the resource.
     */
    public function index(Request $request)
    {
        $user = auth()->user();
        if ($user->license !== 'staff') {
            $query = Pengeluaran::whereIn('id', function($query) {
                $query->selectRaw('MIN(id)')
                    ->from('pengeluarans')
                    ->groupBy('docnum');
            });
        } else {
            $query = Pengeluaran::whereIn('id', function($query) use ($user) {
                $query->selectRaw('MIN(id)')
                    ->from('pengeluarans')
                    ->where('requester_id', $user->id)
                    ->groupBy('docnum');
            });
        }

        $query->with('requester.plant');
        $this->applyIndexSort($query, $request, [
            'id' => 'pengeluarans.id',
            'docnum' => 'pengeluarans.docnum',
            'admin' => 'pengeluarans.admin',
            'requester' => 'pengeluarans.requester_name',
            'docdate' => 'pengeluarans.docdate',
            'branch' => fn ($query, $direction) => $query->orderBy(
                Plant::select('plants.name')
                    ->join('users', 'users.plant_id', '=', 'plants.id')
                    ->whereColumn('users.id', 'pengeluarans.requester_id')
                    ->limit(1),
                $direction
            ),
            'status' => 'pengeluarans.status',
        ]);
        $pengeluarans = $query->paginate(20)->withQueryString();

        return view('it_admin.pengeluaran-index', [
            'title' => 'pengeluarans',
            'pengeluarans' => $pengeluarans,
        ]);
    }

    /**
     * Show the form for creating a new resource.
     */
    public function create(Request $request)
    {
        $permintaanDocnum = $request->input('permintaan_docnum');

        // Retrieve all Permintaan records where docnum matches $permintaanDocnum
        $permintaans = Permintaan::where('docnum', $permintaanDocnum)
            ->with(['item', 'user.plant'])
            ->get();

        $availableByItem = StockBatch::query()
            ->whereIn('item_id', $permintaans->pluck('item_id'))
            ->available()
            ->selectRaw('item_id, SUM(remaining_qty) as available_qty')
            ->groupBy('item_id')
            ->pluck('available_qty', 'item_id');

        $permintaans->each(function (Permintaan $permintaan) use ($availableByItem) {
            $permintaan->item->setAttribute(
                'available_batch_qty',
                (int) ($availableByItem[$permintaan->item_id] ?? 0)
            );
        });

        // dd($pengeluarans);

        if ($permintaans->isEmpty()) {
            // Handle the case where no matching Permintaan records were found.
            // You might want to display an error message or perform other actions.
            return redirect()->back()->with('error', 'No Permintaan records found for the given docnum.');
        }

        // Check if any Permintaan has the 'Rejected' status
        if ($permintaans->contains('status', 'Rejected')) {
            return redirect()->back()->with('error', 'Permintaan is rejected.');
        }

        elseif ($permintaans->contains('status', 'Closed')) {
            return redirect()->back()->with('error', 'Permintaan is closed.');
        }

        return view('it_admin.pengeluaran-add', [
            'title' => 'pengeluaranadd',
            'permintaans' => $permintaans, // Pass the Permintaan collection to the view
        ]);
    }

    /**
     * Store a newly created resource in storage.
     */
    public function store(StorePengeluaranRequest $request, StockBatchAllocationService $batchService)
    {
        try {
            DB::transaction(function () use ($request, $batchService) {
                $now = now();
                $latest = Pengeluaran::query()->latest('id')->lockForUpdate()->first();
                $nextId = $latest && $latest->created_at->format('Ym') === $now->format('Ym')
                    ? $latest->DocId + 1
                    : 1;
                $docnum = $now->format('Ym').str_pad($nextId, 3, '0', STR_PAD_LEFT);
                $permintaanDocnum = $request->string('permintaan_docnum')->toString();
                $requestedPermintaanIds = collect($request->input('permintaan_id'))->map(fn ($id) => (int) $id);
                $permintaans = Permintaan::query()
                    ->whereIn('id', $requestedPermintaanIds)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get()
                    ->keyBy('id');

                foreach ($request->input('item_id') as $index => $submittedItemId) {
                    $qty = (int) $request->input("qty.{$index}");
                    $permintaanId = (int) $request->input("permintaan_id.{$index}");
                    $permintaan = $permintaans->get($permintaanId);

                    if (! $permintaan
                        || $permintaan->docnum !== $permintaanDocnum
                        || $permintaan->item_id !== (int) $submittedItemId
                        || $permintaan->status !== 'Open') {
                        throw ValidationException::withMessages([
                            "item_id.{$index}" => 'The selected Permintaan line is not open or does not match this item.',
                        ]);
                    }

                    if ($qty > (int) $permintaan->openqty) {
                        throw ValidationException::withMessages([
                            "qty.{$index}" => "Quantity exceeds Permintaan open quantity ({$permintaan->openqty}).",
                        ]);
                    }

                    $item = Item::whereKey($permintaan->item_id)->lockForUpdate()->firstOrFail();
                    $price = (float) $item->price;
                    $subtotal = $price * $qty;

                    $pengeluaran = Pengeluaran::create([
                        'docnum' => $docnum,
                        'docdate' => $now->toDateString(),
                        'DocId' => $nextId,
                        'user_id' => auth()->id(),
                        'admin' => auth()->user()->name,
                        'status' => 'Open',
                        'remarks' => $request->input('remarks'),
                        'requester_id' => $permintaan->user_id,
                        'requester_name' => $permintaan->requester,
                        'item_id' => $item->id,
                        'qty' => $qty,
                        'expdate' => null,
                        'price' => $price,
                        'subtotal' => $subtotal,
                        'permintaan_id' => $permintaan->id,
                    ]);

                    $batchService->allocate($item, $qty, $pengeluaran);
                    [$lastQty, $lastTotal] = $this->lastValuation($item);

                    MovingAverage::create([
                        'itemOut_id' => $item->id,
                        'qtyOut' => $qty,
                        'totalOut' => $subtotal,
                        'DocTypeOut' => 'Barang Keluar',
                        'DocNumOut' => $docnum,
                        'itemSaldo_id' => $item->id,
                        'qtySaldo' => $lastQty - $qty,
                        'totalSaldo' => $lastTotal - $subtotal,
                        'docdate' => $now->toDateString(),
                    ]);

                    $item->qty = (int) $item->qty - $qty;
                    $item->save();
                    $permintaan->openqty = (int) $permintaan->openqty - $qty;
                    $permintaan->save();
                }

                $allClosed = Permintaan::where('docnum', $permintaanDocnum)
                    ->lockForUpdate()
                    ->get()
                    ->every(fn (Permintaan $line) => (int) $line->openqty === 0);

                if ($allClosed) {
                    Permintaan::where('docnum', $permintaanDocnum)->update(['status' => 'Closed']);
                }
            });
        } catch (InsufficientBatchStockException $exception) {
            throw ValidationException::withMessages([
                'qty' => $exception->getMessage(),
            ]);
        }

        return redirect()->route('pengeluarans')->with('success', 'Pengeluaran Barang Created');
    }

    /**
     * Display the specified resource.
     */
    public function show(Pengeluaran $pengeluaran)
    {
        //
        $pengeluarandoc = Pengeluaran::where('docnum', $pengeluaran->docnum)
            ->with(['item', 'permintaan', 'pengeluaranBatchAllocations.stockBatch'])
            ->get();

        // Format the date as dd-mm-yyyy using Carbon
        $docDate = Carbon::parse($pengeluarandoc->first()->docdate)->format('d-m-Y');

        return view('it_admin.pengeluaran-show', [
                    'title' => 'pengeluaran-show',
                    'pengeluarans' => $pengeluarandoc,
                    'docDate' => $docDate,
        ]);
    }

    /**
     * Show the form for editing the specified resource.
     */
    public function edit(Pengeluaran $pengeluaran)
    {
        //
    }

    /**
     * Update the specified resource in storage.
     */
    public function update(UpdatePengeluaranRequest $request, Pengeluaran $pengeluaran)
    {
        //
    }

    /**
     * Remove the specified resource from storage.
     */
    public function destroy(Pengeluaran $pengeluaran)
    {
        //
    }

    /**
     * Update the specified resource in storage.
     */
    public function cancel(Request $request, Pengeluaran $pengeluaran)
    {
        try {
            DB::transaction(function () use ($pengeluaran) {
                $lines = Pengeluaran::where('docnum', $pengeluaran->docnum)
                    ->orderBy('id')
                    ->lockForUpdate()
                    ->get();

                if ($lines->isEmpty()) {
                    throw new \DomainException('No Pengeluaran found with the specified docnum.');
                }

                if ($lines->every(fn (Pengeluaran $line) => $line->status === 'Canceled')) {
                    return;
                }

                if ($lines->contains(fn (Pengeluaran $line) => $line->status === 'Canceled')) {
                    throw new \DomainException('Pengeluaran has a partially cancelled state and requires review.');
                }

                foreach ($lines as $line) {
                    $allocations = PengeluaranBatchAllocation::where('pengeluaran_id', $line->id)
                        ->orderBy('id')
                        ->lockForUpdate()
                        ->get();

                    if ((int) $allocations->sum('qty') !== (int) $line->qty) {
                        throw new \DomainException(
                            "Pengeluaran {$line->docnum} has no complete batch allocation and cannot be safely cancelled."
                        );
                    }

                    foreach ($allocations as $allocation) {
                        $batch = StockBatch::whereKey($allocation->stock_batch_id)->lockForUpdate()->firstOrFail();
                        $batch->remaining_qty += $allocation->qty;

                        if ($batch->status === StockBatch::STATUS_DEPLETED) {
                            $batch->status = StockBatch::STATUS_ACTIVE;
                        }

                        $batch->save();
                    }

                    $item = Item::whereKey($line->item_id)->lockForUpdate()->firstOrFail();
                    $permintaan = Permintaan::whereKey($line->permintaan_id)->lockForUpdate()->first();
                    [$lastQty, $lastTotal] = $this->lastValuation($item);
                    $newQty = $lastQty + (int) $line->qty;
                    $newTotal = $lastTotal + (float) $line->subtotal;

                    MovingAverage::create([
                        'itemIn_id' => $item->id,
                        'qtyIn' => $line->qty,
                        'totalIn' => $line->subtotal,
                        'DocTypeIn' => 'Barang Keluar Cancellation',
                        'DocNumIn' => $line->docnum,
                        'itemSaldo_id' => $item->id,
                        'qtySaldo' => $newQty,
                        'totalSaldo' => $newTotal,
                        'docdate' => now()->toDateString(),
                    ]);

                    $item->qty = (int) $item->qty + (int) $line->qty;
                    $item->price = $newQty > 0 ? $newTotal / $newQty : 0;
                    $item->save();

                    if ($permintaan) {
                        $permintaan->openqty = min(
                            (int) $permintaan->qty,
                            (int) $permintaan->openqty + (int) $line->qty
                        );
                        $permintaan->status = 'Open';
                        $permintaan->save();
                    }

                    $line->update(['status' => 'Canceled']);
                }
            });
        } catch (\DomainException $exception) {
            return redirect(route('pengeluarans'))->with('error', $exception->getMessage());
        }

        return redirect(route('pengeluarans'))->with('success', 'Pengeluaran cancellation completed.');
    }


    /**
     * Update the specified resource in storage.
     */
    public function released(Request $request, Pengeluaran $pengeluaran)
    {
        $updated = Pengeluaran::where('docnum', $pengeluaran->docnum)
            ->where('status', 'Open')
            ->update(['status' => 'Released']);

        if ($updated === 0) {
            return redirect(route('pengeluarans'))
                ->with('error', 'Only an Open Pengeluaran can be released.');
        }

        return redirect(route("pengeluarans"))->with('success', 'Pengeluaran updated.');
    }

    public function search(Request $request)
    {
        if ($request->ajax()) {
            $output = '';
            $query = $request->get('query');
            $user = auth()->user();
    
            if ($user->license !== 'staff') {
                $pengeluarans = Pengeluaran::where('docnum', 'like', '%' . $query . '%')
                    ->orWhere('admin', 'like', '%' . $query . '%')
                    ->orWhere('requester_name', 'like', '%' . $query . '%')
                    ->orWhere('remarks', 'like', '%' . $query . '%')
                    ->get();
            } else {
                $pengeluarans = Pengeluaran::where('docnum', 'like', '%' . $query . '%')
                    ->where('requester_id', $user->id)
                    ->orWhere('admin', 'like', '%' . $query . '%')
                    ->orWhere('requester_name', 'like', '%' . $query . '%')
                    ->orWhere('remarks', 'like', '%' . $query . '%')
                    ->get();
            }
    
            foreach ($pengeluarans as $pengeluaran) {
                $output .= view('it_admin.pengeluaran-row')->with('pengeluaran', $pengeluaran)->render();
            }
    
            return $output;
        }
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
