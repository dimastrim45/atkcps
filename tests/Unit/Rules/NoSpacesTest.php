<?php

namespace Tests\Unit\Rules;

use App\Rules\NoSpaces;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class NoSpacesTest extends TestCase
{
    #[DataProvider('valuesProvider')]
    public function test_rule_detects_all_whitespace_characters(string $value, bool $expected): void
    {
        $this->assertSame($expected, (new NoSpaces())->passes('username', $value));
    }

    public static function valuesProvider(): array
    {
        return [
            'plain value' => ['warehouse_admin', true],
            'regular space' => ['warehouse admin', false],
            'tab' => ["warehouse\tadmin", false],
            'newline' => ["warehouse\nadmin", false],
        ];
    }

    public function test_rule_returns_a_validation_message(): void
    {
        $this->assertSame(
            'The :attribute cannot contain spaces.',
            (new NoSpaces())->message()
        );
    }
}
