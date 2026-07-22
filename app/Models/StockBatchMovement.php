<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class StockBatchMovement extends Model
{
    use HasFactory;

    protected $fillable = [
        'item_id',
        'stock_batch_id',
        'source_type',
        'source_id',
        'movement_type',
        'qty',
        'unit_cost',
    ];

    protected $casts = [
        'qty' => 'integer',
        'unit_cost' => 'decimal:2',
    ];

    public function item()
    {
        return $this->belongsTo(Item::class);
    }

    public function stockBatch()
    {
        return $this->belongsTo(StockBatch::class);
    }
}
