<?php

namespace Database\Seeders;

use App\Models\Plant;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class UserSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        $plants = Plant::query()->orderBy('id')->get();

        if ($plants->isEmpty()) {
            throw new \RuntimeException('PlantSeeder must run before UserSeeder.');
        }

        $users = [
            ['Sam Martin', 'sammartintm45@gmail.com', 'FAT', 'administrator'],
            ['Andi Pratama', 'andi.pratama@example.com', 'WHS', 'manager'],
            ['Budi Santoso', 'budi.santoso@example.com', 'PUR', 'manager'],
            ['Citra Lestari', 'citra.lestari@example.com', 'HRGA', 'hradmin'],
            ['Dewi Anggraini', 'dewi.anggraini@example.com', 'HRGA', 'hradmin'],
            ['Eko Saputra', 'eko.saputra@example.com', 'PPI', 'manager'],
            ['Fitri Handayani', 'fitri.handayani@example.com', 'FAT', 'hradmin'],
            ['Galih Nugroho', 'galih.nugroho@example.com', 'PRO', 'manager'],
            ['Hana Maharani', 'hana.maharani@example.com', 'MKT', 'hradmin'],
            ['Irfan Maulana', 'irfan.maulana@example.com', 'WHS', 'manager'],
            ['Joko Susilo', 'joko.susilo@example.com', 'DEL', 'staff'],
            ['Kartika Sari', 'kartika.sari@example.com', 'FAT', 'staff'],
            ['Lukman Hakim', 'lukman.hakim@example.com', 'WHS', 'staff'],
            ['Maya Puspita', 'maya.puspita@example.com', 'MKT', 'staff'],
            ['Nanda Wijaya', 'nanda.wijaya@example.com', 'PPI', 'staff'],
            ['Putri Amelia', 'putri.amelia@example.com', 'PUR', 'staff'],
            ['Rizky Ramadhan', 'rizky.ramadhan@example.com', 'PRO', 'staff'],
            ['Siti Rahma', 'siti.rahma@example.com', 'FAT', 'staff'],
            ['Taufik Hidayat', 'taufik.hidayat@example.com', 'WHS', 'staff'],
            ['Vina Oktaviani', 'vina.oktaviani@example.com', 'HRGA', 'staff'],
            ['Wahyu Setiawan', 'wahyu.setiawan@example.com', 'DEL', 'staff'],
            ['Ahmad Fauzi', 'ahmad.fauzi@example.com', 'PPI', 'manager'],
            ['Bella Novitasari', 'bella.novitasari@example.com', 'MKT', 'staff'],
            ['Chandra Kurniawan', 'chandra.kurniawan@example.com', 'WHS', 'staff'],
            ['Dian Permata', 'dian.permata@example.com', 'HRGA', 'hradmin'],
            ['Fajar Aditya', 'fajar.aditya@example.com', 'PRO', 'staff'],
            ['Gina Aprilia', 'gina.aprilia@example.com', 'FAT', 'staff'],
            ['Hendra Gunawan', 'hendra.gunawan@example.com', 'PUR', 'manager'],
            ['Indah Wulandari', 'indah.wulandari@example.com', 'DEL', 'staff'],
            ['Kevin Setiaji', 'kevin.setiaji@example.com', 'WHS', 'staff'],
            ['Lia Amelia', 'lia.amelia@example.com', 'HRGA', 'hradmin'],
            ['Muhammad Iqbal', 'muhammad.iqbal@example.com', 'PPI', 'staff'],
            ['Nadia Safitri', 'nadia.safitri@example.com', 'MKT', 'staff'],
            ['Oscar Pranoto', 'oscar.pranoto@example.com', 'FAT', 'manager'],
            ['Rani Kusuma', 'rani.kusuma@example.com', 'PUR', 'staff'],
            ['Surya Darmawan', 'surya.darmawan@example.com', 'PRO', 'staff'],
            ['Tiara Anindita', 'tiara.anindita@example.com', 'HRGA', 'hradmin'],
            ['Umar Faruq', 'umar.faruq@example.com', 'WHS', 'staff'],
            ['Winda Larasati', 'winda.larasati@example.com', 'FAT', 'staff'],
            ['Yoga Prasetyo', 'yoga.prasetyo@example.com', 'DEL', 'manager'],
            ['Zahra Aulia', 'zahra.aulia@example.com', 'MKT', 'staff'],
            ['Aditya Firmansyah', 'aditya.firmansyah@example.com', 'PPI', 'staff'],
            ['Ayu Sekar', 'ayu.sekar@example.com', 'HRGA', 'hradmin'],
            ['Bagus Kurnia', 'bagus.kurnia@example.com', 'WHS', 'staff'],
            ['Desi Natalia', 'desi.natalia@example.com', 'FAT', 'staff'],
            ['Farhan Akbar', 'farhan.akbar@example.com', 'PUR', 'manager'],
            ['Intan Cahyani', 'intan.cahyani@example.com', 'PRO', 'staff'],
            ['Kurnia Adelia', 'kurnia.adelia@example.com', 'DEL', 'staff'],
            ['Reza Mahendra', 'reza.mahendra@example.com', 'HRGA', 'hradmin'],
            ['Salsa Nabila', 'salsa.nabila@example.com', 'MKT', 'staff'],
            ['Yudi Hermawan', 'yudi.hermawan@example.com', 'WHS', 'staff'],
        ];

        User::unguarded(function () use ($users, $plants): void {
            foreach ($users as $index => [$name, $email, $department, $license]) {
                User::firstOrCreate(
                    ['email' => $email],
                    [
                        'name' => $name,
                        'email_verified_at' => now(),
                        'password' => Hash::make('Samtri123'),
                        'remember_token' => Str::random(10),
                        'plant_id' => $plants[$index % $plants->count()]->id,
                        'department' => $department,
                        'license' => $license,
                    ]
                );
            }
        });
    }
}
