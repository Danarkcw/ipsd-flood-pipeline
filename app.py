import pandas as pd
import plotly.express as px
import streamlit as st

st.title("Dashboard Banjir Indonesia")

df = pd.read_csv("banjir_raw_utc.csv")  # nanti diganti query Supabase
df["time_utc"] = pd.to_datetime(df["time_utc"])

prov = st.sidebar.multiselect("Provinsi", sorted(df["provinsi"].unique()))
if prov:
    df = df[df["provinsi"].isin(prov)]

st.metric("Jumlah kejadian", len(df))
per_hari = df.groupby(df["time_utc"].dt.date).size().reset_index(name="jumlah")
st.plotly_chart(px.bar(per_hari, x="time_utc", y="jumlah"))
st.map(df[["latitude", "longitude"]])
st.dataframe(df[["time_utc", "provinsi", "kabkot", "menderita", "terendam"]])