<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Item extends Model
{
    use HasFactory;

    protected $fillable = [
        'name',
        'itemgroup_id',
        'uom',
        'price',
        'expdate',
        'qty',
        'min_qty',
        'status',
    ];

    public function itemgroup(){
        return $this->belongsTo(ItemGroup::class);
    }

    public function barangmasuk(){
        return $this->hasMany(BarangMasuk::class);
    }

    public function permintaan(){
        return $this->hasMany(Permintaan::class);
    }

    public function pengeluaran(){
        return $this->hasMany(Pengeluaran::class);
    }

    public function selisih(){
        return $this->hasMany(Selisih::class);
    }

    public function stockBatches()
    {
        return $this->hasMany(StockBatch::class);
    }

    public function barangMasuks()
    {
        return $this->hasMany(BarangMasuk::class);
    }

    public function permintaans()
    {
        return $this->hasMany(Permintaan::class);
    }

    public function pengeluarans()
    {
        return $this->hasMany(Pengeluaran::class);
    }
}
