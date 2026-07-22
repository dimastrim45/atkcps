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
                                @include('it_admin.partials.sortable-header', ['column' => 'item_name', 'label' => 'Item'])
                                @include('it_admin.partials.sortable-header', ['column' => 'item_group', 'label' => 'Group'])
                                @include('it_admin.partials.sortable-header', ['column' => 'uom', 'label' => 'UoM'])
                                @include('it_admin.partials.sortable-header', ['column' => 'batch_no', 'label' => 'Batch Number'])
                                @include('it_admin.partials.sortable-header', ['column' => 'source', 'label' => 'Source'])
                                @include('it_admin.partials.sortable-header', ['column' => 'received_date', 'label' => 'Received Date'])
                                @include('it_admin.partials.sortable-header', ['column' => 'expiry_date', 'label' => 'Expiry Date'])
                                @include('it_admin.partials.sortable-header', ['column' => 'initial_qty', 'label' => 'Initial Qty'])
                                @include('it_admin.partials.sortable-header', ['column' => 'remaining_qty', 'label' => 'Remaining Qty'])
                                @include('it_admin.partials.sortable-header', ['column' => 'unit_cost', 'label' => 'Unit Cost'])
                                @include('it_admin.partials.sortable-header', ['column' => 'batch_value', 'label' => 'Batch Value'])
                                @include('it_admin.partials.sortable-header', ['column' => 'status', 'label' => 'Status'])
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
