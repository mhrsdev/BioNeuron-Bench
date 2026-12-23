"""Headless, offline Studio charts. Missing measurements stay missing."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

INK="#153049"
TEAL="#00796f"
CORAL="#b64c34"
BLUE="#386aa1"
MUTE="#5c7181"
COLORS=[TEAL,BLUE,CORAL,"#8053a3"]
PAPER="#f6f8fa"


def fmt(x):
    if x is None or x=="":
        return "Not measured"
    if type(x) is str:
        return short(x,44)
    return f"{x:,.5g}"


def short(s,n=28):
    return str(s) if len(str(s))<=n else str(s)[:n-1]+"…"


def sheet(title,note):
    f=plt.figure(figsize=(14,9),facecolor=PAPER)
    f.text(.055,.94,"N E U R A L    /    R E S E A R C H     +     S T U D I O     D 1",
           color=TEAL,size=10,weight="bold")
    f.text(.945,.94,"EXPERIMENTAL    •    NO OFFICIAL SCORE",ha="right",color=CORAL,size=10,weight="bold")
    f.text(.055,.874,short(title,68),size=22,weight="bold",color=INK)
    f.text(.055,.835,short(note,136),color=MUTE,size=10)
    return f


def gridpage(title,note,r=2,c=2):
    f=sheet(title,note)
    axes=f.subplots(r,c,squeeze=False)
    f.subplots_adjust(left=.092,right=.95,bottom=.115,top=.75,wspace=.29,hspace=.64)
    return f,axes.ravel()


def style(ax,title):
    ax.set_title(title,loc="left",pad=9,fontsize=11,color=INK,fontweight="bold")
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#dee5e9",lw=.6)
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=MUTE,labelsize=8,length=0,pad=5)


def absent(ax,text="Not measured"):
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(.5,.5,text,ha="center",va="center",color=MUTE,transform=ax.transAxes)


def band(ax,labels,vals,title,color=TEAL):
    style(ax,title)
    keep=[(s,v) for s,v in zip(labels,vals) if v is not None]
    if not keep:
        return absent(ax)
    names,v=zip(*keep)
    bars=ax.barh(range(len(v)),v,color=color,height=.64)
    ax.set_yticks(range(len(v)),names)
    ax.bar_label(bars,labels=[fmt(a) for a in v],size=8,padding=3,color=INK)
    ax.margins(x=.35)
    ax.invert_yaxis()


def curve(ax,title,ys,color=BLUE):
    style(ax,title)
    if ys is None or not any(x is not None and np.isfinite(x) for x in ys):
        return absent(ax)
    ax.plot(np.arange(1,len(ys)+1),ys,color=color,marker="o" if len(ys)<=36 else None,ms=4)


def summary(models):
    f=sheet("Evidence overview","Study-level means use supplied rows. Compare only like protocols, feedback, budgets and hardware.")
    m=models[0]
    p=m["metrics"]
    n=len(models)
    tags=["Profiles","Rows","First profile · candidate","First profile · accuracy"]
    labels=[n,sum(len(z["rows"]) for z in models),m["candidate"],p.get("accuracy")]
    for j,(a,b) in enumerate(zip(tags,labels)):
        x=.055+j*.226
        f.add_artist(FancyBboxPatch((x,.685),.204,.101,boxstyle="round,pad=.006",
                     lw=0,facecolor=INK if j<2 else "#dfefed",transform=f.transFigure))
        f.text(x+.012,.75,a,color="white" if j<2 else TEAL,size=10)
        f.text(x+.012,.701,fmt(b),color="white" if j<2 else INK,size=17,weight="bold")
    names=[f"{i+1}  "+short(z["name"],16)+"  "+short(z["version"],8) for i,z in enumerate(models)]
    a=f.add_axes([.217,.14,.30,.406])
    scores=[z["metrics"].get("accuracy") for z in models]
    if any(x is not None for x in scores):
        band(a,names,scores,"Mean accuracy   /   fraction")
    else:
        band(a,names,[z["candidate"] for z in models],"Candidate points   /   diagnostic")
    f.text(.56,.585,"SOURCE REGISTER",color=TEAL,size=10,weight="bold")
    for i,z in enumerate(models):
        f.text(.56,.55-i*.036,f"{i+1:02}   {short(z['suite'],18)}   ·   {z['source']}",size=9,color=INK)
    f.text(.055,.077,"First profile    /    "+short(m["name"],48)+"   ·   "+m["source"]+
           "   ·   Unavailable values carry no credit.",size=10,color=MUTE)
    return f


def group(m,key):
    levels=sorted({r["level"] for r in m["rows"]})
    return [np.mean(a) if (a:=[r[key] for r in m["rows"] if r["level"]==j and r.get(key)!=None])
            else None for j in levels]


def card(m):
    p=m["metrics"]
    subtitle=f"{m['version']}   /   {m['suite']}   /   {m['source']}   /   Candidate {fmt(m['candidate'])}"
    f,axs=gridpage(m["name"],subtitle)
    cats=[(short(k,16),v) for k,v in m["categories"].items() if v is not None][:13]
    if len(cats)>2:
        box=axs[0].get_position()
        axs[0].remove()
        ax=f.add_axes([box.x0,box.y0+.007,box.width,box.height-.025],projection="polar")
        theta=np.linspace(0,2*np.pi,len(cats),endpoint=False)
        ax.set_xticks(theta,[k for k,v in cats],fontsize=8)
        ax.set_yticks([.5,1],[".5","1"],fontsize=7)
        ax.set_ylim(0,1)
        a=np.r_[theta,theta[0]]
        b=[v for k,v in cats]+[cats[0][1]]
        ax.plot(a,b,color=TEAL)
        ax.fill(a,b,color=TEAL,alpha=.17)
        ax.grid(color="#d6e3e3")
        ax.spines["polar"].set_visible(False)
    else:
        band(axs[0],[v[0] for v in cats],[v[1] for v in cats],"Available capabilities")
    signed=any("signed" in r for r in m["rows"])
    curve(axs[1],"Signed quality by level" if signed else "Accuracy by level",
          group(m,"signed" if signed else "accuracy"))
    ax=axs[2]
    ax.axis("off")
    for i,k in enumerate(("architecture","hardware","neurons","synapses","parameters","capacity_facts",
                          "throughput","spikes","active_fraction","overclock")):
        ax.text(0,1-i*.106,k.replace("_"," ").title(),size=9,color=MUTE,transform=ax.transAxes)
        val=p.get(k)
        if isinstance(val,list):
            val=", ".join(str(v.get("mode","?")) for v in val)
        ax.text(.31,1-i*.106,fmt(val),size=9,color=INK,transform=ax.transAxes)
    vals=p.get("latency_ms",{})
    if not isinstance(vals,dict):
        vals=dict(p50=vals,p95=p.get("p95_ms"),p99=p.get("p99_ms"))
    band(axs[3],["p50","p95","p99"],[vals.get(k) for k in ("p50","p95","p99")],
         "Reported latency quantiles   /   ms",BLUE)
    f.text(.055,.79,"First 13 available categories   /   normalized units or accuracy",size=9,color=MUTE)
    return f


def change(m):
    p=m["metrics"]
    f,axs=gridpage("Learning and cost  /  "+m["name"],m["source"]+"    ·    Order follows the supplied curve or ascending level.")
    curve(axs[0],"Learning   /   supplied series",p.get("learning_curve") or group(m,"learning"))
    forgetting=[None if x is None else 1-x for x in group(m,"retention")]
    curve(axs[1],"Forgetting   /   supplied or 1 − retention",
          p.get("forgetting_curve") or forgetting,CORAL)
    band(axs[2],["RAM","VRAM"],[None if v is None else v/1048576 for v in
         (p.get("ram_peak_bytes",p.get("ram_bytes")),p.get("vram_peak_bytes",p.get("vram_bytes")))],
         "Memory   /   MiB, reported values")
    ax=axs[3]
    items=p.get("overclock") if isinstance(p.get("overclock"),list) else m["rows"]
    field=next((k for k in ("ops","wall_s","latency_ms") if
                any(r.get(k) is not None and r.get("accuracy") is not None for r in items)),None)
    style(ax,"Accuracy by cost   /   "+(field or "no cost pair"))
    if field:
        pts=[(r[field],r["accuracy"]) for r in items
             if r.get(field) is not None and r.get("accuracy") is not None]
        ax.scatter(*zip(*pts),s=28,color=TEAL,alpha=.7)
    else:
        absent(ax)
    return f


def maps(m):
    rows=m["rows"]
    axes=list(dict.fromkeys(r["axis"] for r in rows))
    levels=sorted({r["level"] for r in rows})
    measure="signed" if any("signed" in r for r in rows) else "accuracy"
    table={}
    for r in rows:
        if r.get(measure) is not None:
            table.setdefault((r["axis"],r["level"]),[]).append(r[measure])
    for i in range(0,len(axes),15):
        for j in range(0,len(levels),12):
            f=sheet("Test and level   /   "+m["name"],m["source"]+"    ·    Mean "+measure+
                    " across supplied replicates. Blank cells are unavailable.")
            ax=f.add_axes([.285,.12,.63,.625])
            sub=axes[i:i+15]
            lev=levels[j:j+12]
            data=np.array([[np.mean(table.get((k,l),[np.nan])) for l in lev] for k in sub])
            img=ax.imshow(data,cmap="RdYlGn",vmin=-1 if measure=="signed" else 0,vmax=1,aspect="auto")
            ax.set_yticks(range(len(sub)),[short(k,35) for k in sub],fontsize=9)
            ax.set_xticks(range(len(lev)),["L"+str(n) for n in lev])
            ax.xaxis.tick_top()
            ax.tick_params(length=0,pad=8)
            ax.spines[:].set_visible(False)
            for (y,x),v in np.ndenumerate(data):
                if np.isfinite(v):
                    tone=img.norm(v)
                    ax.text(x,y,f"{v:.3f}",ha="center",va="center",size=8,
                            color="white" if tone>.82 or tone<.18 else INK)
            yield f


def graph(m):
    f=sheet("Declared connectivity   /   "+m["name"],
            "Edges supplied by caller. Circular coordinates are layout only. No anatomical positions inferred.")
    ax=f.add_axes([.1,.08,.8,.70],aspect="equal",xlim=(-1.4,1.4),ylim=(-1.4,1.4))
    ax.axis("off")
    g=m["graph"]
    pos={k:np.array([np.cos(t),np.sin(t)]) for k,t in zip(g["nodes"],np.linspace(0,2*np.pi,len(g["nodes"]),endpoint=False))}
    for a,b in g["edges"]:
        ax.annotate("",xy=pos[b],xytext=pos[a],arrowprops=dict(arrowstyle="->",
                     shrinkA=6,shrinkB=6,color=BLUE,alpha=.65))
    for k,v in pos.items():
        ax.scatter(*v,color=TEAL,s=80)
        ax.text(*(v*1.16),short(k,10),ha="center",size=8)
    return f

def sheets(models,trace):
    yield summary(models)
    for m in models:
        if m["suite"]=="NEC-D1":
            continue
        yield card(m)
        yield change(m)
        yield from maps(m)
        if "graph" in m:
            yield graph(m)
    if trace:
        from .studio_nec import charts
        yield from charts(*trace)


def render(out,models,trace):
    pages=[]
    with matplotlib.rc_context({"text.usetex":False,"text.parse_math":False,"font.family":"DejaVu Sans",
                               "text.color":INK,"font.size":10,"svg.fonttype":"path"}), \
            PdfPages(out/"report.pdf") as pdf:
        for i,f in enumerate(sheets(models,trace)):
            k="summary" if not i else f"page-{i+1:02}"
            f.text(.945,.035,f"STUDIO D1     /     {i+1:02}",ha="right",color=MUTE,size=9)
            pdf.savefig(f)
            for ext in (".svg",".png"):
                f.savefig(out/(k+ext),dpi=125)
            plt.close(f)
            pages.append(k)
    return pages
