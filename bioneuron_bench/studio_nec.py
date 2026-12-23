"""NEC-D1 local reader and visual diagnostics, independent of official scoring."""
import hashlib
from collections import defaultdict
import numpy as np
from .studio import check, csvrows, entry, load, number, safe, label

PARTS="accuracy stability retention learning uncertainty adaptability efficiency recovery resources completion".split()


def intake(root):
    d=load(root/"summary.json")
    arms=d["arms"]
    check(d["version"]=="NEC-D1" and d["official"] is False and d["score"] is None
          and d["world_count"]==20 and set(arms) in [set("AB"),set("ABCD")],"unknown NEC bundle")
    for k,ext in (("worlds","json"),("trace","csv")):
        with safe(root/(k+"."+ext),256<<20).open("rb") as f:
            h=hashlib.sha256()
            for block in iter(lambda:f.read(1<<20),b""):
                h.update(block)
        check(h.hexdigest()==d[k+"_sha256"],"NEC checksum mismatch")
    times=defaultdict(list)
    series=defaultdict(list)
    ticks=defaultdict(int)
    stages=defaultdict(int)
    ops=defaultdict(int)
    for r in csvrows(root/"trace.csv"):
        a,w=r["arm"],int(r["world"])
        key=a,w
        s=int(r["stage"])
        check(a in arms and 0<=w<20 and int(r["tick"])==ticks[key]<11000
              and 1<=s<=5 and s-stages[key] in (0,1),"invalid event ordering")
        stages[key]=s
        ticks[key]+=1
        ops[a]+=int(number(r["ops"],number(r["budget"])))
        if r["kind"]=="test":
            times[a].append(number(r["latency_ms"]))
        if w==0:
            series[a].append(r)
    models=[]
    for a,v in sorted(arms.items()):
        check(all(stages[a,w]==5 for w in range(20)) and len(times[a])==v["tests"]*20
              and abs(ops[a]-v["ops"]*20)<1e-5,"incomplete NEC trace")
        check([s["stage"] for s in v["stages"]]==[1,2,3,4,5],"incomplete stage array")
        m=entry(label(d["model"])+" / "+a,"D1","Local / digest checked","NEC-D1")
        m["candidate"]=number(v["candidate"],100000)
        m["details"]=dict(arm=v,effects=d["effects"],hardware=d["hardware"],
                          trace_sha256=d["trace_sha256"],worlds_sha256=d["worlds_sha256"])
        m["categories"]={p:number(v["components"][p],100000) for p in PARTS}
        m["rows"]=[dict(axis=label(r["name"]),level=r["stage"],accuracy=number(r["accuracy"],1))
                   for r in v["stages"]]
        metrics=m["metrics"]
        for k in ("accuracy","best_stage","worst_stage","retention","forgetting","coverage",
                  "final_decline","recovery_change","unsolvable_detection","latency_ms"):
            metrics[k]=number(v[k],1e10,-1)
        metrics.update(ops=ops[a],panel_seconds=number(d["seconds"]),
                       p95_ms=float(np.percentile(times[a],95)),
                       p99_ms=float(np.percentile(times[a],99)))
        models.append(m)
    return models,(d,series)


def charts(d,series):
    from .studio_charts import gridpage,style,absent,COLORS,TEAL,CORAL,MUTE,BLUE
    arms=sorted(series)
    a=arms[-1]
    rows=series[a]
    test=[r for r in rows if r["kind"]=="test"]
    yes=[r for r in test if r["solvable"]=="1"]
    no=[r for r in test if r["solvable"]=="0"]
    note=f"World 0  /  {a}  /  event tick     |     gray stage   •   teal rest   •   violet modulation   •   blue rule   •   red fault"

    def arr(items,key):
        return np.array([number(r[key]) if r[key] else np.nan for r in items])

    def line(ax,title,items,value,color=TEAL,unit=False):
        style(ax,title)
        x=arr(items,"tick")
        y=arr(items,value) if isinstance(value,str) else value
        if not np.isfinite(y).any():
            return absent(ax)
        ax.plot(x,y,color=color,lw=1.1)
        if unit:
            ax.set_ylim(-.04,1.04)
        low,high=ax.get_xlim()
        for key,c in (("stage",MUTE),("rest",TEAL),("mod",COLORS[3]),("rule",BLUE),("fault",CORAL)):
            z=[int(r["tick"]) for r in rows if low<=int(r["tick"])<=high and
               (float(r["modulation"])>0 if key=="mod" else r["marker"]==key)]
            if z:
                for block in np.split(z,np.where(np.diff(z)>1)[0]+1):
                    if len(block)>1:
                        ax.axvspan(block[0],block[-1]+1,color=c,alpha=.17)
                    else:
                        ax.axvline(block[0],color=c,lw=1.1,alpha=.65)

    f,ax=gridpage("Endurance   /   trailing 32 answerable tests",note,3,2)
    line(ax[0],"All five stages · accuracy",rows,"moving",unit=True)
    for i,stage in enumerate(d["arms"][a]["stages"],1):
        part=[r for r in rows if int(r["stage"])==i]
        line(ax[i],str(i)+"   "+stage["name"],part,"moving",unit=True)
    yield f

    f,ax=gridpage("Retention and uncertainty",note,3,2)
    line(ax[0],"Cumulative accuracy",yes,"cumulative",unit=True)
    recall=arr(rows,"retention")
    first=recall[np.isfinite(recall)]
    line(ax[1],"Anchor loss · initial minus latest recall",rows,
         (first[0]-recall) if first.size else recall,CORAL)
    line(ax[2],"Thirty-two test moving accuracy",yes,"moving",unit=True)
    line(ax[3],"Confidence · all tests",test,"confidence",BLUE,True)
    line(ax[4],"Unsolvable · cumulative detection",no,
         np.cumsum(1-arr(no,"answered"))/np.arange(1,len(no)+1),unit=True)
    line(ax[5],"Weight change · absolute sum",rows,"weight_l1",CORAL)
    yield f

    f,ax=gridpage("Resource profile",note,3,2)
    line(ax[0],"Sampled process memory · MiB",rows,arr(rows,"ram_bytes")/2**20)
    line(ax[1],"VRAM · bytes",rows,"vram_bytes")
    line(ax[2],"Energy · J",rows,"energy_j")
    line(ax[3],"Cumulative operation charges",rows,arr(rows,"ops").cumsum())
    line(ax[4],"Response latency · microseconds",test,arr(test,"latency_ms")*1000,BLUE)
    line(ax[5],"Stage limit · operations",rows,"budget",CORAL)
    yield f

    f,ax=gridpage("Clock limits and intervention controls",
        "World 0   /   budgets vary by stage, so differences include task mix. Modulation is a software signal. No hardware clock changed.")
    groups=sorted(set(int(r["budget"]) for r in yes))
    for z,k,title,c in ((ax[0],"correct","Accuracy by limit",BLUE),(ax[1],"ops","Charged operations by limit",TEAL)):
        style(z,title+" · answerable tests")
        z.bar(list(map(str,groups)),[arr([r for r in yes if int(r["budget"])==g],k).mean()
                                    for g in groups],color=c)
    style(ax[2],"Pre/post transition probes · anchor accuracy")
    for idx,k in enumerate(arms):
        y=[]
        for s in range(1,5):
            for marker in ("pre_rest","post_rest"):
                p=[r for r in series[k] if int(r["stage"])==s and r["marker"]==marker]
                check(len(p)==32,"missing transition probes")
                y.append(arr(p,"correct").mean())
        ax[2].plot(range(8),y,color=COLORS[idx],label=k,marker="o",ls="--" if idx%2 else "-")
    ax[2].set_xticks(range(8),[f"{s} {p}" for s in range(1,5) for p in ("pre","post")])
    ax[2].legend(fontsize=8,ncol=len(arms))
    style(ax[3],"Modulation · accuracy difference by stage")
    if "D" in arms:
        for i,(u,v) in enumerate([("C","A"),("D","B")]):
            delta=[]
            for s in range(1,6):
                def acc(k):
                    return arr([r for r in series[k] if int(r["stage"])==s and r["solvable"]=="1"],"correct").mean()
                delta.append(acc(u)-acc(v))
            ax[3].plot(np.arange(1,6),delta,label=u+" minus "+v,marker="o" if not i else "x",color=COLORS[i])
        ax[3].set_xticks(range(1,6))
        ax[3].legend(fontsize=8)
    else:
        absent(ax[3],"No modulation arm")
    yield f

    f,ax=gridpage("Endurance   /   all 20 worlds",
        "A continuous   •   B rest   •   C modulation   •   D both. Candidate points are experimental. Each world has equal weight.")
    for box,k,title in zip(ax,["candidate","accuracy","retention","coverage"],
                           ["Stage points","Accuracy","Anchor recall","Answerable coverage"]):
        style(box,title)
        for i,key in enumerate(arms):
            box.bar(np.arange(1,6)+.18*(i-(len(arms)-1)/2),
                    [number(s[k]) for s in d["arms"][key]["stages"]],
                    width=.18,color=COLORS[i],label=key)
        box.set_xticks(range(1,6))
        box.legend(fontsize=8,ncol=len(arms),loc="upper right")
        box.margins(y=.22)
    yield f

    f,ax=gridpage("Points and costs   /   all 20 worlds",
        "Mean points and candidate totals. Final decline = stage 1 minus 5. Recovery = stage 5 minus 4. Total ops sum every arm event.",1,2)
    for box in ax:
        box.axis("off")
    names=PARTS+["candidate"]
    metrics=["best_stage","worst_stage","accuracy","coverage","forgetting","final_decline",
             "recovery_change","unsolvable_detection","latency_ms","ops"]
    for z,keys in zip(ax,[names,metrics]):
        values=[]
        for k in keys:
            row=[k.replace("_"," ").capitalize()]
            for key in arms:
                v=d["arms"][key]
                x=v["components"][k] if k in PARTS and keys is names else v[k]
                row.append(f"{x*20:,.0f}" if k=="ops" else f"{x:,.4g}")
            values.append(row)
        tab=z.table(cellText=values,colLabels=["Quantity"]+arms,cellLoc="right",
                    colWidths=[.45]+[.55/len(arms)]*len(arms),bbox=(0,.05,1,.92))
        tab.auto_set_font_size(False)
        tab.set_fontsize(8)
        for (i,j),cell in tab.get_celld().items():
            cell.set_edgecolor("white")
            cell.set_facecolor(BLUE if i==0 else "#e4eef4" if i%2 else "white")
            if i==0:
                cell.get_text().set_color("white")
    f.text(.09,.08,f"Panel time including controls and tracing    {d['seconds']:.2f} s",color=MUTE)
    yield f
