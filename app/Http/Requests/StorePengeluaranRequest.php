<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StorePengeluaranRequest extends FormRequest
{
    /**
     * Determine if the user is authorized to make this request.
     */
    public function authorize(): bool
    {
        return true;
    }

    /**
     * Get the validation rules that apply to the request.
     *
     * @return array<string, \Illuminate\Contracts\Validation\ValidationRule|array|string>
     */
    public function rules(): array
    {
        return [
            //
            'item_id' => 'required|array|min:1',
            'item_id.*' => 'required|exists:items,id',
            'permintaan_id' => 'required|array|min:1',
            'permintaan_id.*' => 'required|distinct|exists:permintaans,id',
            'permintaan_docnum' => 'required|string',
            'qty' => 'required|array|min:1',
            'qty.*' => 'required|integer|min:1',
            'remarks'     => 'required|string|max:255',
            // 'duedate'     => 'required|date',
        ];
    }
}
