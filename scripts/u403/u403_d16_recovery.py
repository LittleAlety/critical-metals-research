#!/usr/bin/env python3
"""U403 D16 original public workbook retrieval and descriptive re-audit.
No raw binary or row-level data committed. D16 is literature compilation, not independent M3.
"""
import urllib.request, json, hashlib, io, itertools, collections, statistics, time
import openpyxl
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"U403-research-data-audit/1.0"}),timeout=18) as r:
        return r.read(20_000_001)
attempts=[]
blob=None
try:
    meta=json.loads(get("https://api.figshare.com/v2/articles/20073528"))
    assert meta["doi"].lower()=="10.1021/jacsau.2c00122.s002"
    f=next(x for x in meta["files"] if x["name"]=="au2c00122_si_002.xlsx")
    blob=get(f.get("downloadUrl") or f.get("download_url") or ("https://api.figshare.com/v2/file/download/"+str(f["id"])))
    assert len(blob)==f["size"] and blob[:4]==b"PK\x03\x04"
    if f.get("computed_md5"): assert hashlib.md5(blob).hexdigest()==f["computed_md5"]
    attempts.append({"route":"figshare","status":"OK","license":meta.get("license",{}).get("name"),"file_id":f["id"]})
except Exception as e:
    attempts.append({"route":"figshare","status":"BLOCKED","error":str(e)[:250]});blob=None
if blob is None:
    try:
        blob=get("https://pmc.ncbi.nlm.nih.gov/articles/instance/9241157/bin/au2c00122_si_002.xlsx")
        assert blob[:4]==b"PK\x03\x04"
        attempts.append({"route":"PMC","status":"OK"})
    except Exception as e:
        attempts.append({"route":"PMC","status":"BLOCKED","error":str(e)[:250]});blob=None
if blob is None:
    def observed_brackets():
    groups=collections.defaultdict(list)
    for r in rows:
        k=(r["fp"],r["ref"],r["lig"],r["T"],r["ra"],r["rb"],r["sol"])
        groups[k].append(r)
    out=[]
    eps=__import__("math").log10(1.1)
    for key,rs in groups.items():
        fp,ref,lig,T,ra,rb,sol=key
        for a,b,label in pairs:
            d=collections.defaultdict(lambda:collections.defaultdict(list))
            for r in rs:
                if r["acid"] is None: continue
                d[round(float(r["acid"]),3)][r["el"]].append(r["D"])
            obs={x:statistics.mean(p[a])-statistics.mean(p[b]) for x,p in d.items() if a in p and b in p}
            points=sorted(obs)
            for x,y in zip(points,points[1:]):
                dx,dy=obs[x],obs[y]
                if abs(dx)<=eps or abs(dy)<=eps or dx*dy>=0: continue
                rt=.008314462618*float(T)
                # interpolation is descriptive only; no independent prediction, activity or monotonicity.
                out.append({"reference":ref,"fingerprint_id":hashlib.sha256(repr(fp).encode()).hexdigest()[:16],"pair":label,"ligand_mM":lig,"T_K":T,"solvent_blend_ratio":[ra,rb],"nominal_acid_M_bracket":[x,y],"log10_alpha":[dx,dy],"g_kJmol":[-rt*__import__("math").log(10)*dx,-rt*__import__("math").log(10)*dy],"nominal_linear_interpolation_M":x+(y-x)*(-dx)/(dy-dx),"status":"RETROSPECTIVE_OBSERVED_BRACKET_ONLY"})
    return out
print("U403_D16_RESULT="+json.dumps({"status":"BLOCKED","attempts":attempts}));raise SystemExit(0)
wb=openpyxl.load_workbook(io.BytesIO(blob),read_only=True,data_only=True)
rows=[]; headers=None
for sheet in ["training set","validation set"]:
    it=wb[sheet].iter_rows(values_only=True)
    hdr=list(next(it));I={h:i for i,h in enumerate(hdr) if h}
    if headers is None: headers=hdr
    assert headers==hdr
    # Include all explicitly labeled solvent descriptors if available; no identity implied by equal fingerprints.
    # Some headers may contain numerical feature IDs. Only textual solvent headers selected.
    sol=[i for i,h in enumerate(hdr) if isinstance(h,str) and ("solvent" in h.lower() or "diluent" in h.lower())]
    for r in it:
        if r[I["log_D"]] is None: continue
        rows.append({"fp":tuple(r[:2048]),"lig":r[I["ligand c.c./mM"]],"acid":r[I["acid c.c./M"]],"T":r[I["temperature"]],"ra":r[I["volume ratio of solvent a"]],"rb":r[I["volume ratio of solvent b"]],"ref":r[I["reference"]],"el":r[I["Atomic Number_metal "]],"D":float(r[I["log_D"]]),"sol":tuple(r[i] for i in sol)})
pairs=[(60,66,"Nd/Dy"),(57,58,"La/Ce"),(60,65,"Nd/Tb"),(64,65,"Gd/Tb"),(68,67,"Er/Ho"),(59,60,"Pr/Nd")]
def audit(mode,eps):
    groups=collections.defaultdict(list)
    for r in rows:
        k=(r["fp"],) if mode=="legacy" else (r["fp"],r["ref"],r["lig"],r["T"],r["ra"],r["rb"],r["sol"])
        groups[k].append(r)
    out=[]
    for a,b,label in pairs:
        flips=tot=usable=0
        refs=set()
        for k,rs in groups.items():
            d=collections.defaultdict(lambda:collections.defaultdict(list))
            for r in rs:
                if r["acid"] is None: continue
                d[round(float(r["acid"]),3)][r["el"]].append(r["D"])
            obs={x:statistics.mean(p[a])-statistics.mean(p[b]) for x,p in d.items() if a in p and b in p}
            if len(obs)<2: continue
            usable+=1
            refs.update(r["ref"] for r in rs)
            for x,y in itertools.combinations(sorted(obs),2):
                dx,dy=obs[x],obs[y]
                if abs(dx)<=eps or abs(dy)<=eps: continue
                tot+=1;flips+=(dx>0)!=(dy>0)
        out.append({"pair":label,"groups":usable,"comparisons":tot,"flips":flips,"source_refs":len(refs)})
    return out
print("U403_D16_RESULT="+json.dumps({"status":"RECOVERED_DESCRIPTIVE","attempts":attempts,"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"rows":len(rows),"references":len(set(r["ref"] for r in rows)),"solvent_headers":[headers[i] for i in sol],"legacy":audit("legacy",.02),"reference_condition_matched":audit("matched",.02),"matched_practical_threshold":audit("matched",__import__("math").log10(1.1)),"observed_brackets":observed_brackets(),"scope":"Fingerprint/reference/recorded condition matching only; actual acid chemistry, O/A, activities, molecular identity and equilibrium uncertainty not independently certified. No source-family blind use."},ensure_ascii=True))
