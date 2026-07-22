<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StorePermintaanRequest extends FormRequest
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
            'item_id.*'   => 'required|exists:items,id',
            'qty.*'       => 'required|integer|min:1',
            'price.*'     => 'required|numeric|min:0',
            'remarks'     => 'required|string|max:255',
            'duedate'     => ['required', 'date', 'after_or_equal:today'],
        ];
    }

    public function messages(): array
    {
        return [
            'duedate.after_or_equal' => 'The due date has already passed. Please enter today or a future date.',
        ];
    }
}
