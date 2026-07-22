@extends('it_admin.layouts.app')

@section('content')
    <!-- Content Header (Page header) -->
    <div class="content-header">
        <div class="container-fluid">
            <div class="row mb-2">
                <div class="col-sm-6">
                    <h1 class="m-0">{{ __('Moving Average Report') }}</h1>
                </div>
                <div class="col-sm-6 float-right text-right">
                    <div class=" pr-3 ">
                        {{-- <a href="{{ route('itemlist-report.print-pdf') }}" target="_blank"><button type="button"
                                class="btn btn-primary" data-toggle="button" aria-pressed="false" autocomplete="off">
                                <i class="bi bi-printer pr-1"></i>
                                Print
                            </button></a> --}}
                        <form method="GET" action="{{ route('movingavg-byitem-report.export-excel') }}" target="_blank"
                            class="d-inline">
                            <input type="hidden" name="itemId" value="{{ $movingavgs->first()->item->id }}">
                            <button type="submit" class="btn btn-primary">
                                <i class="bi bi-printer pr-1"></i> Export
                            </button>
                        </form>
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
                                        @include('it_admin.partials.sortable-header', ['column' => 'item', 'label' => 'Item Name'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'qty_in', 'label' => 'Qty In'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'total_in', 'label' => 'Total In'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'doctype_in', 'label' => 'DocType In'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'docnum_in', 'label' => 'DocNum In'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'qty_out', 'label' => 'Qty Out'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'total_out', 'label' => 'Total Out'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'doctype_out', 'label' => 'DocType Out'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'docnum_out', 'label' => 'DocNum Out'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'qty_saldo', 'label' => 'Qty Saldo'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'total_saldo', 'label' => 'Total Saldo'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'date', 'label' => 'Date'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'time', 'label' => 'Time'])
                                    </tr>
                                </thead>
                                <tbody>
                                    @foreach ($movingavgs as $movingavg)
                                        <tr class="text-center">
                                            <td>{{ $movingavg->item->name }}</td>
                                            <td>{{ $movingavg->qtyIn }}</td>
                                            <td>{{ number_format($movingavg->totalIn, 2, '.', ',') }}</td>
                                            <td>{{ $movingavg->DocTypeIn }}</td>
                                            <td>{{ $movingavg->DocNumIn }}</td>
                                            <td>{{ $movingavg->qtyOut }}</td>
                                            <td>{{ number_format($movingavg->totalOut, 2, '.', ',') }}</td>
                                            <td>{{ $movingavg->DocTypeOut }}</td>
                                            <td>{{ $movingavg->DocNumOut }}</td>
                                            <td>{{ $movingavg->qtySaldo }}</td>
                                            <td>{{ number_format($movingavg->totalSaldo, 2, '.', ',') }}</td>
                                            <td>{{ $movingavg->docdate }}</td>
                                            <td>{{ $movingavg->created_at->format('H:i:s') }}</td>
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
@endsection
