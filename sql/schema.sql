-- Warehouse banjir IPSD, Anggota B.
-- Sesuai schema yang digunakan notebook 02_spark_warehouse.ipynb.
-- Tidak menghapus tabel atau data; jalankan untuk inisialisasi database baru.
-- Kredensial tidak disimpan dalam skrip ini.
BEGIN;

CREATE TABLE IF NOT EXISTS public.flood_events (
    event_id TEXT PRIMARY KEY,
    time_utc TIMESTAMPTZ NOT NULL,
    time_valid BOOLEAN NOT NULL CHECK (time_valid),
    id_prov TEXT NOT NULL,
    provinsi TEXT NOT NULL,
    id_kab TEXT NOT NULL,
    kabkot TEXT NOT NULL,
    kejadian TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL CHECK (latitude BETWEEN -90 AND 90),
    longitude DOUBLE PRECISION NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    meninggal BIGINT CHECK (meninggal >= 0),
    hilang BIGINT CHECK (hilang >= 0),
    terluka BIGINT CHECK (terluka >= 0),
    menderita BIGINT CHECK (menderita >= 0),
    mengungsi BIGINT CHECK (mengungsi >= 0),
    terendam BIGINT CHECK (terendam >= 0),
    rumah_rusak BIGINT CHECK (rumah_rusak >= 0),
    tanggal_update DATE NOT NULL,
    kategori_penderita TEXT NOT NULL,
    kategori_kerusakan TEXT NOT NULL,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_flood_time
ON public.flood_events(time_utc);

CREATE TABLE IF NOT EXISTS public.flood_pipeline_audit (
    run_id UUID PRIMARY KEY,
    source_file TEXT NOT NULL,
    window_start TIMESTAMPTZ NOT NULL,
    window_end TIMESTAMPTZ NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    total_raw BIGINT NOT NULL,
    total_clean BIGINT NOT NULL,
    total_quarantine BIGINT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED')),
    error_message TEXT,
    CHECK (window_end > window_start)
);

CREATE TABLE IF NOT EXISTS public.flood_quarantine (
    quarantine_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES public.flood_pipeline_audit(run_id),
    quarantine_no INTEGER NOT NULL,
    event_id TEXT,
    record_payload JSONB NOT NULL,
    rejection_reasons TEXT[] NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (run_id, quarantine_no)
);

CREATE TABLE IF NOT EXISTS public.flood_summary_province (
    window_start TIMESTAMPTZ NOT NULL,
    window_end TIMESTAMPTZ NOT NULL,
    id_prov TEXT NOT NULL,
    provinsi TEXT NOT NULL,
    total_events BIGINT NOT NULL,
    total_menderita BIGINT,
    total_mengungsi BIGINT,
    total_terendam BIGINT,
    total_rumah_rusak BIGINT,
    reported_menderita BIGINT,
    reported_mengungsi BIGINT,
    PRIMARY KEY (window_start, window_end, id_prov),
    CHECK (window_end > window_start)
);

CREATE TABLE IF NOT EXISTS public.flood_summary_impact (
    window_start TIMESTAMPTZ NOT NULL,
    window_end TIMESTAMPTZ NOT NULL,
    metric TEXT NOT NULL CHECK (metric IN ('penderita', 'kerusakan')),
    category TEXT NOT NULL,
    total_events BIGINT NOT NULL,
    PRIMARY KEY (window_start, window_end, metric, category),
    CHECK (window_end > window_start)
);

ALTER TABLE public.flood_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.flood_pipeline_audit ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.flood_quarantine ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.flood_summary_province ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.flood_summary_impact ENABLE ROW LEVEL SECURITY;

COMMIT;
