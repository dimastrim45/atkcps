<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('stock_batches', function (Blueprint $table) {
            $table->id();
            $table->foreignId('item_id')->constrained()->restrictOnDelete();
            $table->foreignId('barang_masuk_id')->nullable()->constrained('barang_masuks')->nullOnDelete();
            $table->string('source_type');
            $table->unsignedBigInteger('source_id')->nullable();
            $table->string('batch_no')->nullable();
            $table->date('received_date');
            $table->date('expiry_date')->nullable();
            $table->unsignedInteger('initial_qty');
            $table->unsignedInteger('remaining_qty');
            $table->decimal('unit_cost', 15, 2);
            $table->string('status')->default('active');
            $table->timestamps();

            $table->unique('barang_masuk_id', 'sb_barang_masuk_unique');
            $table->unique(['source_type', 'source_id'], 'sb_source_unique');
            $table->index(['item_id', 'status', 'expiry_date'], 'sb_item_status_expiry_idx');
            $table->index(['item_id', 'remaining_qty'], 'sb_item_remaining_idx');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('stock_batches');
    }
};
