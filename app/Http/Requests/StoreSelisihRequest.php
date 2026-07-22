<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreSelisihRequest extends FormRequest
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
            'item_id' => 'required|array|min:1',
            'item_id.*' => 'required|exists:items,id', // Validate each item_id in the array to exist in the "items" table
            'uom.*' => 'required|string|max:255',
            'qty.*' => 'required|integer|not_in:0',
            'batch_no.*' => 'nullable|string|max:255',
            'expiry_date.*' => 'nullable|date',
            'remarks' => 'required|string|max:255',
        ];
    }
}
