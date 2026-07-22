@extends('it_admin.layouts.app')

@section('content')
    <div class="content-header"><div class="container-fluid"><h1>Expired Stock Batches</h1></div></div>
    <div class="content"><div class="container-fluid"><div class="card">
        <div class="card-body p-0 table-responsive">
            <table class="table table-striped text-center">
                <thead><tr>
                    <th>Item</th><th>Batch Number</th><th>Source</th><th>Expiry Date</th><th>Remaining Qty</th>
                </tr></thead>
                <tbody>
                    @forelse ($expiredBatches as $batch)
                        <tr>
                            <td>{{ $batch->item->name }}</td>
                            <td>{{ $batch->batch_no ?: '-' }}</td>
                            <td>{{ $batch->barangMasuk?->docnum ?? $batch->source_type }}</td>
                            <td>{{ $batch->expiry_date?->format('Y-m-d') }}</td>
                            <td>{{ $batch->remaining_qty }}</td>
                        </tr>
                    @empty
                        <tr><td colspan="5">No expired stock with remaining quantity.</td></tr>
                    @endforelse
                </tbody>
            </table>
        </div>
        <div class="card-footer d-flex justify-content-center">{{ $expiredBatches->links() }}</div>
    </div></div></div>
@endsection
