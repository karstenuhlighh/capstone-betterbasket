"""Kette B1 -> B2: hilft die von B1 vorhergesagte Lebensmittelgruppe bei der Ballaststoff-Schätzung?

Ergebnis (18.12.2026) siehe ki-antworten/261218_Karsten_B1-B2-Machbarkeit.md, Abschnitt "Kette B1 -> B2".
- B1 (Name + Nährwerte, logistisch) wird je Fold nur auf Marken trainiert, die nicht im B2-Testteil sind.
- Echter Fall: Produkte ohne Gruppe bekommen die B1-Gruppe (V1 alle, V2 nur ab Sicherheit 0,6).
- Simulation: Produkte mit Gruppe, echte Gruppe gegen B1-Gruppe gegen versteckte Gruppe.

Aufruf aus dem Projektordner:  uv run python eda/karsten_kette_b1_b2.py   (rund 1 bis 2 Minuten)
"""
import numpy as np, pandas as pd, time, warnings; warnings.filterwarnings("ignore")
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import KBinsDiscretizer
from sklearn.linear_model import SGDClassifier
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error
N=["energy_kcal_100g","fat_100g","saturated_fat_100g","carbohydrates_100g","sugars_100g","proteins_100g","salt_100g"]
df=pd.read_parquet("data/off_de.parquet",columns=["code","product_name","brands","food_groups_tags","fiber_100g"]+N)
hat=lambda x: x is not None and len(x)>0
b=df.brands.fillna("").str.split(",").str[0].str.strip().str.lower()
df["marke"]=np.where(b=="","code_"+df.code.astype(str),b)
df["gruppe"]=df.food_groups_tags.apply(lambda x:(x[1] if len(x)>1 else x[0])[3:] if hat(x) else "unbekannt")
df["name"]=df.product_name.fillna("").str.lower()
# B1-Trainingsmenge: Gruppe bekannt, Name, alle Nährwerte
b1=df[(df.gruppe!="unbekannt")&(df.name.str.len()>1)&df[N].notna().all(axis=1)].reset_index(drop=True)
# B2-Menge wie im Notebook
ok=df[N+["fiber_100g"]].notna().all(axis=1)&df.energy_kcal_100g.between(0,900)
for c in N[1:]+["fiber_100g"]: ok&=df[c].between(0,100)
ok&=(df.sugars_100g<=df.carbohydrates_100g+0.5)&(df.saturated_fat_100g<=df.fat_100g+0.5)&((df.fat_100g+df.carbohydrates_100g+df.proteins_100g+df.fiber_100g)<=105)
b2=df[ok].reset_index(drop=True)
b2["luecke"]=b2.energy_kcal_100g-(4*b2.carbohydrates_100g+4*b2.proteins_100g+9*b2.fat_100g)
y=b2.fiber_100g.values; unb=(b2.gruppe=="unbekannt").values
cats=sorted(set(b2.gruppe)|set(b1.gruppe))
print(f"B1-Training {len(b1):,} | B2 {len(b2):,}, davon ohne Gruppe {unb.sum():,} ({unb.mean():.0%})")
def X(d,gr): return d[N+["luecke"]].assign(gruppe=pd.Categorical(gr,categories=cats))
hgb=lambda: HistGradientBoostingRegressor(loss="absolute_error",max_iter=400,learning_rate=0.1,categorical_features="from_dtype",random_state=0)
R={}; t0=time.time()
def add(k,v): R.setdefault(k,[]).append(v)
for f,(tr,te) in enumerate(GroupKFold(5).split(b2,groups=b2.marke)):
    T=set(b2.marke.iloc[te]); s=b1[~b1.marke.isin(T)]
    vz=TfidfVectorizer(analyzer="char_wb",ngram_range=(2,5),min_df=3,sublinear_tf=True); vw=TfidfVectorizer(min_df=2,sublinear_tf=True)
    kb=KBinsDiscretizer(n_bins=20,encode="onehot",strategy="quantile").fit(s[N].clip(0,900))
    feat=lambda d: hstack([vz.transform(d.name),vw.transform(d.name),kb.transform(d[N].clip(0,900))*0.5]).tocsr()
    vz.fit(s.name); vw.fit(s.name)
    m1=SGDClassifier(loss="log_loss",alpha=2e-6,max_iter=20,tol=None,random_state=0,n_jobs=-1).fit(feat(s),s.gruppe)
    P=m1.predict_proba(feat(b2)); pred=m1.classes_[P.argmax(1)]; conf=P.max(1)
    g0=b2.gruppe.values
    g1=np.where(unb,pred,g0)
    g2=np.where(unb&(conf>=0.6),pred,g0)
    te_u=te[unb[te]]; te_k=te[~unb[te]]
    for name,g in [("V0 ohne Kette (unbekannt bleibt unbekannt)",g0),("V1 Kette: B1-Gruppe für alle ohne Gruppe",g1),("V2 Kette: B1-Gruppe nur ab Sicherheit 0,6",g2)]:
        m=hgb().fit(X(b2.iloc[tr],g[tr]),y[tr])
        p=np.clip(m.predict(X(b2.iloc[te],g[te])),0,None)
        pu=p[unb[te]]
        add(name,(mean_absolute_error(y[te_u],pu),mean_absolute_error(y[te],p)))
        if name.startswith("V0"):
            # Simulation auf Produkten MIT Gruppe
            add("SIM echte Gruppe",mean_absolute_error(y[te_k],np.clip(m.predict(X(b2.iloc[te_k],g0[te_k])),0,None)))
            add("SIM Gruppe versteckt",mean_absolute_error(y[te_k],np.clip(m.predict(X(b2.iloc[te_k],np.full(len(te_k),"unbekannt"))),0,None)))
            add("SIM B1-Gruppe",mean_absolute_error(y[te_k],np.clip(m.predict(X(b2.iloc[te_k],pred[te_k])),0,None)))
            add("B1-Treffer auf B2-Testprodukten mit Gruppe",np.mean(pred[te_k]==g0[te_k]))
    add("Anteil ohne Gruppe mit Sicherheit >=0,6",np.mean(conf[te_u]>=0.6))
    print(f"Fold {f} fertig, {time.time()-t0:.0f} s",flush=True)
print("\nEchter Fall (Testprodukte OHNE Gruppe) und gesamt:")
for k,v in R.items():
    if k.startswith("V"):
        a=np.array(v); print(f"  {k}: ohne Gruppe {a[:,0].mean():.3f} (±{a[:,0].std():.3f}) | alle {a[:,1].mean():.3f}")
print("\nSimulation (Testprodukte MIT Gruppe, Modell V0):")
for k,v in R.items():
    if k.startswith("SIM") or k.startswith("B1") or k.startswith("Anteil"): print(f"  {k}: {np.mean(v):.3f} (±{np.std(v):.3f})")
