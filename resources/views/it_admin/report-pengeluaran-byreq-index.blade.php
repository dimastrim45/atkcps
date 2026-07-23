@extends('it_admin.layouts.app')

@section('content')
    <!-- Content Header (Page header) -->
    <div class="content-header">
        <div class="container-fluid">
            <div class="row mb-2">
                <div class="col-sm-6">
                    <h1 class="m-0">{{ __('List Pengeluaran By Requester ') . $requester->name }}</h1>
                    <p class="mb-0 text-muted">
                        {{ date('d-m-Y', strtotime($fromDate)) }} - {{ date('d-m-Y', strtotime($toDate)) }}
                    </p>
                </div>
                <div class="col-sm-6 float-right text-right">
                    <div class=" pl-3 ">
                        <form method="GET" action="{{ route('pengeluaran-byreq-report.print-pdf') }}" target="_blank"
                            class="d-inline">
                            <input type="hidden" name="requester_id" value="{{ $requester->id }}">
                            <input type="hidden" name="fromDate" value="{{ $fromDate }}">
                            <input type="hidden" name="toDate" value="{{ $toDate }}">
                            <button type="submit" class="btn btn-primary">
                                <i class="bi bi-printer pr-1"></i> Print
                            </button>
                        </form>
                        <form method="GET" action="{{ route('pengeluaran-byreq-report.export-excel') }}" target="_blank"
                            class="d-inline">
                            <input type="hidden" name="requester_id" value="{{ $requester->id }}">
                            <input type="hidden" name="fromDate" value="{{ $fromDate }}">
                            <input type="hidden" name="toDate" value="{{ $toDate }}">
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
                                        @include('it_admin.partials.sortable-header', ['column' => 'id', 'label' => 'No'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'docnum', 'label' => 'Doc. Number'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'requester', 'label' => 'Requester'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'branch', 'label' => 'Branch'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'docdate', 'label' => 'Doc. Date'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'admin', 'label' => 'Admin'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'item', 'label' => 'Item'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'qty', 'label' => 'Qty'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'allocated_batches', 'label' => 'Allocated Batches'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'price', 'label' => 'Price'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'remarks', 'label' => 'Remarks'])
                                    </tr>
                                </thead>
                                <tbody>
                                    @php $i=1 @endphp
                                    @foreach ($pengeluarans as $pengeluaran)
                                        <tr class="text-center">
                                            <td>{{ $i++ }}</td>
                                            <td>{{ $pengeluaran->docnum }}</td>
                                            <td>{{ $pengeluaran->requester_name }}</td>
                                            <td>{{ $pengeluaran->requester->plant->name }}</td>
                                            <td>{{ date('d-m-Y', strtotime($pengeluaran->docdate)) }}</td>
                                            <td>{{ $pengeluaran->admin }}</td>
                                            <td>{{ $pengeluaran->item->name }}</td>
                                            <td>{{ $pengeluaran->qty }}</td>
                                            <td>{{ $pengeluaran->allocated_batch_summary ?: '-' }}</td>
                                            <td>{{ number_format($pengeluaran->price, 2, '.', ',') }}</td>
                                            <td class="word-wrap: break-word w-25">
                                                {{ $pengeluaran->remarks }}
                                            </td>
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
