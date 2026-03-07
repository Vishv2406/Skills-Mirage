"""
app.py  ← ROOT LEVEL — replaces both dashboard/app.py and layer2/worker_app.py
=========================================================================
Skills Mirage — Unified Intelligence Platform
Layer 1 (Market Dashboard) + Layer 2 (Worker Engine) + AI Chatbot

Run:  streamlit run app.py
URL:  http://localhost:8501
"""

import os, sys, json, re
from datetime import datetime, timedelta
from collections import Counter

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(page_title="Skills Mirage", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&family=Outfit:wght@300;400;500;600&display=swap');
:root{--bg:#05070f;--s:#0c1020;--s2:#111827;--b:#1a2540;--b2:#243050;--a:#4f8ef7;--a2:#7c5cfc;--teal:#00d4aa;--red:#ff4d6d;--or:#ff8c42;--ye:#ffd166;--gr:#06d6a0;--tx:#e8ecf4;--mu:#4a5568;--mu2:#2d3748;}
*{box-sizing:border-box;}
.stApp{background:var(--bg)!important;}
.main .block-container{padding:0!important;max-width:100%!important;}
header[data-testid="stHeader"]{display:none!important;}
section[data-testid="stSidebar"]{display:none!important;}
.stDeployButton{display:none!important;}
#MainMenu{display:none!important;}
footer{display:none!important;}
html,body,[class*="css"]{font-family:'Outfit',sans-serif;color:var(--tx);background:var(--bg);}
.nav{display:flex;align-items:center;justify-content:space-between;padding:0 2.5rem;height:60px;background:rgba(12,16,32,0.97);border-bottom:1px solid var(--b);position:sticky;top:0;z-index:999;backdrop-filter:blur(20px);}
.nav-logo{font-family:'Syne',sans-serif;font-weight:800;font-size:1.2rem;background:linear-gradient(135deg,var(--a),var(--a2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.nav-tag{font-family:'JetBrains Mono',monospace;font-size:0.68rem;color:var(--teal);background:rgba(0,212,170,0.08);border:1px solid rgba(0,212,170,0.2);padding:3px 10px;border-radius:20px;}
.page{padding:1.8rem 2.5rem;}
.metrics-row{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:2rem;}
.metric{background:var(--s);border:1px solid var(--b);border-radius:14px;padding:1.3rem 1.5rem;position:relative;overflow:hidden;}
.metric::after{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,var(--a),var(--a2));}
.metric-val{font-family:'Syne',sans-serif;font-size:2.1rem;font-weight:800;color:var(--a);line-height:1;letter-spacing:-0.03em;}
.metric-lbl{font-size:0.7rem;font-weight:500;text-transform:uppercase;letter-spacing:0.12em;color:var(--mu);margin-top:5px;}
.metric-sub{font-size:0.73rem;color:var(--teal);margin-top:3px;}
.sh{font-family:'JetBrains Mono',monospace;font-size:0.63rem;letter-spacing:0.2em;text-transform:uppercase;color:var(--a);margin-bottom:0.8rem;display:flex;align-items:center;gap:8px;}
.sh::after{content:'';flex:1;height:1px;background:var(--b);}
.page-title{font-family:'Syne',sans-serif;font-size:1.9rem;font-weight:800;letter-spacing:-0.04em;color:var(--tx);margin-bottom:0.3rem;}
.page-sub{font-size:0.83rem;color:var(--mu);margin-bottom:1.8rem;}
.risk-panel{background:var(--s);border:1px solid var(--b);border-radius:16px;padding:1.8rem;text-align:center;}
.risk-num{font-family:'Syne',sans-serif;font-size:4.5rem;font-weight:800;letter-spacing:-0.05em;line-height:1;}
.risk-critical{color:var(--red)!important;}.risk-high{color:var(--or)!important;}.risk-medium{color:var(--ye)!important;}.risk-low{color:var(--gr)!important;}
.signal{padding:0.65rem 0.9rem;border-radius:10px;margin-bottom:0.45rem;font-size:0.81rem;line-height:1.5;display:flex;gap:0.6rem;}
.s-danger{background:rgba(255,77,109,0.07);border-left:3px solid var(--red);color:#ffb3c1;}
.s-warning{background:rgba(255,140,66,0.07);border-left:3px solid var(--or);color:#ffd0a8;}
.s-good{background:rgba(6,214,160,0.07);border-left:3px solid var(--gr);color:#a8f0dc;}
.s-info{background:rgba(79,142,247,0.07);border-left:3px solid var(--a);color:#b3cfff;}
.bar-row{margin-bottom:0.7rem;}
.bar-meta{display:flex;justify-content:space-between;font-size:0.73rem;color:var(--mu);margin-bottom:3px;}
.bar-track{background:var(--mu2);border-radius:4px;height:5px;overflow:hidden;}
.wk{background:var(--s2);border:1px solid var(--b);border-radius:12px;padding:0.9rem 1.1rem;margin-bottom:0.6rem;transition:border-color 0.2s;}
.wk:hover{border-color:var(--a);}
.wk-label{font-family:'JetBrains Mono',monospace;font-size:0.63rem;letter-spacing:0.1em;margin-bottom:0.25rem;}
.wk-title{font-size:0.88rem;font-weight:600;color:var(--tx);margin-bottom:0.25rem;}
.wk-meta{font-size:0.73rem;color:var(--mu);}
.wk-link{font-size:0.7rem;color:var(--a);text-decoration:none;margin-top:0.35rem;display:inline-block;}
.badge{display:inline-block;font-size:0.62rem;padding:2px 7px;border-radius:20px;margin-right:3px;margin-top:3px;}
.badge-free{background:rgba(0,212,170,0.09);color:var(--teal);border:1px solid rgba(0,212,170,0.18);}
.badge-cert{background:rgba(79,142,247,0.09);color:var(--a);border:1px solid rgba(79,142,247,0.18);}
.path-header{background:linear-gradient(135deg,rgba(79,142,247,0.09),rgba(124,92,252,0.09));border:1px solid rgba(79,142,247,0.22);border-radius:14px;padding:1.1rem 1.5rem;margin-bottom:1.1rem;}
.path-role{font-family:'Syne',sans-serif;font-size:1.15rem;font-weight:800;color:var(--a);margin-bottom:3px;}
.form-card{background:var(--s);border:1px solid var(--b);border-radius:16px;padding:1.8rem;margin-bottom:1.3rem;}
.divider{height:1px;background:var(--b);margin:1.4rem 0;}
.chat-wrap{background:var(--s);border:1px solid var(--b);border-radius:16px;overflow:hidden;}
.chat-hdr{padding:0.9rem 1.3rem;border-bottom:1px solid var(--b);display:flex;align-items:center;gap:10px;background:var(--s2);}
.chat-dot{width:7px;height:7px;border-radius:50%;background:var(--gr);box-shadow:0 0 7px var(--gr);}
.chat-title{font-family:'Syne',sans-serif;font-size:0.88rem;font-weight:700;}
.msg{margin-bottom:0.7rem;display:flex;gap:7px;}
.msg-user{flex-direction:row-reverse;}
.msg-bubble{max-width:78%;padding:0.65rem 0.95rem;border-radius:14px;font-size:0.83rem;line-height:1.6;}
.msg-u{background:linear-gradient(135deg,var(--a),var(--a2));color:white;border-radius:14px 14px 4px 14px;}
.msg-b{background:var(--s2);border:1px solid var(--b);color:var(--tx);border-radius:14px 14px 14px 4px;}
.msg-av{width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:0.65rem;flex-shrink:0;margin-top:2px;}
.av-u{background:linear-gradient(135deg,var(--a),var(--a2));}
.av-b{background:var(--s2);border:1px solid var(--b);}
.stTextInput input,.stTextArea textarea,.stNumberInput input{background:var(--s2)!important;border:1px solid var(--b2)!important;border-radius:10px!important;color:var(--tx)!important;font-family:'Outfit',sans-serif!important;font-size:0.86rem!important;}
.stSelectbox>div>div{background:var(--s2)!important;border-color:var(--b2)!important;color:var(--tx)!important;}
.stButton>button{background:linear-gradient(135deg,var(--a),var(--a2))!important;color:white!important;border:none!important;border-radius:10px!important;font-family:'Syne',sans-serif!important;font-weight:700!important;font-size:0.83rem!important;}
.stTabs [data-baseweb="tab-list"]{background:var(--s2);border-radius:12px;padding:4px;gap:2px;border:1px solid var(--b);margin-bottom:1.4rem;}
.stTabs [data-baseweb="tab"]{border-radius:8px;font-family:'Syne',sans-serif;font-size:0.76rem;font-weight:600;color:var(--mu);}
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,var(--a),var(--a2))!important;color:white!important;}
label{color:var(--mu)!important;font-size:0.78rem!important;}
::-webkit-scrollbar{width:4px;}::-webkit-scrollbar-track{background:var(--bg);}::-webkit-scrollbar-thumb{background:var(--b2);border-radius:2px;}
</style>
""", unsafe_allow_html=True)

COLORS=["#4f8ef7","#7c5cfc","#00d4aa","#ff8c42","#ffd166","#ff4d6d","#06d6a0","#118ab2"]

def pl(h=380,xtick=None,yrange=None,**kw):
    xa=dict(gridcolor="#1a2540",linecolor="#1a2540",tickfont=dict(color="#4a5568",size=11))
    ya=dict(gridcolor="#1a2540",linecolor="#1a2540",tickfont=dict(color="#4a5568",size=11))
    if xtick: xa["tickangle"]=xtick
    if yrange: ya["range"]=yrange
    base=dict(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(11,16,32,0.6)",
              font=dict(family="Outfit",color="#8899aa",size=12),
              margin=dict(l=10,r=10,t=36,b=10),height=h,xaxis=xa,yaxis=ya,
              legend=dict(bgcolor="rgba(0,0,0,0)",font=dict(color="#8899aa",size=11)))
    base.update(kw)
    return base

def clean_city(city):
    if not city or city=="Unknown": return "Unknown"
    known=["Mumbai","Delhi","Bangalore","Hyderabad","Chennai","Pune","Kolkata","Ahmedabad","Jaipur","Indore","Nagpur","Surat","Lucknow","Bhopal","Patna","Coimbatore","Kochi","Chandigarh","Visakhapatnam","Vadodara"]
    for k in known:
        if k.lower() in city.lower(): return k
    return city.title().split(",")[0].strip()[:20]

@st.cache_data(ttl=180)
def load_jobs():
    try:
        from db.schema import get_session,JobListing
        import pandas as pd
        s=get_session(); jobs=s.query(JobListing).all(); s.close()
        rows=[]
        for j in jobs:
            sk=j.skills_parsed or []
            if isinstance(sk,str):
                try: sk=json.loads(sk)
                except: sk=[]
            rows.append({"title":j.title or "","company":j.company or "","city":clean_city(j.city or ""),"sector":j.sector or "Other","skills":sk,"skills_raw":j.skills_raw or "","ai_mentions":j.ai_tool_mentions or 0,"exp_min":j.experience_min or 0,"scraped_at":j.scraped_at or datetime.utcnow()})
        return pd.DataFrame(rows)
    except: import pandas as pd; return pd.DataFrame()

@st.cache_data(ttl=180)
def load_vuln():
    try:
        from db.schema import get_session,VulnerabilityIndex
        import pandas as pd
        s=get_session(); recs=s.query(VulnerabilityIndex).all(); s.close()
        return pd.DataFrame([{"job_category":r.job_category,"city":r.city,"score":r.score,"risk_level":r.risk_level,"ai_mention_rate":r.ai_mention_rate or 0} for r in recs])
    except: import pandas as pd; return pd.DataFrame()

@st.cache_data(ttl=3600)
def load_courses():
    try:
        from db.schema import get_session,TrainingCourse
        import pandas as pd
        s=get_session(); cs=s.query(TrainingCourse).all(); s.close()
        rows=[]
        for c in cs:
            t=c.topics or []
            if isinstance(t,str):
                try: t=json.loads(t)
                except: t=[]
            rows.append({"title":c.title,"source":c.source,"institution":c.institution or "","topics":t,"duration_weeks":c.duration_weeks or 8,"hours_per_week":c.hours_per_week or 5,"url":c.url or "","is_free":c.is_free,"certification":c.certification})
        return pd.DataFrame(rows)
    except: import pandas as pd; return pd.DataFrame()

def skill_counts(df):
    from collections import Counter
    c=Counter()
    for _,row in df.iterrows():
        for s in (row.get("skills") or []):
            if s and len(s)>1: c[s.lower().strip()]+=1
    return c

def render_nav(page):
    st.markdown(f'<div class="nav"><div class="nav-logo">⚡ SKILLS MIRAGE</div><div style="display:flex;gap:8px"><span class="nav-tag">India Workforce Intelligence</span><span class="nav-tag" style="color:#4f8ef7;border-color:rgba(79,142,247,0.3);background:rgba(79,142,247,0.08)">{page}</span></div></div>',unsafe_allow_html=True)

def page_dashboard():
    render_nav("Market Dashboard")
    st.markdown('<div class="page">',unsafe_allow_html=True)
    df=load_jobs(); vuln_df=load_vuln(); courses_df=load_courses()
    total=len(df); cities=df["city"].nunique() if not df.empty else 0
    sectors=df["sector"].nunique() if not df.empty else 0
    ai_pct=int(df["ai_mentions"].gt(0).sum()/total*100) if total else 0
    st.markdown(f'<div class="page-title">India Workforce Intelligence</div><div class="page-sub">Real-time signals from Naukri · LinkedIn · NPTEL · SWAYAM</div><div class="metrics-row"><div class="metric"><div class="metric-val">{total:,}</div><div class="metric-lbl">Total Job Listings</div><div class="metric-sub">↑ live database</div></div><div class="metric"><div class="metric-val">{cities}</div><div class="metric-lbl">Cities Tracked</div><div class="metric-sub">Tier 1 · 2 · 3</div></div><div class="metric"><div class="metric-val">{sectors}</div><div class="metric-lbl">Sectors</div><div class="metric-sub">all roles</div></div><div class="metric"><div class="metric-val" style="color:{"#ff4d6d" if ai_pct>20 else "#ffd166"}">{ai_pct}%</div><div class="metric-lbl">JDs Mentioning AI</div><div class="metric-sub">↑ rising signal</div></div></div>',unsafe_allow_html=True)
    tab1,tab2,tab3=st.tabs(["📈  Hiring Trends","🔬  Skills Intelligence","⚠️  AI Vulnerability Index"])
    with tab1:
        if df.empty: st.info("No data.")
        else:
            c1,c2=st.columns(2)
            with c1:
                st.markdown('<div class="sh">Top Cities by Job Volume</div>',unsafe_allow_html=True)
                cv=df[df["city"]!="Unknown"]["city"].value_counts().head(15).reset_index(); cv.columns=["City","Jobs"]
                fig=px.bar(cv,x="Jobs",y="City",orientation="h",color="Jobs",color_continuous_scale=["#1a2540","#4f8ef7","#7c5cfc"])
                fig.update_layout(**pl(h=420,showlegend=False,coloraxis_showscale=False)); fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig,use_container_width=True)
            with c2:
                st.markdown('<div class="sh">Sector Distribution</div>',unsafe_allow_html=True)
                sv=df["sector"].value_counts().reset_index(); sv.columns=["Sector","Jobs"]
                fig2=px.pie(sv,names="Sector",values="Jobs",color_discrete_sequence=COLORS,hole=0.55)
                fig2.update_layout(**pl(h=420,showlegend=True)); fig2.update_traces(textposition="outside",textinfo="percent+label",textfont_size=10)
                st.plotly_chart(fig2,use_container_width=True)
            st.markdown('<div class="sh">City × Sector Heatmap</div>',unsafe_allow_html=True)
            tc=df[df["city"]!="Unknown"]["city"].value_counts().head(12).index; ts=df["sector"].value_counts().head(8).index
            hd=df[df["city"].isin(tc)&df["sector"].isin(ts)]
            if not hd.empty:
                pv=hd.groupby(["city","sector"]).size().reset_index(name="n"); pw=pv.pivot(index="city",columns="sector",values="n").fillna(0)
                fig3=go.Figure(go.Heatmap(z=pw.values,x=pw.columns.tolist(),y=pw.index.tolist(),colorscale=[[0,"#05070f"],[0.3,"#0f2040"],[0.7,"#1d4ed8"],[1,"#4f8ef7"]],hovertemplate="<b>%{y}</b> · %{x}<br>%{z} jobs<extra></extra>"))
                fig3.update_layout(**pl(h=420,xtick=-30)); st.plotly_chart(fig3,use_container_width=True)
    with tab2:
        if df.empty: st.info("No data.")
        else:
            sc=skill_counts(df); import pandas as pd
            sdf=pd.DataFrame([{"Skill":k,"Demand":v} for k,v in sc.most_common(25) if len(k)>1])
            c1,c2=st.columns(2)
            with c1:
                st.markdown('<div class="sh">Top 25 In-Demand Skills</div>',unsafe_allow_html=True)
                if not sdf.empty:
                    fig=px.bar(sdf,x="Demand",y="Skill",orientation="h",color="Demand",color_continuous_scale=["#1a2540","#4f8ef7","#00d4aa"])
                    fig.update_layout(**pl(h=560,showlegend=False,coloraxis_showscale=False)); fig.update_traces(marker_line_width=0)
                    st.plotly_chart(fig,use_container_width=True)
            with c2:
                st.markdown('<div class="sh">Skill Gap — Demand vs Training</div>',unsafe_allow_html=True)
                trained=set()
                if not courses_df.empty:
                    for _,r in courses_df.iterrows():
                        t=r.get("topics",[]); 
                        if isinstance(t,list): trained.update([x.lower() for x in t])
                gap=[]
                for s,d in sc.most_common(20):
                    cov=any(s in t or t in s for t in trained)
                    gap.append({"Skill":s,"Demand":d,"color":"#06d6a0" if cov else "#ff4d6d","Status":"✅ Covered" if cov else "❌ Gap"})
                if gap:
                    fig2=go.Figure()
                    for g in gap: fig2.add_trace(go.Bar(x=[g["Skill"]],y=[g["Demand"]],marker_color=g["color"],showlegend=False,hovertemplate=f"<b>{g['Skill']}</b><br>{g['Status']}<extra></extra>"))
                    fig2.add_trace(go.Bar(x=[None],y=[None],marker_color="#06d6a0",name="✅ Covered",showlegend=True))
                    fig2.add_trace(go.Bar(x=[None],y=[None],marker_color="#ff4d6d",name="❌ Gap",showlegend=True))
                    fig2.update_layout(**pl(h=560,xtick=-40,legend=dict(orientation="h",y=1.05,bgcolor="rgba(0,0,0,0)",font=dict(color="#8899aa"))))
                    st.plotly_chart(fig2,use_container_width=True)
    with tab3:
        if (vuln_df is None or (hasattr(vuln_df,'empty') and vuln_df.empty)) and not df.empty:
            try:
                from layer2.risk_engine import compute_vulnerability_live as _c; vuln_df=_c(df)
            except: pass
        if vuln_df is None or (hasattr(vuln_df,'empty') and vuln_df.empty): st.info("Run pipeline to compute vulnerability scores.")
        else:
            crit=int((vuln_df["risk_level"]=="Critical").sum()) if "risk_level" in vuln_df else 0
            high=int((vuln_df["risk_level"]=="High").sum()) if "risk_level" in vuln_df else 0
            med=int((vuln_df["risk_level"]=="Medium").sum()) if "risk_level" in vuln_df else 0
            low=int((vuln_df["risk_level"]=="Low").sum()) if "risk_level" in vuln_df else 0
            st.markdown(f'<div class="metrics-row"><div class="metric"><div class="metric-val" style="color:#ff4d6d">{crit}</div><div class="metric-lbl">Critical Risk</div></div><div class="metric"><div class="metric-val" style="color:#ff8c42">{high}</div><div class="metric-lbl">High Risk</div></div><div class="metric"><div class="metric-val" style="color:#ffd166">{med}</div><div class="metric-lbl">Medium Risk</div></div><div class="metric"><div class="metric-val" style="color:#06d6a0">{low}</div><div class="metric-lbl">Low Risk</div></div></div>',unsafe_allow_html=True)
            c1,c2=st.columns([3,2])
            with c1:
                st.markdown('<div class="sh">Vulnerability Heatmap</div>',unsafe_allow_html=True)
                if "job_category" in vuln_df.columns:
                    pv=vuln_df.pivot_table(index="job_category",columns="city",values="score",aggfunc="mean").fillna(0)
                    fig=go.Figure(go.Heatmap(z=pv.values,x=pv.columns.tolist(),y=pv.index.tolist(),colorscale=[[0,"#14532d"],[0.4,"#eab308"],[0.7,"#ea580c"],[1,"#dc2626"]],zmin=0,zmax=100,hovertemplate="<b>%{y}</b><br>%{x}: <b>%{z:.0f}/100</b><extra></extra>",colorbar=dict(tickfont=dict(color="#4a5568"),title_font=dict(color="#8899aa"),title="Risk")))
                    fig.update_layout(**pl(h=460,xtick=-35)); st.plotly_chart(fig,use_container_width=True)
            with c2:
                st.markdown('<div class="sh">Most At-Risk Roles</div>',unsafe_allow_html=True)
                for _,row in vuln_df.sort_values("score",ascending=False).head(12).iterrows():
                    s=row["score"]; rl=row.get("risk_level","Medium")
                    bc={"Critical":"#ff4d6d","High":"#ff8c42","Medium":"#ffd166","Low":"#06d6a0"}.get(rl,"#4a5568")
                    st.markdown(f'<div style="background:#0c1020;border:1px solid #1a2540;border-radius:10px;padding:0.65rem 0.85rem;margin-bottom:0.45rem;"><div style="display:flex;justify-content:space-between;align-items:center;"><span style="font-size:0.8rem;font-weight:600;color:#e8ecf4">{row["job_category"]}</span><span style="font-size:0.68rem;color:{bc};padding:2px 7px;border-radius:20px;border:1px solid {bc}44">{rl}</span></div><div style="font-size:0.68rem;color:#4a5568;margin:2px 0">{row.get("city","")}</div><div style="background:#1a2540;border-radius:3px;height:4px;overflow:hidden;margin-top:4px;"><div style="width:{s}%;background:{bc};height:100%;border-radius:3px;"></div></div><div style="font-size:0.68rem;color:{bc};margin-top:2px">{s:.0f}/100</div></div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)

CITIES=["Mumbai","Delhi","Bangalore","Hyderabad","Chennai","Pune","Kolkata","Ahmedabad","Jaipur","Indore","Nagpur","Surat","Lucknow","Bhopal","Patna","Coimbatore","Vadodara","Kochi","Chandigarh","Visakhapatnam"]
TARGET_ROLES=["Auto-detect from write-up","Data Analyst","Digital Marketing Executive","Python Developer","HR Executive","Content Writer","Customer Success Manager","RPA Developer","Operations Analyst"]

def page_worker():
    render_nav("Career Intelligence")
    st.markdown('<div class="page">',unsafe_allow_html=True)
    st.markdown('<div class="page-title">Your Career Intelligence</div><div class="page-sub">Tell us about your work — we\'ll show you where you stand and the fastest path forward.</div>',unsafe_allow_html=True)
    st.markdown('<div class="form-card">',unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    with c1: job_title=st.text_input("Current Job Title",placeholder="e.g. Senior Executive, BPO")
    with c2: city=st.selectbox("City",CITIES,index=5)
    with c3: years_exp=st.number_input("Years Experience",0,40,4)
    with c4: tr=st.selectbox("Target Role",TARGET_ROLES); target_role=None if tr=="Auto-detect from write-up" else tr
    st.markdown('<div style="font-size:0.78rem;color:#4a5568;margin:0.7rem 0 0.25rem;"><span style="color:#e8ecf4;font-weight:600;">Work Write-up</span><span style="color:#ff4d6d;margin-left:4px;">★ Critical</span><span style="color:#4a5568;margin-left:8px;">100–200 words · what you do, tools you use, where you want to go</span></div>',unsafe_allow_html=True)
    write_up=st.text_area("",height=120,placeholder="Example: I have been working as a Senior Executive in a BPO for 6 years handling inbound voice calls. I manage a team of 12 agents and track AHT and CSAT using Excel and Salesforce. I want to move into data analytics...",label_visibility="collapsed")
    max_weeks=st.slider("Max reskilling duration (weeks)",4,52,12)
    st.markdown('</div>',unsafe_allow_html=True)
    if st.button("⚡  Analyze My Profile",use_container_width=True):
        if not job_title: st.error("Please enter your job title.")
        elif len((write_up or "").split())<20: st.error("Please write at least 20 words.")
        else:
            with st.spinner("Analyzing against live market data..."):
                try:
                    from layer2.nlp_engine import extract_worker_profile,generate_reskilling_path
                    from layer2.risk_engine import compute_risk_score,fetch_layer1_data
                    profile=extract_worker_profile(write_up,job_title,city,years_exp)
                    l1=fetch_layer1_data(job_title,city)
                    risk=compute_risk_score(job_title,city,years_exp,profile,l1)
                    tr_role=target_role or profile.get("top_aspiration") or "Data Analyst"
                    reskilling=generate_reskilling_path(profile,tr_role,job_title,city,max_weeks)
                    st.session_state["result"]={"profile":profile,"risk":risk,"reskilling":reskilling,"worker":{"job_title":job_title,"city":city,"years_experience":years_exp}}
                    st.session_state["chat_history"]=[]; st.rerun()
                except Exception as e: st.error(f"Error: {e}")
    if "result" in st.session_state:
        r=st.session_state["result"]; risk=r["risk"]; profile=r["profile"]; reskilling=r["reskilling"]
        score=risk.get("score",0); level=risk.get("risk_level","Medium")
        rc={"Critical":"risk-critical","High":"risk-high","Medium":"risk-medium","Low":"risk-low"}[level]
        emoji=risk.get("risk_emoji","🟡")
        st.markdown('<div class="divider"></div><div class="sh">Analysis Results</div>',unsafe_allow_html=True)
        col_score,col_signals=st.columns([2,3])
        with col_score:
            st.markdown(f'<div class="risk-panel"><div class="risk-num {rc}">{score:.0f}</div><div style="font-size:0.76rem;color:#4a5568;margin:4px 0 10px">out of 100</div><div style="font-size:1.5rem">{emoji}</div><div style="font-family:\'Syne\',sans-serif;font-size:0.95rem;font-weight:800;margin-top:3px">{level.upper()} RISK</div><div style="font-size:0.7rem;color:#4a5568;margin-top:5px;font-family:\'JetBrains Mono\',monospace">{risk.get("peer_comparison",{}).get("label","")}</div></div>',unsafe_allow_html=True)
            st.markdown('<div class="sh" style="margin-top:1.1rem">Score Breakdown</div>',unsafe_allow_html=True)
            breakdown=risk.get("breakdown",{}); weights=risk.get("weights",{})
            for k,v in breakdown.items():
                w=weights.get(k,0); bc="#ff4d6d" if v>60 else "#ffd166" if v>35 else "#06d6a0"
                st.markdown(f'<div class="bar-row"><div class="bar-meta"><span>{k.replace("_"," ").title()}</span><span>{v:.0f}/100 × {int(w*100)}%</span></div><div class="bar-track"><div style="width:{v}%;background:{bc};height:100%;border-radius:4px;"></div></div></div>',unsafe_allow_html=True)
        with col_signals:
            st.markdown('<div class="sh">Live Risk Signals</div>',unsafe_allow_html=True)
            for sig in risk.get("signals",[]):
                cls={"danger":"s-danger","warning":"s-warning","good":"s-good","info":"s-info"}.get(sig.get("type","info"),"s-info")
                st.markdown(f'<div class="signal {cls}"><span>{sig.get("icon","")}</span><span>{sig.get("text","")}</span></div>',unsafe_allow_html=True)
            prot=risk.get("protective_skills",[])
            if prot: st.markdown(f'<div class="signal s-good"><span>🛡️</span><span>Protective skills: <b>{", ".join(prot)}</b></span></div>',unsafe_allow_html=True)
            nlp_sum=profile.get("extraction_summary","")
            if nlp_sum: st.markdown(f'<div style="margin-top:0.9rem;padding:0.75rem 0.9rem;background:#05070f;border:1px solid rgba(79,142,247,0.18);border-left:3px solid #4f8ef7;border-radius:8px;font-size:0.73rem;color:#4a5568;line-height:1.7;"><span style="color:#4f8ef7;font-weight:600;">✅ Write-up processed · </span>{nlp_sum}</div>',unsafe_allow_html=True)
        st.markdown('<div class="divider"></div><div class="sh">Week-by-Week Reskilling Path</div>',unsafe_allow_html=True)
        tr_role=reskilling.get("target_role",""); hiring_txt=f'✅ {tr_role} actively hiring in {reskilling.get("city","")}' if reskilling.get("hiring_in_city") else f'ℹ️ Nearest hub: {reskilling.get("nearest_hiring_city","")}'
        st.markdown(f'<div class="path-header"><div class="path-role">→ {tr_role}</div><div style="font-size:0.78rem;color:#4a5568">{reskilling.get("total_weeks")} weeks · ~{reskilling.get("total_hours")} hrs · all free & certified · avg ₹{reskilling.get("avg_salary_lpa")}LPA</div><div style="font-size:0.78rem;color:#06d6a0;margin-top:3px">{hiring_txt}</div></div>',unsafe_allow_html=True)
        plan=reskilling.get("weekly_plan",[]); cols2=st.columns(2)
        for i,wk in enumerate(plan):
            sc2="#4f8ef7" if wk["source"]=="NPTEL" else "#7c5cfc"
            with cols2[i%2]:
                st.markdown(f'<div class="wk"><div class="wk-label" style="color:{sc2}">{wk["week_range"]} · {wk["source"]}</div><div class="wk-title">{wk["course_title"]}</div><div class="wk-meta">{wk["institution"]} · {wk["hours_per_week"]} hrs/wk · {wk["total_hours"]} hrs total</div><div><span class="badge badge-free">🆓 Free</span><span class="badge badge-cert">🏆 Certificate</span></div><a href="{wk["url"]}" target="_blank" class="wk-link">Open Course →</a></div>',unsafe_allow_html=True)
        have=reskilling.get("skills_already_have",[]); need=reskilling.get("skills_to_learn",[])
        if have or need:
            st.markdown('<div class="divider"></div><div class="sh">Skills Gap</div>',unsafe_allow_html=True)
            g1,g2=st.columns(2)
            with g1:
                st.markdown("**✅ Already have:**")
                for s in have[:5]: st.markdown(f"<span style='color:#06d6a0;font-size:0.83rem'>✓ {s}</span>",unsafe_allow_html=True)
            with g2:
                st.markdown("**📚 Need to learn:**")
                for s in need[:5]: st.markdown(f"<span style='color:#ffd166;font-size:0.83rem'>→ {s}</span>",unsafe_allow_html=True)
        st.markdown('<div class="divider"></div>',unsafe_allow_html=True)
        render_chatbot(r)
    st.markdown('</div>',unsafe_allow_html=True)

def render_chatbot(ctx=None):
    if "chat_history" not in st.session_state: st.session_state.chat_history=[]
    st.markdown('<div class="chat-wrap"><div class="chat-hdr"><div class="chat-dot"></div><div class="chat-title">AI Career Advisor</div><div style="font-size:0.63rem;background:rgba(0,212,170,0.08);border:1px solid rgba(0,212,170,0.18);color:#00d4aa;padding:2px 9px;border-radius:20px;font-family:\'JetBrains Mono\',monospace">English + हिंदी</div><div style="font-size:0.7rem;color:#4a5568;margin-left:auto">Powered by Claude · Live data</div></div></div>',unsafe_allow_html=True)
    qs=["Why is my risk score high?","What safer jobs can I move to?","Show paths under 8 weeks","How many BPO jobs right now?","मुझे क्या करना चाहिए?"]
    qcols=st.columns(len(qs))
    for i,(col,q) in enumerate(zip(qcols,qs)):
        with col:
            if st.button(q,key=f"qb_{i}",use_container_width=True):
                st.session_state.chat_history.append({"role":"user","content":q})
                with st.spinner(""): reply=get_reply(q,ctx)
                st.session_state.chat_history.append({"role":"bot","content":reply}); st.rerun()
    chat_html='<div style="background:#0c1020;border:1px solid #1a2540;border-radius:0 0 14px 14px;padding:1.1rem;min-height:200px;max-height:400px;overflow-y:auto;">'
    if not st.session_state.chat_history:
        chat_html+='<div style="text-align:center;color:#2d3748;font-size:0.83rem;padding:2.5rem 0">Ask me anything about your career, risk score, or reskilling</div>'
    else:
        for msg in st.session_state.chat_history:
            if msg["role"]=="user":
                chat_html+=f'<div class="msg msg-user"><div class="msg-bubble msg-u">{msg["content"]}</div><div class="msg-av av-u">You</div></div>'
            else:
                chat_html+=f'<div class="msg"><div class="msg-av av-b">⚡</div><div class="msg-bubble msg-b">{msg["content"].replace(chr(10),"<br>")}</div></div>'
    chat_html+='</div>'
    st.markdown(chat_html,unsafe_allow_html=True)
    ci,cb=st.columns([5,1])
    with ci: user_input=st.text_input("",placeholder="Ask in English or हिंदी...",label_visibility="collapsed",key="chat_in")
    with cb: send=st.button("Send →",key="chat_send",use_container_width=True)
    if send and user_input:
        st.session_state.chat_history.append({"role":"user","content":user_input})
        with st.spinner(""): reply=get_reply(user_input,ctx)
        st.session_state.chat_history.append({"role":"bot","content":reply}); st.rerun()

def get_reply(message,ctx):
    try:
        import anthropic; client=anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        risk=(ctx or {}).get("risk",{}); reskilling=(ctx or {}).get("reskilling",{}); worker=(ctx or {}).get("worker",{}); profile=(ctx or {}).get("profile",{})
        is_hindi=any(0x0900<=ord(c)<=0x097F for c in message)
        lang="Respond ENTIRELY in Hindi (Devanagari). No English at all." if is_hindi else ""
        job_count_info=""
        try:
            from db.schema import get_session,JobListing; s=get_session(); cnt=s.query(JobListing).filter(JobListing.is_active==True).count(); s.close()
            job_count_info=f"\nLive DB: {cnt:,} active job listings right now."
        except: pass
        system=f"""You are a sharp, empathetic AI career advisor for Indian workers facing AI disruption. Always cite specific numbers.
Worker: {worker.get("job_title","?")} in {worker.get("city","?")}, {worker.get("years_experience",0)} yrs
Risk Score: {risk.get("score","?")} /100 ({risk.get("risk_level","?")})
Skills: {", ".join(profile.get("hard_skills",[])[:5])}
Signals: {json.dumps([s.get("text","") for s in risk.get("signals",[])])}
Target: {reskilling.get("target_role","?")} | Path: {reskilling.get("total_weeks","?")} wks, {reskilling.get("total_hours","?")} hrs, free NPTEL/SWAYAM
Hiring in city: {reskilling.get("hiring_in_city","?")}{job_count_info}
Rules: cite real numbers, give specific course names, be concise (max 4 sentences), end with one action TODAY.
{lang}"""
        resp=client.messages.create(model="claude-sonnet-4-20250514",max_tokens=400,system=system,messages=[{"role":"user","content":message}])
        return resp.content[0].text
    except: return fallback_reply(message,ctx)

def fallback_reply(message,ctx):
    msg=message.lower(); risk=(ctx or {}).get("risk",{}); reskilling=(ctx or {}).get("reskilling",{})
    is_hindi=any(0x0900<=ord(c)<=0x097F for c in message)
    if is_hindi: return f"आपका रिस्क स्कोर {risk.get('score','?')}/100 है ({risk.get('risk_level','?')} रिस्क)। {reskilling.get('target_role','Data Analyst')} की तरफ जाएं। NPTEL पर फ्री कोर्स से शुरू करें।"
    if "why" in msg or "score" in msg: return f"Score {risk.get('score','?')}/100: {' | '.join([s.get('text','') for s in risk.get('signals',[])][:2])}"
    if "safer" in msg or "job" in msg: return f"Move to {reskilling.get('target_role','Data Analyst')} — lower AI risk, actively hiring. Start with {(reskilling.get('weekly_plan') or [{}])[0].get('course_title','Python for Data Science')} on NPTEL (free)."
    if "week" in msg or "path" in msg: plan=reskilling.get("weekly_plan",[]); return f"Path: {', '.join([w['course_title'] for w in plan[:3]])}. {reskilling.get('total_weeks','?')} weeks total, all free." if plan else "Run analysis first to see your path."
    try:
        from db.schema import get_session,JobListing; s=get_session(); cnt=s.query(JobListing).filter(JobListing.is_active==True).count(); s.close()
        return f"Live database shows {cnt:,} active job listings. BPO/Support has highest volume but also highest AI risk ({'>70/100'})."
    except: return f"Start '{(reskilling.get('weekly_plan') or [{}])[0].get('course_title','Python for Data Science')}' on NPTEL today — free, certified, directly addresses your skill gap."

def page_chatbot():
    render_nav("AI Advisor")
    st.markdown('<div class="page">',unsafe_allow_html=True)
    st.markdown('<div class="page-title">AI Career Advisor</div><div class="page-sub">Ask anything about India\'s job market, AI risk, or your reskilling path — English or हिंदी</div>',unsafe_allow_html=True)
    render_chatbot(st.session_state.get("result"))
    st.markdown('</div>',unsafe_allow_html=True)

def main():
    if "page" not in st.session_state: st.session_state.page="dashboard"
    c1,c2,c3,_=st.columns([1,1,1,4])
    with c1:
        if st.button("📊  Market Dashboard",use_container_width=True): st.session_state.page="dashboard"; st.rerun()
    with c2:
        if st.button("⚡  Career Intelligence",use_container_width=True): st.session_state.page="worker"; st.rerun()
    with c3:
        if st.button("💬  AI Advisor",use_container_width=True): st.session_state.page="chatbot"; st.rerun()
    if st.session_state.page=="dashboard": page_dashboard()
    elif st.session_state.page=="worker": page_worker()
    else: page_chatbot()

if __name__=="__main__": main()