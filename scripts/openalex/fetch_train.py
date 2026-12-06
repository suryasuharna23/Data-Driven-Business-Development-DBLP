"""Langkah 3: data latih pengklasifikasi judul -> topik OpenAlex.

A. Sampel acak karya CS (article, 2021-2025): 4 seed x 10.000 karya.
B. Daftar topik CS (field 17).
C. Top-up: untuk topik dengan < 100 contoh di sampel acak, ambil 200 karya acak dari topik itu.
Hasil: data/external/openalex_train/
"""
import collections, glob, json, os, time, urllib.parse, urllib.request

D = "data/external/openalex_train/"
os.makedirs(D, exist_ok=True)
BASE = "primary_topic.field.id:17,publication_year:2021-2025,type:article"
SEL = "id,doi,title,publication_year,primary_topic"
state = {"rem": None}

def call(url, fn):
    if os.path.exists(D + fn):
        return json.load(open(D + fn))
    for att in range(3):
        try:
            resp = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"}), timeout=120)
            break
        except Exception:
            if att == 2:
                raise
            time.sleep(3)
    state["rem"] = resp.headers.get("x-ratelimit-remaining")
    r = json.load(resp); json.dump(r, open(D + fn, "w"))
    if state["rem"] and int(state["rem"]) < 150:
        raise SystemExit(f"jatah harian menipis (sisa {state['rem']}); jalankan ulang besok")
    time.sleep(0.2)
    return r

for seed in (11, 12, 13, 14):
    for page in range(1, 51):
        q = urllib.parse.urlencode({"filter": BASE, "sample": 10000, "seed": seed, "per_page": 200, "page": page, "select": SEL})
        call("https://api.openalex.org/works?" + q, f"rand_s{seed}_p{page:02d}.json")
    print("sampel acak seed", seed, "selesai | sisa jatah:", state["rem"], flush=True)

topics = []
for page in (1, 2):
    q = urllib.parse.urlencode({"filter": "field.id:17", "per_page": 200, "page": page, "select": "id,display_name,works_count"})
    topics += call("https://api.openalex.org/topics?" + q, f"topics_p{page}.json")["results"]

cnt, seen = collections.Counter(), set()
for f in glob.glob(D + "rand_s*_p*.json"):
    for w in json.load(open(f))["results"]:
        if w["id"] in seen or not w.get("title") or not w.get("primary_topic"):
            continue
        seen.add(w["id"]); cnt[w["primary_topic"]["id"]] += 1

need = [t for t in topics if cnt[t["id"]] < 100 and t["works_count"] > 0]
print("topik CS:", len(topics), "| perlu top-up:", len(need), flush=True)
for t in need:
    tid = t["id"].split("/")[-1]
    q = urllib.parse.urlencode({"filter": f"primary_topic.id:{tid},publication_year:2021-2025,type:article",
                                "sample": 200, "seed": 21, "per_page": 200, "select": SEL})
    call("https://api.openalex.org/works?" + q, f"topup_{tid}.json")
print("selesai | sisa jatah:", state["rem"])
