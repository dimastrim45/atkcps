<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class PengeluaranBatchAllocation extends Model
{
    use HasFactory;

    protected $fillable = [
        'pengeluaran_id',
        'stock_batch_id',
        'qty',
        'unit_cost',
    ];

    protected $casts = [
        'qty' => 'integer',
        'unit_cost' => 'decimal:2',
    ];

    public function pengeluaran()
    {
        return $this->belongsTo(Pengeluaran::class);
    }

    public function stockBatch()
    {
        return $this->belongsTo(StockBatch::class);
    }
}
