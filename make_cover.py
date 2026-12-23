import os
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lab import evaluate
from lab_model import TITLE
r=evaluate({})
Path("assets").mkdir(exist_ok=True)
Path("assets/default_result.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"axes.facecolor":"#101d2b","axes.edgecolor":"#406078","axes.labelcolor":"#c7d9e8","xtick.color":"#c7d9e8","ytick.color":"#c7d9e8","text.color":"#e6f1fa"})
fig=plt.figure(figsize=(12.8,6.4),dpi=100,facecolor="#101823")
fig.text(.065,.92,"COMPUTATIONAL RESEARCH  /  NUMERICAL LABORATORY",fontsize=13,color="#51dfc7",weight="bold")
fig.text(.065,.825,TITLE,fontsize=29,weight="bold")
ax=fig.add_axes([.09,.20,.63,.54])
colors=["#51dfc7","#83a9ff","#f6b568","#ec91cf"]
p=r["plot"]
for i,s in enumerate(p["series"]):ax.plot(s["x"],s["y"],color=colors[i],marker="o" if len(s["x"])<=20 else None,markersize=4,lw=2,label=s["name"])
ax.set(xlabel=p["xlabel"],ylabel=p["ylabel"]);ax.grid(alpha=.18)
ax.legend(loc="best",facecolor="#152231",edgecolor="#344858",labelcolor="#e6f1fa",fontsize=10)
for i,(k,v) in enumerate(list(r["metrics"].items())[:3]):
    y=.71-i*.165;fig.text(.755,y,k,fontsize=11,color="#aabed0")
    fig.text(.755,y-.065,format(v,".5g") if isinstance(v,(float,int)) else str(v)[:24],fontsize=23,color="#76e3d4",weight="bold")
fig.text(.065,.06,"Default model output · simulated data · source equations and reproducibility tests in repository",fontsize=11,color="#aabed0")
fig.savefig("assets/cover.png",dpi=100);plt.close(fig)
