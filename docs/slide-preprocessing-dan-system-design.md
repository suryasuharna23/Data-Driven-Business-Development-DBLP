# Konten slide: Preprocessing dan System Design

Tiga slide.
Semua angka diambil dari `notebook.ipynb` (DBLP) dan `data_perusahaan.ipynb` (perusahaan).
Format angka mengikuti bahasa Indonesia.

## Slide 1 - Preprocessing - DBLP

**Judul:** Preprocessing - DBLP

**Isi:** lima langkah berurutan (chevron), tiap langkah satu kotak.

1. **Ekstraksi.**
   File `dblp.xml.gz` dibaca langsung tanpa dibuka ke disk.
   13,1 juta record menjadi 8 tabel Parquet: records, authorship, authors, editors, person_names, links, cites, extras.
2. **Penyaringan.**
   Dari 8,87 juta publikasi, diambil article dan inproceedings formal tahun 2021-2025 tanpa preprint CoRR.
   Hasilnya 2.059.806 paper.
3. **Sampling.**
   60.000 judul per tahun, total 300.000 judul untuk melatih model topik.
   Jumlah yang sama tiap tahun membuat topik baru seperti LLM tetap terlihat di tahun awal.
4. **TF-IDF.**
   Judul menjadi vektor kata dan frasa dua kata.
   Kata umum dan kata henti dibuang, istilah harus muncul di minimal 30 judul.
   Hasilnya 10.647 istilah.
5. **NMF.**
   Judul diuraikan menjadi 150 topik, tiap paper masuk ke satu topik.
   Sebanyak 2.054.828 paper (99,8%) mendapat topik.

**Panel kesimpulan (kanan atau bawah):**
- Angka besar: 150 topik.
- Tabel `authorship` dan `records` terhubung lewat `key`, sehingga setiap topik dapat ditelusuri sampai ke penulis dan venue.
- Lima topik lolos syarat volume dan pertumbuhan (minimal 1.000 paper pada 2025, CAGR minimal 30%): large language models, diffusion, contrastive learning, federated learning, vision transformer.

## Slide 2 - Preprocessing - data perusahaan

**Judul:** Preprocessing - data perusahaan

**Isi kiri:** tabel enam kolom yang dibuang.

| Kolom | Alasan dibuang |
|---|---|
| hq_country | 99% berisi USA |
| primary_market | 86% berisi Global |
| deployment_model | 97% berisi Cloud |
| embed_text | gabungan kolom lain, dibentuk ulang |
| company_age | turunan dari founded_year |
| stage_rank | turunan dari funding_stage |

**Isi tengah:** dua kolom baru.
- **ukuran_perusahaan:** Mikro (sampai 10 karyawan), Kecil (11 sampai 50), Menengah (51 sampai 250), Besar (di atas 250).
- **profil_teks:** nama, industri, model bisnis, model pendapatan, pelanggan, tagline, dan value proposition digabung menjadi satu teks.
  Contoh: "InsightTrack is a Martech company (B2B, Licensing) serving Developers. AI for Devs. Streamlines code reviews with AI insights, boosting productivity."
(alasannya apa aja masukin ginian? masukin juga, fokus kan ke si perusahaan dia topik dan bergerak di bidang mana gitu, mungkin info2 tambahan jg bisa yg bisa relate dengan dblpnya)

**Isi kanan:** hasil pemeriksaan.
- 0 nilai kosong.
- 0 nama perusahaan ganda.
- 0 angka negatif.
- Pendanaan 0 hanya pada 107 perusahaan Bootstrapped, sehingga dipertahankan.
(ini diatas masukin ke EDA aja ntar)

**Kolom akhir (14):** name, industry, business_model, revenue_model, target_customer, funding_stage, founded_year, num_employees, ukuran_perusahaan, funding_total_usd_m, annual_revenue_usd_m, tagline, value_prop, profil_teks.

## Slide 3 - System design

**Judul:** System design

**Isi:** diagram milik tim (Input, Preprocessing, RAG, Output, dengan Data Perusahaan dan Data DBLP masuk ke RAG), diikuti penjelasan tiap komponen.

| Komponen | Penjelasan |
|---|---|
| Input (data perusahaan pelanggan) | Latar belakang perusahaan klien, produk, dan bidang yang sedang dikembangkan, ditulis oleh klien. |
| Preprocessing | Teks klien dirapikan dan diubah ke format profil teks yang sama dengan dataset perusahaan (slide 2), sehingga industri, pelanggan, model bisnis, dan ukuran terbaca seragam. |
| Data Perusahaan | 10.196 profil perusahaan sebagai pembanding. RAG mengambil perusahaan serupa pada industri, ukuran, dan tahap pendanaan yang sama untuk menyesuaikan rekomendasi dengan kondisi klien. |
| Data DBLP | 2,06 juta paper formal 2021-2025 dengan topik (slide 1), pertumbuhan topik, penulis, dan venue. Sumber arah teknologi dan calon peneliti. |
| RAG | Retrieval mencocokkan profil klien dengan topik dan paper DBLP serta perusahaan serupa. Generation, yaitu LLM, menyusun jawaban dari hasil retrieval. |
| Output | Arah pengembangan: topik riset yang tumbuh dan sesuai dengan produk klien. Rekomendasi peneliti: penulis teratas, kelompok co-author, dan venue per topik yang dapat dihubungi. |

**Kesimpulan:** satu profil perusahaan masuk, satu laporan berisi arah pengembangan dan daftar peneliti keluar.
