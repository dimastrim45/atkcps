@php
    $active = request('sort') === $column;
    $currentDirection = request('direction', 'asc');
    $nextDirection = $active && $currentDirection === 'asc' ? 'desc' : 'asc';
    $query = request()->query();
    $query['sort'] = $column;
    $query['direction'] = $nextDirection;
    unset($query['page']);
    $sortUrl = url()->current() . '?' . http_build_query($query);
@endphp

<th>
    <a href="{{ $sortUrl }}" class="btn btn-link btn-sm p-0 font-weight-bold text-dark text-decoration-none"
        aria-label="Sort by {{ $label }} {{ $nextDirection === 'asc' ? 'ascending' : 'descending' }}">
        {{ $label }}
        @if ($active)
            <i class="bi {{ $currentDirection === 'asc' ? 'bi-sort-up' : 'bi-sort-down' }} ml-1"></i>
        @else
            <i class="bi bi-arrow-down-up ml-1 text-muted"></i>
        @endif
    </a>
</th>
