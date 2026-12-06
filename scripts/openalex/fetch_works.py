"""Langkah 2: pilih perusahaan sasaran, lalu ambil karya CS 2021-2025 mereka.

Perusahaan sasaran = 5 <= perkiraan paper CS 2021-2025 < 200 dan porsi topik CS >= 40%.
Satu permintaan memuat 50 perusahaan sekaligus (filter OR pada institutions.id).
Hasil: data/external/openalex_works/target_companies.parquet dan w_cXX_pYY.json
"""
import json, os, time, urllib.parse, urllib.request
import pandas as pd

D = "data/external/openalex_works/"
c = pd.read_parquet(D + "companies_cs.parquet")
tgt = c[(c.cs2125 >= 5) & (c.cs2125 < 200) & (c.cs_share >= 0.4)].sort_values("cs2125", ascending=False).reset_index(drop=True)
tgt.to_parquet(D + "target_companies.parquet")
print("perusahaan sasaran:", len(tgt))

CH = 50
chunks = [list(tgt.id[i:i + CH]) for i in range(0, len(tgt), CH)]
rem = None
for ci, ids in enumerate(chunks):
    for page in range(1, 51):
        fn = D + f"w_c{ci:02d}_p{page:02d}.json"
        if os.path.exists(fn):
            r = json.load(open(fn))
        else:
            q = urllib.parse.urlencode({"filter": "institutions.id:" + "|".join(ids) + ",primary_topic.field.id:17,publication_year:2021-2025",
                                        "per_page": 200, "page": page, "sort": "publication_date:asc",
                                        "select": "id,title,publication_year,authorships,primary_topic"})
            req = urllib.request.Request("https://api.openalex.org/works?" + q, headers={"User-Agent": "research-script/1.0"})
            resp = urllib.request.urlopen(req, timeout=120)
            rem = resp.headers.get("x-ratelimit-remaining")
            r = json.load(resp); json.dump(r, open(fn, "w"))
            if rem is not None and int(rem) < 150:
                raise SystemExit(f"jatah harian menipis (sisa {rem}); jalankan ulang besok")
            time.sleep(0.25)
        if len(r["results"]) < 200:
            break
    print(f"kelompok {ci + 1}/{len(chunks)} selesai | sisa jatah: {rem}", flush=True)
