<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Pengeluaran extends Model
{
    use HasFactory;

    protected $fillable = [
        'permintaan_id',
        'DocId',
        'user_id',
        'requester_id',
        'requester_name',
        'admin',
        'item_id',
        'qty',
        'price',
        'subtotal',
        'expdate',
        'docnum',
        'docdate',
        'status',
        'remarks',
    ];

    public function item(){
        return $this->belongsTo(Item::class, 'item_id');
    }

    public function user(){
        return $this->belongsTo(User::class, 'user_id');
    }

    public function permintaan(){
        return $this->belongsTo(Permintaan::class, 'permintaan_id');
    }

    public function requester()
    {
        return $this->belongsTo(User::class, 'requester_id');
    }

    public function pengeluaranBatchAllocations()
    {
        return $this->hasMany(PengeluaranBatchAllocation::class);
    }

    public function batchAllocations()
    {
        return $this->pengeluaranBatchAllocations();
    }

    public function getAllocatedBatchSummaryAttribute(): string
    {
        return $this->pengeluaranBatchAllocations
            ->map(function (PengeluaranBatchAllocation $allocation) {
                $batch = $allocation->stockBatch;
                $batchNo = $batch->batch_no ?: 'No batch number';
                $expiry = $batch->expiry_date?->format('Y-m-d') ?? 'Non-expiring';

                return "{$batchNo} / {$expiry} / qty {$allocation->qty}";
            })
            ->implode('; ');
    }
}
