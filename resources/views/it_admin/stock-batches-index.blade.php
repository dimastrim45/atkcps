@extends('it_admin.layouts.app')

@section('content')
    <div class="content-header">
        <div class="container-fluid">
            <h1 class="m-0">Inventory Batches</h1>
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
                                <th>Batch Number</th>
                                <th>Barang Masuk / Source</th>
                                <th>Received Date</th>
                                <th>Expiry Date</th>
                                <th>Initial Qty</th>
                                <th>Remaining Qty</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            @forelse ($batches as $batch)
                                <tr>
                                    <td>{{ $batch->item->name }}</td>
                                    <td>{{ $batch->batch_no ?: '-' }}</td>
                                    <td>{{ $batch->barangMasuk?->docnum ?? ($batch->source_type . ($batch->source_id ? ' #' . $batch->source_id : '')) }}</td>
                                    <td>{{ $batch->received_date?->format('Y-m-d') }}</td>
                                    <td>{{ $batch->expiry_date?->format('Y-m-d') ?? 'Non-expiring' }}</td>
                                    <td>{{ $batch->initial_qty }}</td>
                                    <td>{{ $batch->remaining_qty }}</td>
                                    <td>{{ ucfirst($batch->status) }}</td>
                                </tr>
                            @empty
                                <tr><td colspan="8">No stock batches found.</td></tr>
                            @endforelse
                        </tbody>
                    </table>
                </div>
                <div class="card-footer d-flex justify-content-center">{{ $batches->links() }}</div>
            </div>
        </div>
    </div>
@endsection
