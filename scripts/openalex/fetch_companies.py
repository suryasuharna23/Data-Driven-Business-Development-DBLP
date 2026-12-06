"""Langkah 1: institusi OpenAlex bertipe company yang punya topik CS, lalu hitung perkiraan paper CS 2021-2025.

Hasil: data/external/openalex_works/companies_cs.parquet
Kolom: id, name, cc (negara), works (seluruh karya), w2125 (karya 2021-2025), cs_share (porsi topik CS),
       cs_lifetime (jumlah topik CS), home (situs), cs2125 = w2125 x cs_share (perkiraan paper CS 2021-2025).
"""
import glob, json, os, time, urllib.parse, urllib.request
import pandas as pd

PAGES = "data/external/openalex_institutions/"
OUT = "data/external/openalex_works/"
os.makedirs(PAGES, exist_ok=True); os.makedirs(OUT, exist_ok=True)

rem = None
for pg in range(1, 51):                                   # 50 halaman x 200 = 10.000 institusi teratas menurut works_count
    fn = PAGES + f"p{pg:03d}.json"
    if os.path.exists(fn):
        continue
    q = urllib.parse.urlencode({"filter": "type:company,topics.field.id:17", "per_page": 200, "page": pg, "sort": "works_count:desc",
                                "select": "id,display_name,country_code,works_count,counts_by_year,topics,homepage_url"})
    req = urllib.request.Request("https://api.openalex.org/institutions?" + q, headers={"User-Agent": "research-script/1.0"})
    resp = urllib.request.urlopen(req, timeout=90)
    rem = resp.headers.get("x-ratelimit-remaining")
    d = json.load(resp); json.dump(d, open(fn, "w"))
    if not d["results"]:
        break
    if rem is not None and int(rem) < 250:
        raise SystemExit(f"jatah harian menipis (sisa {rem}); jalankan ulang besok")
    time.sleep(0.25)

rows = []
for f in sorted(glob.glob(PAGES + "p*.json")):
    for r in json.load(open(f))["results"]:
        tp = r.get("topics") or []
        tot = sum(t["count"] for t in tp) or 1
        cs = sum(t["count"] for t in tp if t["field"]["id"].endswith("/17"))
        w = sum(c["works_count"] for c in r["counts_by_year"] if 2021 <= c["year"] <= 2025)
        rows.append(dict(id=r["id"].split("/")[-1], name=r["display_name"], cc=r["country_code"], works=r["works_count"],
                         w2125=w, cs_share=cs / tot, cs_lifetime=cs, home=r.get("homepage_url")))
d = pd.DataFrame(rows)
d["cs2125"] = d.w2125 * d.cs_share
d.to_parquet(OUT + "companies_cs.parquet")
print("perusahaan:", len(d), "| sisa jatah:", rem)
