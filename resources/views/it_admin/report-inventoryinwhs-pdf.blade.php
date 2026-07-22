<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="utf-8">
    <style>
        html,
        body {
            background-color: #fff;
            color: #000;
        }

        .custom-table {
            width: 100%;
            border-collapse: collapse;
        }

        .custom-table th,
        .custom-table td {
            padding: 8px;
            border: 1px solid #ccc;
            text-align: center;
        }

        .custom-table th {
            background-color: #f2f2f2;
            font-weight: bold;
        }

        .custom-table td {
            background-color: #fff;
        }

        .printed-date {
            margin: 0 0 8px;
            text-align: right;
            font-size: 12px;
        }
    </style>
</head>

<body>
    <p class="printed-date">Printed Date: {{ $printedAt->format('d-m-Y') }}</p>

    <div style="text-align: center;">
        <h3>Inventory In Warehouse Report</h3>
    </div>

    <table class="custom-table">
        <thead>
            <tr>
                <th>Item Name</th>
                <th>UoM</th>
                <th>Nearest Active Expiry</th>
                <th>Active Batches</th>
                <th>In Stock</th>
                <th>Permintaan</th>
                <th>Available</th>
                <th>Item Price Per UoM</th>
                <th>Total</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($inventoryData as $item)
                <tr>
                    <td>{{ $item['item_name'] }}</td>
                    <td>{{ $item['uom'] }}</td>
                    <td>{{ $item['nearest_expiry_date'] ?? '-' }}</td>
                    <td>{{ $item['active_batches'] }}</td>
                    <td>{{ $item['in_stock'] }}</td>
                    <td>{{ $item['permintaan'] }}</td>
                    <td>{{ $item['available'] }}</td>
                    <td>{{ $item['item_price_per_uom'] !== null ? number_format($item['item_price_per_uom'], 2, '.', ',') : '-' }}</td>
                    <td>{{ number_format($item['total'], 2, '.', ',') }}</td>
                </tr>
            @endforeach
        </tbody>
    </table>
</body>

</html>
