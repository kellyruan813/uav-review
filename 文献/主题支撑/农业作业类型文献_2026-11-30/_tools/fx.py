import json,re,os,sys
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ctx(code,kws,maxn=2,w=120,pages=None):
    p=os.path.join(BASE,"_cand","text",f"{code}.json")
    if not os.path.exists(p): print("###",code,"NO TEXT"); return
    d=json.load(open(p,encoding="utf-8")); print("###",code)
    for kw in kws:
        n=0
        for pg in d["pages"]:
            if pages and pg["p"] not in pages: continue
            t=pg["t"].replace("\n"," ")
            for m in re.finditer(kw,t,re.I):
                print(f"  p{pg['p']} [{kw}] {t[max(0,m.start()-w):m.start()+w]}")
                n+=1
                if n>=maxn: break
            if n>=maxn: break
if __name__=="__main__":
    code=sys.argv[1]; kws=sys.argv[2].split("|"); mx=int(sys.argv[3]) if len(sys.argv)>3 else 2
    ctx(code,kws,mx)
