<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('stock_batch_movements', function (Blueprint $table) {
            $table->id();
            $table->foreignId('item_id')->constrained()->restrictOnDelete();
            $table->foreignId('stock_batch_id')->constrained('stock_batches')->restrictOnDelete();
            $table->string('source_type');
            $table->unsignedBigInteger('source_id');
            $table->string('movement_type');
            $table->unsignedInteger('qty');
            $table->decimal('unit_cost', 15, 2);
            $table->timestamps();

            $table->unique(
                ['stock_batch_id', 'source_type', 'source_id', 'movement_type'],
                'sbm_source_batch_type_unique'
            );
            $table->index(['source_type', 'source_id'], 'sbm_source_idx');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('stock_batch_movements');
    }
};
