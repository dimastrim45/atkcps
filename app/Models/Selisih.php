<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Selisih extends Model
{
    use HasFactory;
    protected $fillable = [
        'item_id',
        'DocId',
        'docnum',
        'docdate',
        'qty',
        'batch_no',
        'expiry_date',
        'admin',
        'remarks',
        'status',
    ];

    public function item()
    {
        return $this->belongsTo(Item::class, 'item_id');
    }

    public function stockBatchMovements()
    {
        return $this->hasMany(StockBatchMovement::class, 'source_id')
            ->where('source_type', 'stock_adjustment');
    }
}
