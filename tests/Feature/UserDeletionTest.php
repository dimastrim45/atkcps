<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class UserDeletionTest extends TestCase
{
    use RefreshDatabase;

    #[DataProvider('transactionTables')]
    public function test_user_with_a_transaction_cannot_be_deleted(string $table, array $transaction): void
    {
        $administrator = User::factory()->create();
        $user = User::factory()->create();

        DB::table($table)->insert(array_merge($transaction, [
            'user_id' => $user->id,
            'created_at' => now(),
            'updated_at' => now(),
        ]));

        $response = $this
            ->actingAs($administrator)
            ->from(route('users.index'))
            ->delete(route('users.delete', $user));

        $response
            ->assertRedirect(route('users.index'))
            ->assertSessionHas(
                'error',
                'Pengguna tidak dapat dihapus karena memiliki riwayat transaksi.'
            );

        $this->assertDatabaseHas('users', ['id' => $user->id]);
    }

    public function test_user_without_a_transaction_can_be_deleted(): void
    {
        $administrator = User::factory()->create();
        $user = User::factory()->create();

        $response = $this
            ->actingAs($administrator)
            ->from(route('users.index'))
            ->delete(route('users.delete', $user));

        $response
            ->assertRedirect(route('users.index'))
            ->assertSessionHas('success', 'Pengguna berhasil dihapus.');

        $this->assertDatabaseMissing('users', ['id' => $user->id]);
    }

    public static function transactionTables(): array
    {
        return [
            'chats' => [
                'chats',
                [
                    'feedback_id' => 1,
                    'staff_id' => null,
                    'message' => 'Test message',
                    'message_type' => 'text',
                    'image_path' => null,
                    'is_read' => false,
                ],
            ],
            'feedback' => [
                'feedback',
                [
                    'admin_id' => null,
                    'DocId' => 1,
                    'feedback_docnum' => 'FDB-001',
                    'docdate' => '2026-07-22',
                    'duedate' => '2026-07-23',
                    'topic' => 'Test feedback',
                    'status' => 'open',
                    'is_read' => false,
                ],
            ],
            'pengeluarans' => [
                'pengeluarans',
                [
                    'DocId' => 1,
                    'permintaan_id' => 1,
                    'requester_id' => 1,
                    'requester_name' => 'Test User',
                    'admin' => 'Test Admin',
                    'item_id' => 1,
                    'qty' => 1,
                    'price' => 1000,
                    'subtotal' => 1000,
                    'expdate' => null,
                    'docnum' => 'OUT-001',
                    'docdate' => '2026-07-22',
                    'status' => 'open',
                    'remarks' => 'Test',
                ],
            ],
            'permintaans' => [
                'permintaans',
                [
                    'DocId' => 1,
                    'requester' => 'Test User',
                    'item_id' => 1,
                    'qty' => 1,
                    'openqty' => 1,
                    'price' => 1000,
                    'expdate' => null,
                    'docnum' => 'REQ-001',
                    'docdate' => '2026-07-22',
                    'duedate' => '2026-07-23',
                    'status' => 'open',
                    'remarks' => 'Test',
                ],
            ],
        ];
    }
}
