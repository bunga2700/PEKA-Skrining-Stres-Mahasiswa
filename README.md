# PEKA

PEKA (Pantau Emosi dan Kondisi Akademik) adalah aplikasi skrining awal risiko stres mahasiswa, dibuat dengan Streamlit untuk Tugas Besar Kecerdasan Buatan (ILK3107). Pengguna mengisi 7 pertanyaan, lalu aplikasi menampilkan tingkat risiko stres (Rendah, Sedang, atau Tinggi) dari model Machine Learning (Decision Tree), lengkap dengan peluang tiap tingkat, faktor yang mendukung hasil, dan perbandingan dengan Sistem Pakar.

Aplikasi ini skrining awal, bukan diagnosis.

## Isi folder

```
PEKA/
├── app.py                  aplikasi Streamlit
├── gaya.css                tampilan aplikasi
├── requirements.txt        daftar pustaka dengan versi terkunci
├── README.md
├── modul/
│   ├── prediksi.py         fungsi prediksi model (Sri)
│   └── sistem_pakar.py     Sistem Pakar pembanding (Tiar)
├── data/
│   └── konfigurasi.json    daftar input, pilihan UKT, rentang nilai
└── model/
    ├── model.pkl           model Decision Tree
    └── metadata.json       versi pustaka saat model dibuat
```

## Cara menjalankan (Windows)

1. Pasang Python 3.12 dan centang "Add python.exe to PATH" saat instalasi.
2. Buka Command Prompt di dalam folder ini, lalu jalankan satu per satu:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

3. Jika Streamlit menanyakan email, tekan Enter saja. Browser terbuka di http://localhost:8501. Streamlit mengirim statistik penggunaan anonim secara bawaan; untuk mematikannya, jalankan `streamlit run app.py --browser.gatherUsageStats false`.
4. Untuk berhenti, tekan Ctrl + C di terminal.

Mac atau Linux: ganti perintah kedua dengan `source .venv/bin/activate`.

Lain kali cukup `.venv\Scripts\activate` lalu `streamlit run app.py`.

## Cara memakai

1. Pilih salah satu contoh di bagian atas untuk mencoba cepat, atau isi 7 pertanyaan sendiri.
2. Klik **Lihat hasil skrining**.
3. Buka **Bandingkan dengan Sistem Pakar** untuk melihat hasil aturan dari literatur beserta jejak aturannya.

Validasi: screen time dan durasi tidur masing-masing 0 sampai 24 jam, jumlah keduanya tidak boleh lebih dari 24 jam, dan beban SKS 6 sampai 24.

Kasus batas: aplikasi menandainya bila selisih dua peluang teratas kurang dari 10 poin.

## Contoh masukan dan keluaran

Contoh diambil dari data latih, bukan data uji.

| Contoh | Golongan UKT | Semester | SKS | Screen time | Tidur | Tekanan finansial | Kecemasan akademik | Hasil | Peluang (Rendah / Sedang / Tinggi) |
|---|---|---|---|---|---|---|---|---|---|
| Rendah | UKT Golongan 5-6 | 10 | 8 | 8,6 jam | 5,4 jam | 4 | 2 | Rendah | 0,78 / 0,22 / 0,00 |
| Sedang | UKT Golongan 3-4 | 5 | 17 | 10,1 jam | 6,8 jam | 3 | 4 | Sedang | 0,00 / 0,91 / 0,09 |
| Tinggi | Beasiswa KIP-Kuliah / Penuh | 10 | 14 | 7,5 jam | 3,8 jam | 3 | 5 | Tinggi | 0,00 / 0,27 / 0,73 |
| Kasus batas | UKT Golongan 3-4 | 10 | 14 | 5,4 jam | 6,9 jam | 4 | 5 | Tinggi (ditandai kasus batas) | 0,00 / 0,46 / 0,54 |

Di layar, peluang ditampilkan sebagai kata dan angka yang dibulatkan, misalnya "sangat mungkin, sekitar 90%". Decision Tree memberi angka yang kasar dan memakai pembobotan kelas, jadi bacalah sebagai kecenderungan, bukan kepastian.

## Jika ada masalah

| Masalah | Penyebab dan solusi |
|---|---|
| `python` tidak ditemukan | Python belum terpasang atau PATH belum dicentang. Pasang ulang, lalu buka terminal baru |
| Pesan "Model belum bisa dimuat" | Versi scikit-learn berbeda dari model. Pastikan `.venv` aktif lalu jalankan `pip install -r requirements.txt` |
| `activate` ditolak di PowerShell | Jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, atau pakai Command Prompt |
| Bagian Sistem Pakar kosong | Pastikan `sistem_pakar.py` ada di folder `modul` |

## Sumber

Dataset: Kaggle, "Kesehatan Mental Mahasiswa Gen-Z Indonesia 2026" (Luthfi Muth'athohirin, 2026, lisensi CC0).
