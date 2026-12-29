"""Dashboard banjir IPSD — integrasi Anggota A dan Anggota B."""

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


st.set_page_config(
    page_title="Dashboard Banjir Indonesia",
    page_icon="🌊",
    layout="wide",
)

IMPACT_COLS = [
    "meninggal", "hilang", "terluka", "menderita", "mengungsi",
    "terendam", "rumah_rusak",
]
REQUIRED_COLS = [
    "event_id", "time_utc", "provinsi", "kabkot",
    "latitude", "longitude", "kategori_penderita", "kategori_kerusakan",
    *IMPACT_COLS,
]
IMPACT_ORDER = ["0-99", "100-999", "1000+", "Unknown"]
DAMAGE_ORDER = ["0", "1-10", "11+", "Unknown"]
DISPLAY_CATEGORY = {"Unknown": "Tidak tersedia"}
COLORS = ["#086785", "#19a7a2", "#e7a23d", "#969fa9"]


def normalize_data(raw):
    """Lakukan konversi untuk visualisasi tanpa mengubah data warehouse."""
    missing = sorted(set(REQUIRED_COLS) - set(raw.columns))
    if missing:
        raise ValueError("Kolom belum tersedia: " + ", ".join(missing))
    df = raw.copy()
    df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True, errors="coerce")
    for column in ["latitude", "longitude", *IMPACT_COLS]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    for column in ["kategori_penderita", "kategori_kerusakan"]:
        df[column] = df[column].astype("string").fillna("Unknown")
    df["wilayah"] = (
        df["kabkot"].astype("string").fillna("Tidak tersedia")
        + " — "
        + df["provinsi"].astype("string").fillna("Tidak tersedia")
    )
    return df


def filter_data(df, start_date, end_date, provinces=(), districts=(),
                impact_categories=(), damage_categories=()):
    """Tanggal awal inklusif; akhir UI mencakup seluruh hari UTC."""
    start = pd.Timestamp(start_date, tz="UTC")
    end = pd.Timestamp(end_date, tz="UTC") + pd.Timedelta(days=1)
    mask = df["time_utc"].ge(start) & df["time_utc"].lt(end)
    for column, selected in [
        ("provinsi", provinces), ("wilayah", districts),
        ("kategori_penderita", impact_categories),
        ("kategori_kerusakan", damage_categories),
    ]:
        if selected:
            mask &= df[column].isin(selected)
    return df.loc[mask].copy()


def summarize_metrics(df):
    """NULL tidak dianggap nol; cakupan data terisi dihitung tersendiri."""
    return {
        "events": len(df),
        "provinces": df["provinsi"].nunique(),
        "districts": df["wilayah"].nunique(),
        **{
            column: (
                df[column].sum(min_count=1),
                int(df[column].notna().sum()),
            )
            for column in IMPACT_COLS
        },
    }


def daily_counts(df, start_date, end_date):
    days = pd.date_range(start_date, end_date, freq="D", tz="UTC")
    counts = df.groupby(df["time_utc"].dt.floor("D")).size()
    return (
        counts.reindex(days, fill_value=0)
        .rename_axis("tanggal")
        .reset_index(name="jumlah")
    )


def category_counts(df, column, order):
    counts = df[column].value_counts()
    ordered = [c for c in order if c in counts.index]
    ordered += sorted(str(c) for c in counts.index if c not in ordered)
    return pd.DataFrame({
        "kategori": [DISPLAY_CATEGORY.get(c, c) for c in ordered],
        "jumlah": [int(counts[c]) for c in ordered],
    })


def format_number(value):
    if pd.isna(value):
        return "Tidak tersedia"
    return f"{int(value):,}".replace(",", ".")


@st.cache_data(ttl=600)
def muat_data():
    # Konfigurasi Streamlit Secrets yang telah dibuat Anggota A.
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
    try:
        with engine.connect() as conn:
            return pd.read_sql(
                text("SELECT * FROM public.flood_events ORDER BY time_utc"),
                conn,
            )
    finally:
        engine.dispose()


def add_chart(fig, height=350):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=20, b=12),
        font=dict(size=12),
        legend_title_text="",
        hoverlabel=dict(namelength=-1),
    )
    st.plotly_chart(fig, use_container_width=True)


def impact_metric(container, label, key, stats):
    total, reported = stats[key]
    container.metric(label, format_number(total))
    container.caption(
        f"{reported} dari {stats['events']} record memiliki nilai"
    )


def main():
    st.title("Dashboard Banjir Indonesia")
    st.caption(
        "Geoportal BNPB · Warehouse Supabase · Waktu UTC · "
        "Pembaruan cache setiap 10 menit"
    )

    with st.sidebar:
        st.header("Filter kejadian")
        st.caption("Pilihan kosong berarti semua kategori atau wilayah.")
        if st.button("Muat ulang data"):
            muat_data.clear()

    try:
        raw = muat_data()
    except Exception:
        # Jangan menampilkan exception koneksi yang dapat mengandung rahasia.
        st.error(
            "Data belum dapat dimuat. Periksa koneksi Supabase "
            "dan konfigurasi Streamlit Secrets."
        )
        st.stop()
    try:
        df = normalize_data(raw)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    if df.empty:
        st.info("Belum ada data dalam tabel flood_events.")
        st.stop()

    invalid_times = int(df["time_utc"].isna().sum())
    if invalid_times:
        st.warning(
            f"{invalid_times} record tanpa waktu valid tidak ditampilkan."
        )
    df = df.loc[df["time_utc"].notna()].copy()
    if df.empty:
        st.info("Tidak ada record dengan waktu yang valid.")
        st.stop()

    min_date = df["time_utc"].min().date()
    max_date = df["time_utc"].max().date()

    with st.sidebar:
        date_range = st.date_input(
            "Rentang tanggal (UTC)",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        provinces = st.multiselect(
            "Provinsi",
            sorted(df["provinsi"].dropna().unique().tolist()),
        )
        district_source = (
            df[df["provinsi"].isin(provinces)] if provinces else df
        )
        district_options = sorted(
            district_source["wilayah"].dropna().unique().tolist()
        )
        # Pilihan kabupaten tetap valid saat pilihan provinsi berubah.
        if "filter_kabupaten" in st.session_state:
            st.session_state["filter_kabupaten"] = [
                item for item in st.session_state["filter_kabupaten"]
                if item in district_options
            ]
        districts = st.multiselect(
            "Kabupaten/kota", district_options, key="filter_kabupaten"
        )
        impact_categories = st.multiselect(
            "Kategori penderita",
            IMPACT_ORDER,
            format_func=lambda c: DISPLAY_CATEGORY.get(c, c),
        )
        damage_categories = st.multiselect(
            "Kategori kerusakan rumah",
            DAMAGE_ORDER,
            format_func=lambda c: DISPLAY_CATEGORY.get(c, c),
        )

    if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
        st.info("Pilih tanggal awal dan tanggal akhir untuk menerapkan filter.")
        st.stop()
    start_date, end_date = date_range

    selected = filter_data(
        df, start_date, end_date, provinces, districts,
        impact_categories, damage_categories,
    )

    st.caption(
        f"Periode {start_date:%d/%m/%Y} – {end_date:%d/%m/%Y} (UTC) · "
        f"{len(selected)} dari {len(df)} record"
    )
    if selected.empty:
        st.info("Tidak ada kejadian untuk kombinasi filter ini. Ubah pilihan filter.")
        st.stop()

    stats = summarize_metrics(selected)
    a, b, c = st.columns(3)
    a.metric("Total kejadian", format_number(stats["events"]))
    b.metric("Provinsi", format_number(stats["provinces"]))
    c.metric("Kabupaten/kota", format_number(stats["districts"]))

    a, b, c, d = st.columns(4)
    impact_metric(a, "Penderita tercatat", "menderita", stats)
    impact_metric(b, "Pengungsi tercatat", "mengungsi", stats)
    impact_metric(c, "Terendam tercatat", "terendam", stats)
    impact_metric(d, "Rumah rusak tercatat", "rumah_rusak", stats)
    st.caption(
        "Nilai dampak menjumlahkan record terisi; NULL bukan nol. "
        "Satuan penderita dan terendam belum dikonfirmasi pada dokumentasi API, "
        "dan penjumlahan antar-event bukan jumlah individu atau rumah unik."
    )

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Kejadian menurut provinsi")
        by_province = (
            selected.groupby("provinsi").size()
            .reset_index(name="jumlah")
            .sort_values("jumlah", ascending=True)
        )
        fig = px.bar(
            by_province, x="jumlah", y="provinsi", orientation="h",
            text="jumlah", color_discrete_sequence=[COLORS[0]],
            labels={"jumlah": "Jumlah kejadian", "provinsi": "Provinsi"},
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(rangemode="tozero", dtick=1 if len(selected) <= 25 else None)
        add_chart(fig)

    with right:
        st.subheader("Tren kejadian harian (UTC)")
        per_day = daily_counts(selected, start_date, end_date)
        fig = px.bar(
            per_day, x="tanggal", y="jumlah",
            color_discrete_sequence=[COLORS[1]],
            labels={"tanggal": "Tanggal UTC", "jumlah": "Jumlah kejadian"},
        )
        fig.update_traces(hovertemplate="%{x|%d/%m/%Y}<br>%{y} kejadian<extra></extra>")
        fig.update_yaxes(rangemode="tozero", dtick=1)
        add_chart(fig)

    left, right = st.columns(2)
    with left:
        st.subheader("Distribusi kategori penderita")
        chart_data = category_counts(selected, "kategori_penderita", IMPACT_ORDER)
        fig = px.bar(
            chart_data, x="kategori", y="jumlah", text="jumlah",
            color_discrete_sequence=[COLORS[0]],
            labels={"kategori": "Kategori", "jumlah": "Jumlah kejadian"},
            category_orders={"kategori": chart_data["kategori"].tolist()},
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(rangemode="tozero")
        add_chart(fig, 320)

    with right:
        st.subheader("Distribusi kategori kerusakan rumah")
        chart_data = category_counts(selected, "kategori_kerusakan", DAMAGE_ORDER)
        fig = px.bar(
            chart_data, x="kategori", y="jumlah", text="jumlah",
            color_discrete_sequence=[COLORS[2]],
            labels={"kategori": "Kategori", "jumlah": "Jumlah kejadian"},
            category_orders={"kategori": chart_data["kategori"].tolist()},
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(rangemode="tozero")
        add_chart(fig, 320)

    st.subheader("Peta persebaran kejadian")
    geo = selected.loc[
        selected["latitude"].between(-90, 90)
        & selected["longitude"].between(-180, 180),
        ["latitude", "longitude"],
    ]
    if geo.empty:
        st.info("Tidak ada koordinat valid untuk filter ini.")
    else:
        st.map(geo)
        st.caption(
            f"{len(geo)} record dengan koordinat valid. "
            "Beberapa kejadian dapat bertumpuk pada koordinat yang sama."
        )

    st.subheader("Detail kejadian")
    cols = [
        "time_utc", "provinsi", "kabkot", "menderita", "mengungsi",
        "terendam", "rumah_rusak", "kategori_penderita", "kategori_kerusakan",
        "meninggal", "hilang", "terluka",
    ]
    detail = selected.sort_values("time_utc", ascending=False)[cols].copy()
    detail["time_utc"] = detail["time_utc"].dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    for column in IMPACT_COLS:
        detail[column] = detail[column].astype("Int64")
    for column in ["kategori_penderita", "kategori_kerusakan"]:
        detail[column] = detail[column].replace(DISPLAY_CATEGORY)
    detail = detail.rename(columns={
        "time_utc": "Waktu UTC",
        "provinsi": "Provinsi",
        "kabkot": "Kabupaten/kota",
        "menderita": "Penderita",
        "mengungsi": "Mengungsi",
        "terendam": "Terendam",
        "rumah_rusak": "Rumah rusak",
        "kategori_penderita": "Kategori penderita",
        "kategori_kerusakan": "Kategori kerusakan",
        "meninggal": "Meninggal",
        "hilang": "Hilang",
        "terluka": "Terluka",
    })
    st.dataframe(detail, hide_index=True, use_container_width=True)
    st.download_button(
        "Unduh data hasil filter (CSV)",
        data=detail.to_csv(index=False).encode("utf-8-sig"),
        file_name="banjir_hasil_filter.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
