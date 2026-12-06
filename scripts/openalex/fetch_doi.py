"""Langkah 5 (tambahan): ambil DOI untuk karya perusahaan sasaran, dipakai sebagai kunci jawaban pencocokan DBLP-OpenAlex.

Snapshot company_works.parquet tidak menyimpan DOI, jadi DOI diambil ulang per wid (50 wid per permintaan).
Hasil: data/external/openalex_doi/d_XXXX.json, lalu data/openalex/company_doi.parquet (wid, doi).
Skrip melewati berkas yang sudah ada, jadi bisa dijalankan ulang bila jatah harian habis.
"""
import glob, json, os, time, urllib.parse, urllib.request
import pandas as pd

D = "data/external/openalex_doi/"
os.makedirs(D, exist_ok=True)
wids = list(pd.read_parquet("data/openalex/company_works.parquet").wid)
CH = 50
rem = None
for i in range(0, len(wids), CH):
    fn = D + f"d_{i // CH:04d}.json"
    if os.path.exists(fn):
        continue
    q = urllib.parse.urlencode({"filter": "openalex_id:" + "|".join(wids[i:i + CH]), "per_page": CH, "select": "id,doi"})
    for att in range(3):
        try:
            resp = urllib.request.urlopen(urllib.request.Request("https://api.openalex.org/works?" + q, headers={"User-Agent": "research-script/1.0"}), timeout=120)
            break
        except Exception:
            if att == 2:
                raise
            time.sleep(3)
    rem = resp.headers.get("x-ratelimit-remaining")
    json.dump(json.load(resp), open(fn, "w"))
    if rem is not None and int(rem) < 150:
        raise SystemExit(f"jatah harian menipis (sisa {rem}); jalankan ulang besok")
    time.sleep(0.25)

rows = []
for f in sorted(glob.glob(D + "d_*.json")):
    for w in json.load(open(f))["results"]:
        rows.append(dict(wid=w["id"].split("/")[-1], doi=(w.get("doi") or "").replace("https://doi.org/", "").lower() or None))
df = pd.DataFrame(rows).drop_duplicates("wid")
df.to_parquet("data/openalex/company_doi.parquet", index=False)
print(f"karya: {len(wids)} | terambil: {len(df)} | punya DOI: {df.doi.notna().sum()} | sisa jatah: {rem}")
