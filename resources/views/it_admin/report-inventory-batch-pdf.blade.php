<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <style>
        body { font-family: sans-serif; font-size: 10px; color: #000; }
        h3 { text-align: center; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 5px; border: 1px solid #ccc; text-align: center; }
        th { background-color: #f2f2f2; }
        .printed-date { margin: 0 0 8px; text-align: right; font-size: 12px; }
    </style>
</head>
<body>
    <p class="printed-date">Printed Date: {{ $printedAt->format('d-m-Y') }}</p>
    <h3>Inventory Batch Report</h3>
    <table>
        <thead>
            <tr>
                <th>Item</th>
                <th>Group</th>
                <th>UoM</th>
                <th>Batch Number</th>
                <th>Source</th>
                <th>Received Date</th>
                <th>Expiry Date</th>
                <th>Initial Qty</th>
                <th>Remaining Qty</th>
                <th>Unit Cost</th>
                <th>Batch Value</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody>
            @forelse ($inventoryBatches as $batch)
                <tr>
                    <td>{{ $batch['item_name'] }}</td>
                    <td>{{ $batch['item_group'] ?? '-' }}</td>
                    <td>{{ $batch['uom'] }}</td>
                    <td>{{ $batch['batch_no'] ?: '-' }}</td>
                    <td>{{ $batch['source'] }}</td>
                    <td>{{ $batch['received_date'] }}</td>
                    <td>{{ $batch['expiry_date'] ?? 'Non-expiring' }}</td>
                    <td>{{ $batch['initial_qty'] }}</td>
                    <td>{{ $batch['remaining_qty'] }}</td>
                    <td>{{ number_format($batch['unit_cost'], 2, '.', ',') }}</td>
                    <td>{{ number_format($batch['batch_value'], 2, '.', ',') }}</td>
                    <td>{{ ucfirst($batch['status']) }}</td>
                </tr>
            @empty
                <tr><td colspan="12">No inventory batches with remaining quantity.</td></tr>
            @endforelse
        </tbody>
    </table>
</body>
</html>
