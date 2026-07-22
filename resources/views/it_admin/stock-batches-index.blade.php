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
                                @include('it_admin.partials.sortable-header', ['column' => 'item', 'label' => 'Item'])
                                @include('it_admin.partials.sortable-header', ['column' => 'batch_no', 'label' => 'Batch Number'])
                                @include('it_admin.partials.sortable-header', ['column' => 'source', 'label' => 'Barang Masuk / Source'])
                                @include('it_admin.partials.sortable-header', ['column' => 'received_date', 'label' => 'Received Date'])
                                @include('it_admin.partials.sortable-header', ['column' => 'expiry_date', 'label' => 'Expiry Date'])
                                @include('it_admin.partials.sortable-header', ['column' => 'initial_qty', 'label' => 'Initial Qty'])
                                @include('it_admin.partials.sortable-header', ['column' => 'remaining_qty', 'label' => 'Remaining Qty'])
                                @include('it_admin.partials.sortable-header', ['column' => 'status', 'label' => 'Status'])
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
