<?php

namespace App\Http\Controllers;

use App\Models\StockBatch;
use App\Models\Item;
use App\Support\SortsIndexQueries;
use Illuminate\Http\Request;

class StockBatchController extends Controller
{
    use SortsIndexQueries;

    public function index(Request $request)
    {
        $perPageOptions = [10, 20, 30, 50, 100];
        $perPage = (int) $request->query('per_page', 30);
        $perPage = in_array($perPage, $perPageOptions, true) ? $perPage : 30;

        $query = StockBatch::query()->with(['item', 'barangMasuk']);
        $this->applyIndexSort($query, $request, [
            'id' => 'stock_batches.id',
            'item' => fn ($query, $direction) => $query->orderBy(
                Item::select('name')->whereColumn('items.id', 'stock_batches.item_id'),
                $direction
            ),
            'batch_no' => 'stock_batches.batch_no',
            'source' => fn ($query, $direction) => $query->orderByRaw(
                'COALESCE((SELECT docnum FROM barang_masuks WHERE barang_masuks.id = stock_batches.barang_masuk_id), stock_batches.source_type) '.$direction
            ),
            'received_date' => 'stock_batches.received_date',
            'expiry_date' => 'stock_batches.expiry_date',
            'initial_qty' => 'stock_batches.initial_qty',
            'remaining_qty' => 'stock_batches.remaining_qty',
            'status' => 'stock_batches.status',
        ], 'item');
        $batches = $query->paginate($perPage)->withQueryString();

        return view('it_admin.stock-batches-index', [
            'title' => 'stock-batches',
            'batches' => $batches,
            'perPage' => $perPage,
            'perPageOptions' => $perPageOptions,
        ]);
    }
}
