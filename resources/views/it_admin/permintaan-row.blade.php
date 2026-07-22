<tr class="text-center">
    <td class="align-middle"><a href="{{ route('permintaan.show', ['permintaan' => $permintaan->docnum]) }}">{{ $permintaan->docnum }}</a>
    </td>
    <td class="align-middle">{{ $permintaan->requester }}</td>
    <td class="align-middle">{{ $permintaan->docdate }}</td>
    <td class="align-middle">{{ $permintaan->duedate }}</td>
    <td class="align-middle">{{ $permintaan->user->plant->name }}</td>
    <td class="align-middle">{{ $permintaan->status }}</td>
    @if (auth()->user()->license !== 'staff')
        <td class="align-middle">
            @if ($permintaan->status == 'Open')
                <div class="d-flex flex-column align-items-center">
                    <div class="d-flex justify-content-center mb-2">
                        <form action="/permintaan/reject/{{ $permintaan->docnum }}" method="POST" class="mr-2">
                            @method('PUT')
                            @csrf
                            <button type="submit" class="btn btn-danger">Reject</button>
                        </form>
                        <form action="/permintaan/close/{{ $permintaan->docnum }}" method="POST">
                            @method('PUT')
                            @csrf
                            <button type="submit" class="btn btn-success">Close</button>
                        </form>
                    </div>
                    <a href="{{ route('pengeluaranadd', ['permintaan_docnum' => $permintaan->docnum]) }}"
                        class="btn btn-primary">Create Pengeluaran</a>
                </div>
            @else
                <form action="/permintaan/open/{{ $permintaan->docnum }}" method="POST" class="d-inline-block">
                    @method('PUT')
                    @csrf
                    <button type="submit" class="btn btn-success">Open</button>
                </form>
            @endif
        </td>
    @endif
</tr>
