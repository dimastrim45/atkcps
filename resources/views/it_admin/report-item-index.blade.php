@extends('it_admin.layouts.app')

@section('content')
    <!-- Content Header (Page header) -->
    <div class="content-header">
        <div class="container-fluid">
            <div class="row mb-2">
                <div class="col-sm-6">
                    <h1 class="m-0">{{ __('Item Master Data') }}</h1>
                </div>
                <div class="col-sm-6 float-right text-right">
                    <div class=" pr-3 ">
                        <a href="{{ route('itemlist-report.print-pdf') }}" target="_blank"><button type="button"
                                class="btn btn-primary" data-toggle="button" aria-pressed="false" autocomplete="off">
                                <i class="bi bi-printer pr-1"></i>
                                Print
                            </button></a>
                        <a href="{{ route('itemlist-report.export-excel') }}" target="_blank">
                            <button type="button" class="btn btn-primary" data-toggle="button" aria-pressed="false"
                                autocomplete="off">
                                <i class="bi bi-printer pr-1"></i>
                                Export Excel
                            </button>
                        </a>
                    </div>
                </div><!-- /.col -->
            </div><!-- /.row -->
        </div><!-- /.container-fluid -->
    </div>
    <!-- /.content-header -->

    <!-- Main content -->
    <div class="content">
        <div class="container-fluid">
            <div class="row">
                <div class="col-lg-12">
                    <div class="card">
                        <div class="card-body p-0">
                            <table class="table">
                                <thead>
                                    <tr class="text-center">
                                        @include('it_admin.partials.sortable-header', ['column' => 'name', 'label' => 'Item Name'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'item_group', 'label' => 'Item Group'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'uom', 'label' => 'UoM'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'price', 'label' => 'Price'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'nearest_expiry_date', 'label' => 'Nearest Active Expiry'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'available_stock', 'label' => 'Total Available Stock'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'active_batches', 'label' => 'Active Batches'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'status', 'label' => 'Status'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'created_at', 'label' => 'Create Date'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'updated_at', 'label' => 'Update Date'])
                                    </tr>
                                </thead>
                                <tbody>
                                    @foreach ($items as $item)
                                        <tr class="text-center">
                                            <td>{{ $item->name }}</td>
                                            <td>{{ $item->itemgroup->code }}</td>
                                            <td>{{ $item->uom }}</td>
                                            <td>{{ $item->price !== null ? number_format($item->price, 2, '.', ',') : '-' }}</td>
                                            <td>{{ $item->nearest_expiry_date ?? '-' }}</td>
                                            <td>{{ (int) ($item->available_stock ?? 0) }}</td>
                                            <td>{{ (int) $item->active_batches_count }}</td>
                                            <td>{{ $item->status }}</td>
                                            <td>{{ $item->created_at->format('d-m-Y') }}</td>
                                            <td>{{ $item->updated_at->format('d-m-Y') }}</td>
                                        </tr>
                                    @endforeach
                                </tbody>
                            </table>
                        </div>
                        <!-- /.card-body -->

                        <div class="card-footer clearfix">
                        </div>
                    </div>

                </div>
            </div>
            <!-- /.row -->
        </div><!-- /.container-fluid -->
    </div>
    <!-- /.content -->
    <script>
        $(document).ready(function() {
            $('#search').on('keyup', function() {
                let query = $(this).val();

                $.ajax({
                    url: '{{ route('item.search') }}', // Replace with your search route
                    method: 'GET',
                    data: {
                        query: query
                    },
                    success: function(data) {
                        // Update the search results div with the received data
                        $('#search-results').html(data);
                    }
                });
            });
        });
    </script>
@endsection
