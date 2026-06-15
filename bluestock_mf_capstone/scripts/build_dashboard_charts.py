"""Generates small matplotlib chart images (transparent bg) for dashboard mockup."""
import pandas as pd, numpy as np, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")

OUT = "/home/claude/bluestock_mf_capstone/dashboard_mockup/charts"
import os
os.makedirs(OUT, exist_ok=True)

data = json.load(open("/home/claude/bluestock_mf_capstone/dashboard_mockup/data.json"))
NAVY="#0F2A4A"; TEAL="#0E7C7B"; GOLD="#D9A441"

plt.rcParams.update({'font.size':10,'figure.facecolor':'white','axes.facecolor':'white'})

# Page1: AUM line
d = data["page1"]["industry_aum_trend"]
fig,ax=plt.subplots(figsize=(6,3))
ax.plot([x["q"] for x in d],[x["v"] for x in d], color=TEAL, marker='o', linewidth=2.5)
ax.fill_between(range(len(d)), [x["v"] for x in d], alpha=0.15, color=TEAL)
ax.set_ylabel("₹ Lakh Cr"); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(f"{OUT}/p1_aum_line.png",dpi=130,bbox_inches='tight'); plt.close()

# Page1: AUM bar by house
d = data["page1"]["aum_by_house"]
fig,ax=plt.subplots(figsize=(6,3))
ax.barh([x["name"] for x in d][::-1],[x["value"] for x in d][::-1], color=NAVY)
ax.set_xlabel("₹ Lakh Cr"); ax.grid(alpha=.3,axis='x')
plt.tight_layout(); plt.savefig(f"{OUT}/p1_aum_bar.png",dpi=130,bbox_inches='tight'); plt.close()

# Page2: scatter
d = data["page2"]["scorecard"]
fig,ax=plt.subplots(figsize=(6,3.2))
ax.scatter([x["sharpe_ratio"] for x in d],[x["return_3yr_pct"] for x in d],
           s=[x["composite_score"]*1.5 for x in d], color=GOLD, alpha=0.7, edgecolor=NAVY)
ax.set_xlabel("Sharpe Ratio"); ax.set_ylabel("3Y Return %"); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(f"{OUT}/p2_scatter.png",dpi=130,bbox_inches='tight'); plt.close()

# Page2: NAV vs benchmark
fig,ax=plt.subplots(figsize=(11.5,2.8))
x=['Y0','Y0.5','Y1','Y1.5','Y2','Y2.5','Y3']
ax.plot(x,[100,108,118,125,138,152,168],color=TEAL,linewidth=2.5,label="Franklin ELSS")
ax.plot(x,[100,104,109,112,118,125,132],color=NAVY,linestyle='--',linewidth=2,label="Nifty 100")
ax.legend(fontsize=9); ax.set_ylabel("Indexed (Start=100)"); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(f"{OUT}/p2_navbench.png",dpi=130,bbox_inches='tight'); plt.close()

# Page3: state bar
d = data["page3"]["state_amt"]
fig,ax=plt.subplots(figsize=(6,3))
ax.barh([x["name"] for x in d][::-1],[x["value"] for x in d][::-1], color=TEAL)
ax.set_xlabel("₹ Crore"); ax.grid(alpha=.3,axis='x')
plt.tight_layout(); plt.savefig(f"{OUT}/p3_state.png",dpi=130,bbox_inches='tight'); plt.close()

# Page3: tx donut
d = data["page3"]["tx_split"]
fig,ax=plt.subplots(figsize=(4.5,3))
ax.pie(list(d.values()), labels=list(d.keys()), autopct='%1.0f%%', startangle=90,
       colors=[NAVY,TEAL,GOLD], wedgeprops=dict(width=0.45))
plt.tight_layout(); plt.savefig(f"{OUT}/p3_donut.png",dpi=130,bbox_inches='tight'); plt.close()

# Page3: age bar
d = data["page3"]["age_sip"]
fig,ax=plt.subplots(figsize=(11.5,2.8))
ax.bar(list(d.keys()),list(d.values()), color=GOLD)
ax.set_ylabel("Avg SIP ₹"); ax.grid(alpha=.3,axis='y')
plt.tight_layout(); plt.savefig(f"{OUT}/p3_age.png",dpi=130,bbox_inches='tight'); plt.close()

# Page4: sip bar
d = data["page4"]["sip_recent"]
fig,ax=plt.subplots(figsize=(11.5,3.2))
ax.bar([x["m"] for x in d],[x["v"] for x in d], color=NAVY)
ax.set_ylabel("₹ Crore"); plt.xticks(rotation=60, fontsize=8); ax.grid(alpha=.3,axis='y')
plt.tight_layout(); plt.savefig(f"{OUT}/p4_sip.png",dpi=130,bbox_inches='tight'); plt.close()

print("Dashboard chart images created in", OUT)
