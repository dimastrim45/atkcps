<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class StockBatch extends Model
{
    use HasFactory;

    public const STATUS_ACTIVE = 'active';
    public const STATUS_DEPLETED = 'depleted';
    public const STATUS_QUARANTINED = 'quarantined';
    public const STATUS_CANCELLED = 'cancelled';

    protected $fillable = [
        'item_id',
        'barang_masuk_id',
        'source_type',
        'source_id',
        'batch_no',
        'received_date',
        'expiry_date',
        'initial_qty',
        'remaining_qty',
        'unit_cost',
        'status',
    ];

    protected $casts = [
        'received_date' => 'date',
        'expiry_date' => 'date',
        'initial_qty' => 'integer',
        'remaining_qty' => 'integer',
        'unit_cost' => 'decimal:2',
    ];

    public function item()
    {
        return $this->belongsTo(Item::class);
    }

    public function barangMasuk()
    {
        return $this->belongsTo(BarangMasuk::class);
    }

    public function pengeluaranBatchAllocations()
    {
        return $this->hasMany(PengeluaranBatchAllocation::class);
    }

    public function movements()
    {
        return $this->hasMany(StockBatchMovement::class);
    }

    public function scopeAvailable(Builder $query, ?string $asOfDate = null): Builder
    {
        $asOfDate ??= now()->toDateString();

        return $query
            ->where('status', self::STATUS_ACTIVE)
            ->where('remaining_qty', '>', 0)
            ->where(function (Builder $query) use ($asOfDate) {
                $query->whereNull('expiry_date')
                    ->orWhere('expiry_date', '>=', $asOfDate);
            });
    }

    public function scopeFefo(Builder $query): Builder
    {
        return $query
            ->orderByRaw('CASE WHEN expiry_date IS NULL THEN 1 ELSE 0 END')
            ->orderBy('expiry_date')
            ->orderBy('received_date')
            ->orderBy('id');
    }
}
