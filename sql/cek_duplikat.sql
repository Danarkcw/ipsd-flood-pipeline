-- QA warehouse banjir; seluruh query hanya membaca data.
-- Jendela UTC: 2026-10-01 00:00 inklusif, 2026-11-01 00:00 eksklusif.

-- 1. Jumlah record, event unik, dan duplikasi pada jendela uji.
-- Target: 40, 40, 0 pada dataset yang sama.
SELECT COUNT(*) AS total_records,
       COUNT(DISTINCT event_id) AS unique_events,
       COUNT(*) - COUNT(DISTINCT event_id) AS duplicates
FROM public.flood_events
WHERE time_utc >= TIMESTAMPTZ '2026-10-01 00:00:00+00'
  AND time_utc <  TIMESTAMPTZ '2026-11-01 00:00:00+00';

-- 2. Pengecekan duplikat ID pada seluruh tabel fakta.
-- Target: tidak ada baris hasil.
SELECT event_id, COUNT(*) AS jumlah
FROM public.flood_events
GROUP BY event_id
HAVING COUNT(*) > 1;

-- 3. Jumlah tabel ringkasan provinsi (target: 6 kategori, total 40 event).
SELECT COUNT(*) AS jumlah_provinsi, SUM(total_events) AS total_events
FROM public.flood_summary_province
WHERE window_start = TIMESTAMPTZ '2026-10-01 00:00:00+00'
  AND window_end = TIMESTAMPTZ '2026-11-01 00:00:00+00';

-- 4. Ringkasan per jenis dampak (target: masing-masing 40 event).
SELECT metric, COUNT(*) AS jumlah_kategori, SUM(total_events) AS total_events
FROM public.flood_summary_impact
WHERE window_start = TIMESTAMPTZ '2026-10-01 00:00:00+00'
  AND window_end = TIMESTAMPTZ '2026-11-01 00:00:00+00'
GROUP BY metric
ORDER BY metric;

-- 5. Audit eksekusi; dua run sukses dapat diperiksa tanpa menjalankan ulang.
SELECT run_id, source_file, window_start, window_end,
       total_raw, total_clean, total_quarantine, status,
       started_at, finished_at,
       ROUND(EXTRACT(EPOCH FROM (finished_at - started_at)), 2) AS durasi_detik
FROM public.flood_pipeline_audit
WHERE window_start = TIMESTAMPTZ '2026-10-01 00:00:00+00'
  AND window_end = TIMESTAMPTZ '2026-11-01 00:00:00+00'
ORDER BY started_at DESC;

-- 6. Jumlah karantina per run produksi, bukan data QA buatan.
SELECT a.run_id, a.status, a.total_quarantine AS audit_quarantine,
       COUNT(q.quarantine_id) AS stored_quarantine
FROM public.flood_pipeline_audit a
LEFT JOIN public.flood_quarantine q ON q.run_id = a.run_id
WHERE a.window_start = TIMESTAMPTZ '2026-10-01 00:00:00+00'
  AND a.window_end = TIMESTAMPTZ '2026-11-01 00:00:00+00'
GROUP BY a.run_id, a.status, a.total_quarantine
ORDER BY a.run_id;
