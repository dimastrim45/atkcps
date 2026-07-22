<?php

namespace App\Http\Controllers;

use App\Models\StockBatch;

class StockBatchController extends Controller
{
    public function index()
    {
        $batches = StockBatch::query()
            ->with(['item', 'barangMasuk'])
            ->orderBy('item_id')
            ->fefo()
            ->paginate(30);

        return view('it_admin.stock-batches-index', [
            'title' => 'stock-batches',
            'batches' => $batches,
        ]);
    }
}
