<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        $this->changePriceNullability(true);
    }

    public function down(): void
    {
        DB::table('items')->whereNull('price')->update(['price' => 0]);

        $this->changePriceNullability(false);
    }

    private function changePriceNullability(bool $nullable): void
    {
        if (DB::connection()->getDriverName() === 'sqlite') {
            $this->rebuildSqliteItemsTable($nullable);

            return;
        }

        $nullClause = $nullable ? 'NULL' : 'NOT NULL';

        DB::statement("ALTER TABLE items MODIFY price DECIMAL(10, 2) {$nullClause}");
    }

    private function rebuildSqliteItemsTable(bool $nullable): void
    {
        Schema::disableForeignKeyConstraints();
        DB::statement('PRAGMA legacy_alter_table = ON');

        try {
            DB::transaction(function () use ($nullable) {
                Schema::rename('items', 'items_price_nullable_old');

                Schema::create('items', function (Blueprint $table) use ($nullable) {
                    $table->id();
                    $table->foreignId('itemgroup_id');
                    $table->string('name');
                    $table->string('uom');
                    $price = $table->decimal('price', 10, 2);

                    if ($nullable) {
                        $price->nullable();
                    }

                    $table->date('expdate')->nullable();
                    $table->integer('qty')->nullable()->default(0);
                    $table->integer('min_qty')->nullable()->default(0);
                    $table->string('status');
                    $table->timestamps();
                });

                DB::statement(
                    'INSERT INTO items (id, itemgroup_id, name, uom, price, expdate, qty, min_qty, status, created_at, updated_at)
                     SELECT id, itemgroup_id, name, uom, price, expdate, qty, min_qty, status, created_at, updated_at
                     FROM items_price_nullable_old'
                );

                Schema::drop('items_price_nullable_old');
            });
        } finally {
            DB::statement('PRAGMA legacy_alter_table = OFF');
            Schema::enableForeignKeyConstraints();
        }
    }
};
