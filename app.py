import pandas as pd
import plotly.express as px
import streamlit as st

st.title("Dashboard Banjir Indonesia")
st.caption("Sumber: Geoportal BNPB. Data sementara dari CSV, waktu dalam UTC.")

df = pd.read_csv("banjir_raw_utc.csv")  # nanti diganti query Supabase
df["time_utc"] = pd.to_datetime(df["time_utc"])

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