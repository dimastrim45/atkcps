@extends('it_admin.layouts.app')

@section('content')
    <div class="content-header">
        <div class="container-fluid">
            <div class="row mb-2">
                <div class="col-sm-6">
                    <h1 class="m-0">Inventory Batch Report</h1>
                </div>
                <div class="col-sm-6 text-right">
                    <a href="{{ route('inventory-batch-report.print-pdf') }}" target="_blank" class="btn btn-primary">
                        <i class="bi bi-printer pr-1"></i> Print
                    </a>
                    <a href="{{ route('inventory-batch-report.export-excel') }}" class="btn btn-primary">
                        <i class="bi bi-file-earmark-excel pr-1"></i> Export Excel
                    </a>
                </div>
            </div>
        </div>
    </div>

    <div class="content">
        <div class="container-fluid">
            <div class="card">
                <div class="card-body p-0 table-responsive">
                    <table class="table table-striped text-center">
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
                </div>
            </div>
        </div>
    </div>
@endsection
