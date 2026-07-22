<?php

namespace App\Services;

use App\Exceptions\InsufficientBatchStockException;
use App\Models\Item;
use App\Models\Pengeluaran;
use App\Models\PengeluaranBatchAllocation;
use App\Models\Selisih;
use App\Models\StockBatch;
use App\Models\StockBatchMovement;
use Illuminate\Support\Collection;

class StockBatchAllocationService
{
    public function allocate(Item $item, int $requestedQty, Pengeluaran $pengeluaran): Collection
    {
        $batches = $this->lockedEligibleBatches($item, $requestedQty);
        $remaining = $requestedQty;
        $allocations = collect();

        foreach ($batches as $batch) {
            if ($remaining === 0) {
                break;
            }

            $allocatedQty = min($remaining, $batch->remaining_qty);
            $allocation = PengeluaranBatchAllocation::create([
                'pengeluaran_id' => $pengeluaran->id,
                'stock_batch_id' => $batch->id,
                'qty' => $allocatedQty,
                'unit_cost' => $batch->unit_cost,
            ]);

            $this->consumeBatch($batch, $allocatedQty);
            $remaining -= $allocatedQty;
            $allocations->push($allocation);
        }

        return $allocations;
    }

    public function consumeForAdjustment(Item $item, int $requestedQty, Selisih $selisih): Collection
    {
        $batches = $this->lockedEligibleBatches($item, $requestedQty);
        $remaining = $requestedQty;
        $movements = collect();

        foreach ($batches as $batch) {
            if ($remaining === 0) {
                break;
            }

            $allocatedQty = min($remaining, $batch->remaining_qty);
            $movement = StockBatchMovement::create([
                'item_id' => $item->id,
                'stock_batch_id' => $batch->id,
                'source_type' => 'stock_adjustment',
                'source_id' => $selisih->id,
                'movement_type' => 'out',
                'qty' => $allocatedQty,
                'unit_cost' => $batch->unit_cost,
            ]);

            $this->consumeBatch($batch, $allocatedQty);
            $remaining -= $allocatedQty;
            $movements->push($movement);
        }

        return $movements;
    }

    public function availableQuantity(Item|int $item): int
    {
        $itemId = $item instanceof Item ? $item->id : $item;

        return (int) StockBatch::query()
            ->where('item_id', $itemId)
            ->available()
            ->sum('remaining_qty');
    }

    public function synchronizeItemQuantity(Item $item): int
    {
        $quantity = $this->availableQuantity($item);
        $item->qty = $quantity;
        $item->save();

        return $quantity;
    }

    private function lockedEligibleBatches(Item $item, int $requestedQty): Collection
    {
        if ($requestedQty < 1) {
            throw new \InvalidArgumentException('Requested quantity must be at least 1.');
        }

        $batches = StockBatch::query()
            ->where('item_id', $item->id)
            ->available()
            ->fefo()
            ->lockForUpdate()
            ->get();

        $availableQty = (int) $batches->sum('remaining_qty');

        if ($availableQty < $requestedQty) {
            throw new InsufficientBatchStockException($item->id, $requestedQty, $availableQty);
        }

        return $batches;
    }

    private function consumeBatch(StockBatch $batch, int $qty): void
    {
        $batch->remaining_qty -= $qty;

        if ($batch->remaining_qty === 0) {
            $batch->status = StockBatch::STATUS_DEPLETED;
        }

        $batch->save();
    }
}
