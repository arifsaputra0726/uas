# REST API CRUD Manajemen Buku (Python OOP)

Tugas Ujian Akhir Semester (UAS) Ganjil 2026/2027 — STMIK Widya Utama.

| Keterangan | Detail | 
| ----- | ----- | 
| **Nama** | Arif Saputra | 
| **NIM** | STI202504422 | 
| **Mata Kuliah** | Pemrograman Berorientasi Objek #41 | 
| **Dosen Pengampu** | Ardian Webi Kirda, S.Kom., M.Eng | 

## Deskripsi Proyek

Aplikasi ini mengimplementasikan layanan **REST API CRUD** untuk studi kasus **Manajemen Data Buku** menggunakan **Python berbasis Object-Oriented Programming (OOP)**. Seluruh fitur dibangun hanya dengan Python Standard Library (`abc`, `http.server`, `json`, `sqlite3`, `urllib.parse`) sehingga dapat dijalankan langsung tanpa instalasi library pihak ketiga.

## Penerapan Konsep OOP

| Konsep OOP | Implementasi di `app.py` | 
| ----- | ----- | 
| **Abstraksi** | Kelas abstrak `BaseEntity(ABC)` dan `BaseRepository(ABC)` mendefinisikan kontrak method wajib (`to_dict`, `validate`, `get_all`, `get_by_id`, `create`, `update`, `delete`). | 
| **Enkapsulasi** | Atribut privat (`__id`, `__judul`, `__penulis`, `__tahun`, `__stok`) pada kelas `Buku` diakses dan divalidasi melalui `@property` getter dan setter. | 
| **Pewarisan** | `Buku` mewarisi `BaseEntity`, `BukuRepository` mewarisi `BaseRepository`, `BaseAPIHandler` mewarisi `BaseHTTPRequestHandler`, dan `BukuAPIHandler` mewarisi `BaseAPIHandler`. | 
| **Polimorfisme** | Override method abstrak pada `Buku` dan `BukuRepository`, serta override method HTTP (`do_GET`, `do_POST`, `do_PUT`, `do_DELETE`, `do_OPTIONS`) pada handler. | 

## Cara Menjalankan

Pastikan **Python 3.10+** sudah terpasang, lalu jalankan perintah berikut di terminal:

```
python app.py

```

Server akan aktif di `http://127.0.0.1:8000` dan otomatis membuat database SQLite `perpustakaan.db` beserta 2 data buku awal.

## Daftar Endpoint REST API

| Method | Endpoint | Deskripsi | 
| ----- | ----- | ----- | 
| `GET` | `/` | Informasi API dan daftar endpoint | 
| `GET` | `/api/buku` | Mengambil seluruh data buku (mendukung filter `?q=kata_kunci`) | 
| `GET` | `/api/buku/{id}` | Mengambil detail buku berdasarkan ID | 
| `POST` | `/api/buku` | Menambahkan data buku baru | 
| `PUT` | `/api/buku/{id}` | Memperbarui data buku berdasarkan ID | 
| `DELETE` | `/api/buku/{id}` | Menghapus data buku berdasarkan ID | 

## Contoh Pengujian (`curl`)

### 1. Ambil Semua Buku (Read)

```
curl http://127.0.0.1:8000/api/buku

```

### 2. Cari Buku berdasarkan Judul atau Penulis

```
curl "http://127.0.0.1:8000/api/buku?q=Python"

```

### 3. Tambah Buku Baru (Create)

```
curl -X POST http://127.0.0.1:8000/api/buku \
  -H "Content-Type: application/json" \
  -d "{\"judul\": \"Clean Code\", \"penulis\": \"Robert C. Martin\", \"tahun\": 2008, \"stok\": 5}"

```

### 4. Perbarui Data Buku (Update)

```
curl -X PUT http://127.0.0.1:8000/api/buku/3 \
  -H "Content-Type: application/json" \
  -d "{\"judul\": \"Clean Code (Revisi)\", \"penulis\": \"Robert C. Martin\", \"tahun\": 2008, \"stok\": 8}"

```

### 5. Hapus Data Buku (Delete)

```
curl -X DELETE http://127.0.0.1:8000/api/buku/3

```
