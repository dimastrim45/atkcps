<?php

namespace Tests\Unit\Exceptions;

use App\Exceptions\InsufficientBatchStockException;
use PHPUnit\Framework\TestCase;

class InsufficientBatchStockExceptionTest extends TestCase
{
    public function test_exception_exposes_stock_context_and_a_clear_message(): void
    {
        $exception = new InsufficientBatchStockException(42, 15, 9);

        $this->assertSame(42, $exception->itemId);
        $this->assertSame(15, $exception->requestedQty);
        $this->assertSame(9, $exception->availableQty);
        $this->assertSame(
            'Insufficient eligible batch stock for item 42. Requested 15, available 9.',
            $exception->getMessage()
        );
    }
}
