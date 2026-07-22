<?php

namespace App\Console\Commands;

use App\Models\Item;
use App\Services\StockBatchAllocationService;
use Illuminate\Console\Command;

class ReconcileBatchStock extends Command
{
    protected $signature = 'stock:reconcile {--fix : Update items.qty to the available batch total}';

    protected $description = 'Compare the cached item quantity with available StockBatch quantities';

    public function handle(StockBatchAllocationService $batchService): int
    {
        $rows = [];

        Item::query()->orderBy('id')->chunkById(200, function ($items) use (&$rows, $batchService) {
            foreach ($items as $item) {
                $batchQty = $batchService->availableQuantity($item);

                if ((int) $item->qty !== $batchQty) {
                    $rows[] = [$item->id, $item->name, (int) $item->qty, $batchQty];

                    if ($this->option('fix')) {
                        $item->update(['qty' => $batchQty]);
                    }
                }
            }
        });

        if ($rows === []) {
            $this->info('All cached item quantities match available batch stock.');

            return self::SUCCESS;
        }

        $this->table(['Item ID', 'Item', 'items.qty', 'available batch qty'], $rows);
        $this->line($this->option('fix')
            ? count($rows).' mismatch(es) corrected.'
            : count($rows).' mismatch(es) found. Run with --fix only after reviewing them.');

        return $this->option('fix') ? self::SUCCESS : self::FAILURE;
    }
}
