"""Langkah 4: ringkas JSON mentah OpenAlex menjadi snapshot Parquet di data/openalex/ (dibaca notebook).

Hanya kolom yang dipakai notebook yang disimpan:
- companies_cs.parquet, target_companies.parquet : salinan dari langkah 1-2
- company_works.parquet        : satu baris per karya perusahaan sasaran (wid, title, year, topic, subfield)
- company_authorships.parquet  : satu baris per penulis x institusi (wid, pos, author, name, inst, inst_type);
                                  penulis tanpa institusi tetap tercatat dengan inst kosong
- topic_training_works.parquet : data latih pengklasifikasi (wid, source, title, year, doi, topic, subfield)
"""
import glob, json, os, shutil
import pandas as pd

W, T, OUT = "data/external/openalex_works/", "data/external/openalex_train/", "data/openalex/"
os.makedirs(OUT, exist_ok=True)
for f in ("companies_cs.parquet", "target_companies.parquet"):
    shutil.copy(W + f, OUT + f)

works, auth = {}, []
for f in sorted(glob.glob(W + "w_c*_p*.json")):
    for w in json.load(open(f))["results"]:
        wid = w["id"].split("/")[-1]
        if wid in works:
            continue
        pt = w.get("primary_topic") or {}
        works[wid] = dict(wid=wid, title=w.get("title"), year=w.get("publication_year"),
                          topic=pt.get("display_name"), subfield=(pt.get("subfield") or {}).get("display_name"))
        for i, a in enumerate(w["authorships"]):
            for x in a["institutions"] or [{}]:
                auth.append(dict(wid=wid, pos=i + 1, author=(a["author"].get("id") or "").split("/")[-1],
                                 name=a["author"].get("display_name"),
                                 inst=(x.get("id") or "").split("/")[-1] or None, inst_type=x.get("type")))
pd.DataFrame(works.values()).to_parquet(OUT + "company_works.parquet", index=False)
pd.DataFrame(auth).to_parquet(OUT + "company_authorships.parquet", index=False)

tr = {}
for f in sorted(glob.glob(T + "rand_s*_p*.json")) + sorted(glob.glob(T + "topup_*.json")):
    src = "random" if "/rand_" in f else "topup"
    for w in json.load(open(f))["results"]:
        pt = w.get("primary_topic")
        # sampel acak disimpan utuh (juga pembanding populasi CS); top-up hanya yang berjudul. Notebook melatih dari yang berjudul.
        if pt and (w.get("title") or src == "random") and w["id"] not in tr:
            tr[w["id"]] = dict(wid=w["id"].split("/")[-1], source=src, title=w["title"], year=w.get("publication_year"),
                               doi=w.get("doi"), topic=pt["display_name"], subfield=pt["subfield"]["display_name"])
pd.DataFrame(tr.values()).to_parquet(OUT + "topic_training_works.parquet", index=False)

for f in sorted(os.listdir(OUT)):
    print(f"{f:32s} {os.path.getsize(OUT + f) / 1e6:5.1f} MB")
