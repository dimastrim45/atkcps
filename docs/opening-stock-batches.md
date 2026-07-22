# Opening stock batches

Do not derive opening batches by replaying all historical Barang Masuk rows. Historical Pengeluaran and Selisih rows do not identify which batches they consumed, so replaying receipts can duplicate the current physical stock.

Prepare a physical snapshot CSV with this exact header:

```csv
item_id,batch_no,received_date,expiry_date,quantity,unit_cost
1,BATCH-A,2026-07-01,2026-12-31,25,1500.00
1,BATCH-B,2026-07-10,,10,1500.00
```

The importer requires each item total in the CSV to equal its current `items.qty`, and refuses items that already have batch rows.

Validate without changing data:

```bash
php artisan stock:import-opening /absolute/path/opening-stock.csv
```

After reviewing the dry-run result, import in one transaction:

```bash
php artisan stock:import-opening /absolute/path/opening-stock.csv --commit
```

Opening rows are created with `source_type = opening_balance` and no Barang Masuk reference. Use `php artisan stock:reconcile` afterward to report any cached-quantity mismatch. The optional `--fix` flag should only be used after the mismatches have been reviewed.
