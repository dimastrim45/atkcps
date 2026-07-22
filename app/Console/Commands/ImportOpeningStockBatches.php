<?php

namespace App\Console\Commands;

use App\Models\Item;
use App\Models\StockBatch;
use Carbon\Carbon;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;

class ImportOpeningStockBatches extends Command
{
    protected $signature = 'stock:import-opening
        {file : CSV snapshot path}
        {--commit : Create opening batches after validation}';

    protected $description = 'Validate or import a physical opening-stock snapshot as StockBatch records';

    public function handle(): int
    {
        $path = $this->argument('file');

        if (! is_readable($path)) {
            $this->error("Cannot read CSV file: {$path}");

            return self::FAILURE;
        }

        [$rows, $errors] = $this->readRows($path);

        if ($errors !== []) {
            foreach ($errors as $error) {
                $this->error($error);
            }

            return self::FAILURE;
        }

        $items = Item::query()->whereIn('id', array_keys($rows->groupBy('item_id')->all()))->get()->keyBy('id');

        foreach ($rows->groupBy('item_id') as $itemId => $itemRows) {
            $item = $items->get($itemId);
            $importQty = (int) $itemRows->sum('quantity');

            if (! $item) {
                $errors[] = "Item {$itemId} does not exist.";
                continue;
            }

            if (StockBatch::where('item_id', $itemId)->exists()) {
                $errors[] = "Item {$itemId} already has StockBatch records; opening import would duplicate stock.";
            }

            if ($importQty !== (int) $item->qty) {
                $errors[] = "Item {$itemId} snapshot total {$importQty} does not match items.qty {$item->qty}.";
            }
        }

        if ($errors !== []) {
            foreach ($errors as $error) {
                $this->error($error);
            }

            return self::FAILURE;
        }

        $this->info("Validated {$rows->count()} opening batch row(s). Item totals match items.qty.");

        if (! $this->option('commit')) {
            $this->comment('Dry run only. Re-run with --commit to create the batches.');

            return self::SUCCESS;
        }

        DB::transaction(function () use ($rows) {
            foreach ($rows as $row) {
                StockBatch::create([
                    'item_id' => $row['item_id'],
                    'barang_masuk_id' => null,
                    'source_type' => 'opening_balance',
                    'source_id' => null,
                    'batch_no' => $row['batch_no'] ?: null,
                    'received_date' => $row['received_date'],
                    'expiry_date' => $row['expiry_date'] ?: null,
                    'initial_qty' => $row['quantity'],
                    'remaining_qty' => $row['quantity'],
                    'unit_cost' => $row['unit_cost'],
                    'status' => StockBatch::STATUS_ACTIVE,
                ]);
            }
        });

        $this->info('Opening StockBatch records created.');

        return self::SUCCESS;
    }

    private function readRows(string $path): array
    {
        $handle = fopen($path, 'r');
        $headers = fgetcsv($handle);
        $required = ['item_id', 'batch_no', 'received_date', 'expiry_date', 'quantity', 'unit_cost'];

        if ($headers === false || array_map('trim', $headers) !== $required) {
            fclose($handle);

            return [collect(), ['CSV headers must be exactly: '.implode(',', $required)]];
        }

        $rows = collect();
        $errors = [];
        $line = 1;

        while (($values = fgetcsv($handle)) !== false) {
            $line++;

            if (count($values) !== count($required)) {
                $errors[] = "Line {$line} has the wrong number of columns.";
                continue;
            }

            $row = array_combine($required, array_map('trim', $values));

            if (filter_var($row['item_id'], FILTER_VALIDATE_INT) === false || (int) $row['item_id'] < 1) {
                $errors[] = "Line {$line}: item_id must be a positive integer.";
            }

            if (filter_var($row['quantity'], FILTER_VALIDATE_INT) === false || (int) $row['quantity'] < 1) {
                $errors[] = "Line {$line}: quantity must be a positive integer.";
            }

            if (! is_numeric($row['unit_cost']) || (float) $row['unit_cost'] < 0) {
                $errors[] = "Line {$line}: unit_cost must be zero or greater.";
            }

            foreach (['received_date', 'expiry_date'] as $field) {
                if ($row[$field] !== '' && ! $this->isDate($row[$field])) {
                    $errors[] = "Line {$line}: {$field} must use YYYY-MM-DD.";
                }
            }

            if ($row['received_date'] === '') {
                $errors[] = "Line {$line}: received_date is required.";
            }

            $row['item_id'] = (int) $row['item_id'];
            $row['quantity'] = (int) $row['quantity'];
            $rows->push($row);
        }

        fclose($handle);

        return [$rows, $errors];
    }

    private function isDate(string $value): bool
    {
        try {
            return Carbon::createFromFormat('Y-m-d', $value)->format('Y-m-d') === $value;
        } catch (\Throwable) {
            return false;
        }
    }
}
