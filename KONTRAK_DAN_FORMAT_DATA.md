# Kontrak Model & Format Data (Anggota 1 <-> Anggota 2 <-> Gen AI <-> Full-stack)

## 1. Jawaban untuk Gen AI: apakah susut bisa diprediksi dari data pembelian & penjualan?

**Data riil: tidak.** PIC menyatakan tidak ada data susut ayam yang tercatat. Kolom `susut_kg` di `dataset_harian_bersih.csv`
hanya terisi di 12 dari 211 hari, dan 5 kejadian terbesar (1.021-2.690 kg) menyumbang ~88% dari total. Itu penyesuaian hasil cek stok,
bukan penurunan bobot. PIC juga bilang stok negatif = ada penjualan yang tidak tercatat, jadi sebagian penyesuaian bisa
berasal dari pencatatan, bukan susut. Tidak ada label bobot harian per ayam/batch yang bisa dipelajari model.

**Data dummy: bisa, tapi itu mempelajari aturan yang kita tulis sendiri.** Di `dataset_dummy_siklus3hari.csv`, `susut_kg`
dibangkitkan dari sisa ayam yang belum terjual: laju susut hari 2 dan 3 diambil acak sekitar 25–50 kg per 1.000 ekor sisa
(rentang dari PIC), lalu dikalikan jumlah ekor sisa. Karena itu `susut_kg` sangat terkait dengan sisa ayam
(korelasi dengan `sisa_tercatat_hari1_kg` = 0,91 dan dengan `sisa_tercatat_hari2_kg` = 0,88).
Model yang "memprediksi" susut dari penjualan hanya menemukan kembali rumus itu. Akurasinya tinggi bukan bukti akurat di dunia nyata.

**Saran:** jangan jadikan `susut_kg` target model. Perlakukan susut sebagai parameter asumsi (rentang dari PIC) di dalam simulasi,
dan prediksi `profit_pct` / `status` dari input yang benar-benar dimasukkan pemilik.

## 2. Parameter simulasi dari PIC (dummy versi baru)
Dikonfirmasi PIC: ayam datang hari 1 (umur 1), batas operasional 3 hari. Hari 1 tidak ada susut.
Susut hari 2 dan 3 sama, ±25–50 kg per 1.000 ekor sisa (jarang >50 kg).
Sisa ayam di akhir hari 3 pasti mati dan tidak terjual (pendapatan 0).
Tidak ada obral atau diskon untuk ayam yang menyusut. Penjualan dilayani dari batch tertua dulu (FIFO).
Implementasi: laju susut diambil acak dari normal(37,5; 7) kg per 1.000 ekor, dipotong 15–60 (seed 42).
Rincian lengkap: sheet `Parameter` di `Dummy_Dataset_UMKM_Ayam.xlsx`.


## 3. Kolom data untuk Gen AI
Semua dari `dataset_harian_bersih.csv` (data riil, harian) dan `dataset_dummy_siklus3hari.csv` (SIMULASI, per siklus).
Tanpa identitas pelanggan/supplier. Daftar lengkap ada di `data_dictionary.csv`.
Isi dari Gen AI: kolom tambahan yang mereka butuhkan -> catat di sini: Tidak ada kolom tambahan. Advisor memakai kolom yang sudah tercantum di data_dictionary.csv, dan konteks siklus aktif diambil backend dari database operasional (Neon), bukan dari CSV ini.

## 4. Kontrak fungsi model (Anggota 2 -> dasbor)
Buat `model_siklus.py` di folder dasbor berisi:

```python
def predict_cycle(total_ayam_kg, harga_beli_per_kg, harga_jual_per_kg,
                  penjualan_kg, hari_mulai=0) -> dict:
    # penjualan_kg = [h1, h2, h3]; hari yang belum terjadi = None (minimal h1 terisi)
    # hari_mulai: 0=Senin ... 6=Minggu
    return {
        "profit_pct": -4.2,            # WAJIB, % dari biaya beli
        "status": "Rugi",              # WAJIB: "Untung" | "Impas" | "Rugi" (|profit| <= 0,5% = Impas)
        "hari_terisi": 2,              # WAJIB: jumlah hari yang diisi
        "profit_rp": -2400000,         # opsional
        "proba": {"Untung": .2, "Impas": .1, "Rugi": .7},  # opsional
        "model": "RandomForest v1",    # opsional
    }
```
Dasbor memanggilnya 1x untuk setelah hari 1, 2x setelah hari 2, 3x setelah hari 3 (data hari berikutnya = None).
Jika file ini belum ada, dasbor memakai estimator sementara (aturan sederhana, bukan ML) dan menampilkan labelnya.

## 5. Menjalankan dasbor
```
pip install -r requirements.txt
streamlit run app.py
```
Upload file harus memuat kolom yang sama dengan `dataset_harian_bersih.csv` (kolom wajib ada di `config.py: KOLOM_WAJIB`).
Dasbor menolak file bila kolom hilang, tanggal ganda/tidak valid, atau ada nilai negatif/kosong pada kg/rupiah.
