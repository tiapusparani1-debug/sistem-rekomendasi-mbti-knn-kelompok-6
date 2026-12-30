# Sistem Rekomendasi Tipe Kepribadian MBTI Menggunakan KNN
**Kelompok 6 – Rekayasa Perangkat Lunak**

## Anggota
1. Tia Dwi Pusparani
2. Lizza Aprilia
3. Diah Arum Ambarwati

## Deskripsi
Aplikasi web demonstrasi untuk mengolah jawaban kuesioner preferensi MBTI dan memberikan rekomendasi tipe kepribadian menggunakan algoritma K-Nearest Neighbor (KNN).

## Fitur
- Registrasi dan login pengguna
- Kuesioner MBTI
- Klasifikasi KNN dengan jarak Euclidean
- Hasil dan riwayat tes
- Dashboard admin dan pengelolaan pertanyaan
- Penyimpanan data menggunakan SQLite

## Teknologi
- Python dan Flask
- SQLite
- HTML dan CSS
- Algoritma K-Nearest Neighbor (implementasi edukasi)

## Cara menjalankan
1. Pastikan Python 3.10 atau lebih baru terpasang.
2. Buat dan aktifkan virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   ```
3. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan aplikasi:
   ```bash
   python app.py
   ```
5. Buka `http://127.0.0.1:5000`.

## Akun demo admin
- Username: `admin`
- Password: `admin123`

Ganti password demo dan `SECRET_KEY` sebelum aplikasi dipublikasikan atau digunakan di luar lingkungan lokal.

## Alur KNN
1. Sistem menerima vektor jawaban kuesioner.
2. Sistem menghitung jarak Euclidean terhadap data prototipe.
3. Sistem memilih K tetangga terdekat (K=3).
4. Sistem mengambil kelas mayoritas sebagai rekomendasi.
5. Hasil disimpan ke database dan ditampilkan kepada pengguna.

## Catatan akademik penting
Dataset pada versi awal ini adalah **data prototipe/simulasi untuk demonstrasi alur program**, bukan dataset MBTI empiris yang tervalidasi. Pertanyaan dan pemetaan jawaban juga perlu ditinjau agar konsisten dengan instrumen yang digunakan. Jangan menyatakan akurasi model sebagai hasil penelitian sebelum menggunakan dataset berlabel yang sah, melakukan pembagian data latih/uji, dan mengevaluasi metrik seperti accuracy, precision, recall, serta confusion matrix.

Hasil MBTI bukan diagnosis psikologis dan tidak boleh digunakan sebagai penilaian klinis.

## Struktur folder
```text
sistem-rekomendasi-mbti-knn-kelompok-6/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── mbti.db             # dibuat otomatis saat pertama dijalankan
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── test.html
    ├── result.html
    ├── history.html
    ├── admin.html
    └── questions.html
```
