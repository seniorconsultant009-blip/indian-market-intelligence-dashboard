import os, time
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import yfinance as yf

st.set_page_config(page_title="Indian Market Intelligence", page_icon="🇮🇳", layout="wide")
DATA = "data"
STOCK_FILE = os.path.join(DATA, "stocks.csv")
MF_FILE = os.path.join(DATA, "mutual_funds.csv")
os.makedirs(DATA, exist_ok=True)

NIFTY_SYMBOLS = [
"ADANIENT.NS","ADANIPORTS.NS","APOLLOHOSP.NS","ASIANPAINT.NS","AXISBANK.NS",
"BAJAJ-AUTO.NS","BAJFINANCE.NS","BAJAJFINSV.NS","BEL.NS","BHARTIARTL.NS",
"CIPLA.NS","COALINDIA.NS","DRREDDY.NS","EICHERMOT.NS","ETERNAL.NS",
"GRASIM.NS","HCLTECH.NS","HDFCBANK.NS","HDFCLIFE.NS","HEROMOTOCO.NS",
"HINDALCO.NS","HINDUNILVR.NS","ICICIBANK.NS","INDUSINDBK.NS","INFY.NS",
"ITC.NS","JIOFIN.NS","JSWSTEEL.NS","KOTAKBANK.NS","LT.NS","M&M.NS",
"MARUTI.NS","MAXHEALTH.NS","NESTLEIND.NS","NTPC.NS","ONGC.NS","POWERGRID.NS",
"RELIANCE.NS","SBILIFE.NS","SBIN.NS","SHRIRAMFIN.NS","SUNPHARMA.NS",
"TATACONSUM.NS","TATAMOTORS.NS","TATASTEEL.NS","TCS.NS","TECHM.NS",
"TITAN.NS","TRENT.NS","ULTRACEMCO.NS"
]
ETF_SYMBOLS = ["NIFTYBEES.NS","BANKBEES.NS","JUNIORBEES.NS","GOLDBEES.NS",
"ITBEES.NS","PHARMABEES.NS","PSUBNKBEES.NS","MID150BEES.NS","MON100.NS","CPSEETF.NS"]

def ensure():
    if not os.path.exists(STOCK_FILE):
        pd.DataFrame({"symbol":["RELIANCE.NS","TCS.NS","INFY.NS"]}).to_csv(STOCK_FILE,index=False)

def stocks():
    ensure()
    return pd.read_csv(STOCK_FILE)["symbol"].dropna().astype(str).tolist()

def save(symbols):
    pd.DataFrame({"symbol":sorted(set(symbols))}).to_csv(STOCK_FILE,index=False)

@st.cache_data(ttl=300, show_spinner=False)
def hist(symbol, period="10y", interval="1d"):
    try:
        return yf.download(symbol, period=period, interval=interval, auto_adjust=True,
                           progress=False, threads=False)
    except Exception:
        return pd.DataFrame()

def closes(symbol, period="10y"):
    d=hist(symbol,period,"1d")
    if d.empty: return pd.Series(dtype=float)
    s=d["Close"]
    if isinstance(s,pd.DataFrame): s=s.iloc[:,0]
    return pd.to_numeric(s,errors="coerce").dropna()

def ret(s, days):
    if len(s)<2:return np.nan
    t=s.index[-1]-pd.Timedelta(days=days)
    x=s[s.index>=t]
    return np.nan if x.empty else (s.iloc[-1]/x.iloc[0]-1)*100

def cagr(s, years):
    if len(s)<2:return np.nan
    t=s.index[-1]-pd.DateOffset(years=years)
    x=s[s.index<=t]
    return np.nan if x.empty else ((s.iloc[-1]/x.iloc[-1])**(1/years)-1)*100

def table(symbols):
    rows=[]
    for sym in symbols:
        s=closes(sym)
        if s.empty: continue
        rows.append({"Symbol":sym.replace(".NS",""),"Price":s.iloc[-1],
        "Day %":ret(s,1),"1W %":ret(s,7),"1M %":ret(s,30),"3M %":ret(s,90),
        "6M %":ret(s,182),"1Y %":ret(s,365),"3Y CAGR %":cagr(s,3),
        "5Y CAGR %":cagr(s,5),"10Y CAGR %":cagr(s,10)})
    return pd.DataFrame(rows)

def mood():
    changes={}
    for sym in ["^NSEI","^NSEBANK","^INDIAVIX"]:
        d=hist(sym,"1mo","1d")
        if not d.empty:
            s=d["Close"]; s=s.iloc[:,0] if isinstance(s,pd.DataFrame) else s
            changes[sym]=(float(s.iloc[-1]), float((s.iloc[-1]/s.iloc[-2]-1)*100) if len(s)>1 else 0)
    n=changes.get("^NSEI",(0,0))[1]; b=changes.get("^NSEBANK",(0,0))[1]; v=changes.get("^INDIAVIX",(0,0))[1]
    score=float(np.clip(50+n*8+b*4-v*3,0,100))
    label="Very Bullish" if score>=75 else "Bullish" if score>=60 else "Neutral" if score>=45 else "Bearish" if score>=30 else "Very Bearish"
    return score,label,changes

def intraday():
    rows=[]
    for sym in NIFTY_SYMBOLS:
        d=hist(sym,"1d","15m")
        if d.empty or len(d)<2: continue
        close=d["Close"]; vol=d["Volume"]
        if isinstance(close,pd.DataFrame): close=close.iloc[:,0]
        if isinstance(vol,pd.DataFrame): vol=vol.iloc[:,0]
        close=pd.to_numeric(close,errors="coerce").dropna()
        vol=pd.to_numeric(vol,errors="coerce").reindex(close.index).fillna(0)
        if len(close)<2: continue
        last=float(close.iloc[-1]); prev=float(close.iloc[-2]); op=float(close.iloc[0])
        rv=float(vol.iloc[-1])/(float(vol.iloc[:-1].tail(10).mean()) or 1)
        p15=(last/prev-1)*100; day=(last/op-1)*100
        rows.append({"Symbol":sym.replace(".NS",""),"Price":last,"15M %":p15,"Day %":day,"Rel Volume":rv,
                     "Score":p15*.45+day*.30+(rv-1)*10*.25})
    return pd.DataFrame(rows).sort_values("Score",ascending=False).head(15) if rows else pd.DataFrame()

st.title("🇮🇳 Indian Market Intelligence Dashboard")
st.caption("Educational analytics — not investment advice.")

with st.sidebar:
    st.header("My Stocks")
    syms=stocks()
    add=st.text_input("Add NSE symbol",placeholder="RELIANCE")
    if st.button("Add Stock") and add.strip():
        x=add.strip().upper()
        if not x.endswith(".NS"): x+=".NS"
        save(syms+[x]); st.rerun()
    rm=st.selectbox("Remove",["--"]+[x.replace(".NS","") for x in syms])
    if st.button("Remove Stock") and rm!="--":
        save([x for x in syms if x.replace(".NS","")!=rm]); st.rerun()
    if st.button("🔄 Refresh"):
        st.cache_data.clear(); st.rerun()
    auto=st.checkbox("Auto-refresh every 15 minutes")
    if auto: st.info("Keep open during market hours. Public data may be delayed.")

score,label,chg=mood()
a,b,c,d=st.columns(4)
a.metric("Market Mood",f"{score:.0f}/100",label)
a2=chg.get("^NSEI",(0,0))[1]; b2=chg.get("^NSEBANK",(0,0))[1]; c2=chg.get("^INDIAVIX",(0,0))[1]
b.metric("NIFTY Today",f"{a2:+.2f}%"); c.metric("BANK NIFTY",f"{b2:+.2f}%"); d.metric("INDIA VIX",f"{c2:+.2f}%")

st.subheader("🧠 Daily Market Conclusion")
st.info(("Market conditions are currently positive. NIFTY/banking momentum support the mood; "
         "monitor breadth and volatility before aggressive decisions.") if label in ("Bullish","Very Bullish")
        else ("Market conditions are mixed; wait for confirmation from momentum, breadth and volatility."
              if label=="Neutral" else
              "Market conditions are currently weak. Downside momentum or volatility is weighing on sentiment; manage risk carefully."))

st.subheader("📈 NIFTY Performance — Top to Bottom")
ns=closes("^NSEI")
if not ns.empty:
    ndf=pd.DataFrame([{"Day %":ret(ns,1),"1W %":ret(ns,7),"1M %":ret(ns,30),"3M %":ret(ns,90),
                       "6M %":ret(ns,182),"1Y %":ret(ns,365),"3Y CAGR %":cagr(ns,3),
                       "5Y CAGR %":cagr(ns,5),"10Y CAGR %":cagr(ns,10)}])
    st.dataframe(ndf.style.format("{:+.2f}%"),use_container_width=True)
    fig=go.Figure(go.Scatter(x=ns.index,y=ns.values,mode="lines",name="NIFTY"))
    fig.update_layout(height=330); st.plotly_chart(fig,use_container_width=True)

st.subheader("🔥 Top 15 Intraday Stocks")
if st.button("Scan Top 15 Now"): st.session_state["top15"]=intraday()
top=st.session_state.get("top15",pd.DataFrame())
if not top.empty:
    st.dataframe(top.style.format({"Price":"₹{:.2f}","15M %":"{:+.2f}%","Day %":"{:+.2f}%","Rel Volume":"{:.2f}x","Score":"{:.2f}"}),use_container_width=True)
else: st.warning("Click Scan Top 15 Now. Public intraday data may be unavailable or delayed.")

st.subheader("💼 My Stocks — Performance")
p=table(stocks())
if not p.empty:
    st.dataframe(p.style.format({"Price":"₹{:.2f}","Day %":"{:+.2f}%","1W %":"{:+.2f}%","1M %":"{:+.2f}%","3M %":"{:+.2f}%","6M %":"{:+.2f}%","1Y %":"{:+.2f}%","3Y CAGR %":"{:+.2f}%","5Y CAGR %":"{:+.2f}%","10Y CAGR %":"{:+.2f}%"}),use_container_width=True)

st.subheader("🏆 Top 10 ETFs")
et=table(ETF_SYMBOLS)
if not et.empty:
    et["_score"]=et[["1Y %","3Y CAGR %","5Y CAGR %"]].mean(axis=1)
    st.dataframe(et.sort_values("_score",ascending=False).head(10).drop(columns="_score"),use_container_width=True)

st.subheader("🏆 Top 20 Mutual Funds")
mf=pd.read_csv(MF_FILE) if os.path.exists(MF_FILE) else pd.DataFrame()
if not mf.empty: st.dataframe(mf.head(20),use_container_width=True)
st.caption("Verify data with official exchange/fund sources before financial decisions.")

if auto:
    time.sleep(900)
    st.rerun()
