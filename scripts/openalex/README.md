# Pengambilan data OpenAlex

Notebook **tidak** menjalankan skrip di folder ini. Notebook membaca snapshot yang sudah dibekukan di `data/openalex/`,
supaya semua anggota tim mendapat angka yang sama. Skrip di sini mencatat cara snapshot itu dibuat, dan dipakai
hanya bila data ingin diperbarui.

API OpenAlex dipakai tanpa kunci. Setiap permintaan daftar memakai jatah harian bersama (cek header
`x-ratelimit-remaining`); tanpa kunci, paging memakai `page=` (maksimal 10.000 hasil), bukan `cursor`.
Karena jatah harian, pengambilan lengkap bisa butuh lebih dari satu hari; setiap skrip melewati berkas yang sudah ada,
jadi cukup dijalankan ulang keesokan harinya.

Jalankan dari root repo, berurutan:

| Urutan | Skrip | Hasil (di `data/external/`, tidak masuk git) |
|---|---|---|
| 1 | `fetch_companies.py` | institusi bertipe *company* dengan topik CS (field 17) -> `openalex_works/companies_cs.parquet` |
| 2 | `fetch_works.py` | perusahaan sasaran (5-199 perkiraan paper CS 2021-2025, porsi CS >= 40%) -> `target_companies.parquet`, lalu karya CS 2021-2025 mereka -> `w_c*_p*.json` |
| 3 | `fetch_train.py` | sampel acak karya CS 2021-2025 (4 x 10.000) + top-up topik yang kurang dari 100 contoh -> `openalex_train/` |
| 4 | `build_snapshot.py` | ringkas semua berkas di atas menjadi Parquet di `data/openalex/` (yang dibaca notebook) |
| 5 | `fetch_doi.py` | DOI tiap karya perusahaan sasaran (50 wid per permintaan) -> `openalex_doi/` lalu langsung `data/openalex/company_doi.parquet`; dipakai notebook untuk menautkan paper ke DBLP lewat DOI |

Snapshot yang ada di repo diambil pada 6 Desember 2026.
