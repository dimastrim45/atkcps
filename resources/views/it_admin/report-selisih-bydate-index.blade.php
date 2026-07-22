@extends('it_admin.layouts.app')

@section('content')
    <!-- Content Header (Page header) -->
    <div class="content-header">
        <div class="container-fluid">
            <div class="row mb-2">
                <div class="col-sm-6">
                    <h1 class="m-0">{{ __('List selisih Barang') }}</h1>
                </div>
                <div class="col-sm-6 float-right text-right">
                    <div class=" pl-3 ">
                        <form method="GET" action="{{ route('selisih-bydate-report.print-pdf') }}" target="_blank"
                            class="d-inline">
                            <input type="hidden" name="fromDate" value="{{ $fromDate }}">
                            <input type="hidden" name="toDate" value="{{ $toDate }}">
                            <button type="submit" class="btn btn-primary">
                                <i class="bi bi-printer pr-1"></i> Print
                            </button>
                        </form>
                        <form method="GET" action="{{ route('selisih-bydate-report.export-excel') }}" target="_blank"
                            class="d-inline">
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
                                        @include('it_admin.partials.sortable-header', ['column' => 'status', 'label' => 'Status'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'admin', 'label' => 'Admin'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'docdate', 'label' => 'Doc. Date'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'item', 'label' => 'Item'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'qty', 'label' => 'Qty'])
                                        @include('it_admin.partials.sortable-header', ['column' => 'remarks', 'label' => 'Remarks'])
                                    </tr>
                                </thead>
                                <tbody>
                                    @php $i=1 @endphp
                                    @foreach ($selisihs as $selisih)
                                        <tr class="text-center">
                                            <td>{{ $i++ }}</td>
                                            <td>{{ $selisih->docnum }}</td>
                                            <td>{{ $selisih->status }}</td>
                                            <td>{{ $selisih->admin }}</td>
                                            <td>{{ date('d-m-Y', strtotime($selisih->docdate)) }}</td>
                                            <td>{{ $selisih->item->name }}</td>
                                            <td>{{ $selisih->qty }}</td>
                                            <td class="word-wrap: break-word w-25">
                                                {{ $selisih->remarks }}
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
