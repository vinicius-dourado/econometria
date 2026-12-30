"""Teste: o que das emendas individuais de 2002 virou restos a pagar e foi pago em 2003-2004
(bases Access da Câmara). Rodar a partir da pasta 03-indice-custo-governo.
Resultado (30/12/2026): 56% inscrito em RP; a base de 2003 (foto de abril) não tem lançamentos
de RP; RP pago em 2004 = 1% do aprovado."""
import sys,os,io,subprocess,glob
import pandas as pd
os.environ["LC_ALL"]="C.UTF-8"
B="dados/camara"
K=["UO","FUN","SUB","PROG","ACAO","SUBT"]
def tab(f,t,cols=None):
    out=subprocess.run(["mdb-export",f,t],capture_output=True,env=os.environ).stdout
    return pd.read_csv(io.BytesIO(out),dtype=str,usecols=cols)
def num(s): return pd.to_numeric(s,errors="coerce").fillna(0)
REN={"COD_UNID_ORCA":"UO","COD_FUNCAO":"FUN","COD_SUBFUNCAO":"SUB","COD_PROGRAMA":"PROG","COD_PROJ_ATIV":"ACAO","COD_ACAO":"ACAO","COD_SUBTITULO":"SUBT"}
def lancs(a,tc,tv):
    f=glob.glob(f"{B}/x{a}/*.mdb")[0]
    cab=tab(f,tc).rename(columns=REN)
    for k in K: cab[k]=cab[k].str.strip()
    v=tab(f,tv,["COD_DESPESA","COD_LANCAMENTO","VAL_DESPESA"]); v["x"]=num(v.VAL_DESPESA)
    p=v.pivot_table(index="COD_DESPESA",columns="COD_LANCAMENTO",values="x",aggfunc="sum").fillna(0)
    p.columns=[str(c).strip() for c in p.columns]
    m=cab[["COD_DESPESA"]+K].merge(p.reset_index(),on="COD_DESPESA")
    return m.groupby(K)[[c for c in p.columns]].sum()
L2=lancs(2002,"EXEC_CABDESPESA","EXEC_VALORIZACAO_DESPESA")
L3=lancs(2003,"EXEC_CABDESPESA","EXEC_VALORIZACAO_DESPESA")
L4=lancs(2004,"OR2004LEI_DESPESA","OR2004LEI_EXECUCAO_DESPESA")
print("codigos 2002:",sorted(L2.columns)); print("codigos 2003:",sorted(L3.columns)); print("codigos 2004:",sorted(L4.columns))
f2=glob.glob(f"{B}/x2002/*.mdb")[0]
e=tab(f2,"TAB_EMENDA").rename(columns=REN); a=tab(f2,"TAB_AUTOR",["COD_AUTOR","NOM_AUTOR","SGL_PARTIDO","SGL_UF","COD_TIPO_AUTOR"])
for k in K: e[k]=e[k].str.strip()
e=e.merge(a,on="COD_AUTOR",how="left"); e["v"]=num(e.VAL_FINAL)
ind=e[e.COD_TIPO_AUTOR.str.strip().isin(["01","02","1","2"])&(e.v>0)]
ei=ind.groupby(K).agg(v=("v","sum"),n=("COD_AUTOR","nunique"),autor=("NOM_AUTOR","first"),partido=("SGL_PARTIDO","first"),uf=("SGL_UF","first"))
g=lambda L,*cs: sum(L[c] for c in cs if c in L.columns)
m=ei.join(pd.DataFrame({"dot02":g(L2,"210"),"liq02":g(L2,"420"),"pago02":g(L2,"510"),"rpinsc02":g(L2,"710")}),how="left")
m=m.join(pd.DataFrame({"dot03":g(L3,"210"),"rpinsc03_em03":g(L3,"610"),"rppago03":g(L3,"650","672")}),how="left")
m=m.join(pd.DataFrame({"dot04":g(L4,"200"),"rppago04":g(L4,"650","672")}),how="left").fillna(0)
m["exata"]=(m.v/m.dot02>=0.99)&(m.n==1)
m["linha_nova_03"]=m.dot03==0   # sem dotação em 2003: RP pago em 2004 só pode vir de 2002 ou antes
m.reset_index().to_csv("/tmp/icg/rp/emendas2002_rp.csv",index=False)
x=m[m.exata]
tot=x.v.sum()
def pct(s): return 100*s/tot
print(f"\nLinhas exatas (1 emenda = 1 linha): {len(x)} | aprovado R$ {tot/1e6:.1f} mi")
print(f"liquidado em 2002: {pct(x.liq02.sum()):.1f}% | pago em 2002: {pct(x.pago02.sum()):.1f}% | inscrito em RP (710): {pct(x.rpinsc02.sum()):.1f}%")
print(f"RP inscrito visto em 2003 (610): {pct(x.rpinsc03_em03.sum()):.1f}%")
print(f"RP pago em 2003 (até 17/abr): {pct(x.rppago03.sum()):.1f}%")
print(f"RP pago em 2004 (todas): {pct(x.rppago04.sum()):.1f}% | só linhas sem dotação em 2003: n={x.linha_nova_03.sum()}, {100*x[x.linha_nova_03].rppago04.sum()/x[x.linha_nova_03].v.sum():.1f}% do aprovado delas")
x["total"]=x.pago02+x.rppago03+x.rppago04
print(f"pago total 2002+RP03+RP04: {pct(x.total.sum()):.1f}%")
b=pd.cut(x.total/x.v,[-0.01,0.001,0.5,0.99,10],labels=["nada","até metade","mais da metade","tudo"])
print(b.value_counts(normalize=True).sort_index().round(3).to_string())
print("\ncom dot03>0 (linha reusada em 2003):",(~x.linha_nova_03).sum())
