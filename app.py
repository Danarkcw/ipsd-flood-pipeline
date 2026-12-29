import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

st.title("Dashboard Banjir Indonesia")
st.caption("Sumber: Geoportal BNPB. Data dari Supabase, waktu dalam UTC.")


@st.cache_data(ttl=600)  # hasil query disimpan 10 menit
def muat_data():
    s = st.secrets["supabase"]
    url = URL.create(
        "postgresql+psycopg2",
        username=s["user"],
        password=s["password"],
        host=s["host"],
        port=int(s["port"]),
        database=s["database"],
        query={"sslmode": "require"},
    )
    engine = create_engine(url)
    with engine.connect() as conn:
        return pd.read_sql(text("SELECT * FROM public.flood_events ORDER BY time_utc"), conn)


df = muat_data()
df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True)
df[["latitude", "longitude"]] = df[["latitude", "longitude"]].astype(float)

prov = st.sidebar.multiselect("Provinsi", sorted(df["provinsi"].unique()))
if prov:
    df = df[df["provinsi"].isin(prov)]

tgl = df["time_utc"].dt.date
awal, akhir = tgl.min(), tgl.max()
rentang = st.sidebar.date_input("Rentang tanggal (UTC)", (awal, akhir))
if len(rentang) == 2:
    df = df[(tgl >= rentang[0]) & (tgl <= rentang[1])]

st.metric("Jumlah kejadian", len(df))
per_hari = df.groupby(df["time_utc"].dt.date).size().reset_index(name="jumlah")
st.plotly_chart(px.bar(per_hari, x="time_utc", y="jumlah"))
st.map(df[["latitude", "longitude"]])
st.dataframe(df[["time_utc", "provinsi", "kabkot", "menderita", "terendam"]])
