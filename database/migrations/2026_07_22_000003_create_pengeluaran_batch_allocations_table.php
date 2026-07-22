<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('pengeluaran_batch_allocations', function (Blueprint $table) {
            $table->id();
            $table->foreignId('pengeluaran_id')->constrained('pengeluarans')->cascadeOnDelete();
            $table->foreignId('stock_batch_id')->constrained('stock_batches')->restrictOnDelete();
            $table->unsignedInteger('qty');
            $table->decimal('unit_cost', 15, 2);
            $table->timestamps();

            $table->unique(['pengeluaran_id', 'stock_batch_id'], 'pba_line_batch_unique');
            $table->index('stock_batch_id', 'pba_batch_idx');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('pengeluaran_batch_allocations');
    }
};
