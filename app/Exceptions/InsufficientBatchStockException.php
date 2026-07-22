<?php

namespace App\Exceptions;

use DomainException;

class InsufficientBatchStockException extends DomainException
{
    public function __construct(
        public readonly int $itemId,
        public readonly int $requestedQty,
        public readonly int $availableQty,
    ) {
        parent::__construct(
            "Insufficient eligible batch stock for item {$itemId}. Requested {$requestedQty}, available {$availableQty}."
        );
    }
}
