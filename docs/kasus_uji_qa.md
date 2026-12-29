# Kasus Uji Quality Assurance — Flood Pipeline

Penanggung jawab: Anggota B (Taffarel Duta Aryandra, L200240216; GitHub: l200240216).

## Ruang lingkup

Dataset `banjir_raw_utc.csv` berisi 40 record pada jendela UTC [2026-10-01T00:00:00Z, 2026-11-01T00:00:00Z). Pengujian mencakup schema PySpark, quality gate, enrichment, agregasi, warehouse PostgreSQL, UPSERT, dan audit run. Pengujian dashboard dilakukan terpisah.

Bukti notebook: [02_spark_warehouse.ipynb pada commit 307ecfa](https://github.com/Danarkcw/ipsd-flood-pipeline/blob/307ecfa36315b62e00dc81d4108a67e6d84b8eb0/notebooks/02_spark_warehouse.ipynb). Query tambahan: [cek_duplikat.sql](../sql/cek_duplikat.sql).

## Matriks pengujian

| ID | Skenario | Metode dan hasil yang diharapkan | Hasil aktual / status |
|---|---|---|---|
| QA-B01 | Explicit schema | `df_clean.printSchema()`; waktu timestamp, lokasi double, dampak long, tanggal update date | Sesuai output notebook; PASS |
| QA-B02 | Quality gate dataset asli | Total mentah = bersih + karantina; identitas, waktu, lokasi, dampak valid sesuai aturan | 40 = 40 + 0; PASS |
| QA-B03 | Data rusak buatan | Satu record uji dengan latitude 150, diproses aturan yang sama; ditolak dengan alasan latitude | Belum dieksekusi pada notebook yang diperiksa; PENDING |
| QA-B04 | Enrichment | Kategori penderita dan kerusakan dibuat; missing value tetap Unknown | Output kategori tersedia; PASS |
| QA-B05 | Agregasi | Jumlah kejadian tiap agregasi sama dengan jumlah data bersih | Provinsi 40, penderita 40, kerusakan 40; PASS |
| QA-B06 | Jendela waktu | Tidak ada event di luar batas awal inklusif dan akhir eksklusif | 0 record di luar jendela; PASS |
| QA-B07 | Loading dan eksekusi ulang | Dua eksekusi loading dengan input sama berhasil | Dua output loading berhasil, masing-masing 40 input valid; PASS untuk eksekusi |
| QA-B08 | Idempotensi / duplikasi | Query SQL setelah run ulang: total 40, unik 40, duplikasi 0 | Dilaporkan berhasil; lampirkan hasil query SQL sebagai bukti final |
| QA-B09 | Audit dan ringkasan | Audit dua run sukses dengan 40 raw, 40 clean, 0 karantina; 6 ringkasan provinsi dan 7 kategori dampak | Notebook menampilkan 2 loading sukses dan ringkasan 6/7; verifikasi output SQL masih perlu dilampirkan |
| QA-B10 | Filter dan visualisasi dashboard | Pilih tanggal/provinsi/kategori; jumlah dan grafik konsisten dengan hasil query fakta | Dashboard sementara telah dilaporkan online; pengujian fitur final PENDING |

## Uji karantina terisolasi (QA-B03)

Tambahkan cell berikut setelah cell pembuatan `df_validated` dan `rules` atau di akhir notebook, setelah semua variabel dibuat. Kode memakai aturan quality gate yang sudah tersedia. Tidak ada perintah INSERT, UPDATE, DELETE atau pemanggilan fungsi loading.

```python
# QA: satu record rusak buatan; tidak mengubah df_raw/df maupun Supabase.
df_qa = (
    df.limit(1)
      .withColumn("event_id", F.lit("QA_INVALID_LATITUDE"))
      .withColumn("id_count", F.lit(1).cast("long"))
      .withColumn("latitude", F.lit("150.0"))
      .withColumn("latitude_parsed", F.expr("try_cast(latitude AS double)"))
      .withColumn(
          "rejection_reasons",
          F.filter(F.array(*rules), lambda x: x.isNotNull())
      )
      .withColumn(
          "qa_status",
          F.when(
              F.array_contains("rejection_reasons", "Latitude tidak valid"),
              "PASS"
          ).otherwise("FAIL")
      )
)

df_qa.select(
    "event_id", "latitude_parsed",
    "rejection_reasons", "qa_status"
).show(truncate=False)

assert df_qa.count() == 1
assert df_qa.filter(F.size("rejection_reasons") > 0).count() == 1
assert df_qa.filter(F.col("qa_status") == "PASS").count() == 1

print("QA-B03: PASS — 1/1 record uji ditolak.")
print("Data bersih produksi tetap:", df_clean.count())
print("Karantina produksi tetap:", df_quarantine.count())
```

Hasil yang diharapkan (isi aktual setelah cell dijalankan): satu record `QA_INVALID_LATITUDE`, latitude 150.0, alasan `[Latitude tidak valid]`, status PASS; DataFrame produksi tetap 40 data bersih dan 0 karantina. Uji ini terfokus pada aturan latitude setelah casting, bukan pengujian seluruh kemungkinan input rusak. Perbarui baris QA-B03 menjadi PASS hanya jika hasil benar-benar sesuai. Simpan output notebook.

## Bukti yang perlu dilampirkan

- Output schema dan jumlah mentah/bersih/karantina (notebook).
- Output pengujian QA-B03.
- Output validasi agregasi dan jendela UTC (notebook).
- Screenshot Table Editor lima tabel dan query `cek_duplikat.sql`.
- Output audit setelah dua run dan screenshot dashboard setelah filter diuji.

Kredensial dan output informasi koneksi tidak perlu disertakan pada repositori publik.
