# Temuan Analitis — Kejadian Banjir

Anggota B | Dataset `banjir_raw_utc.csv` | Jendela UTC 1 Oktober 2026 00:00 (inklusif) hingga 1 November 2026 00:00 (eksklusif).

Sumber data proyek: Geoportal BNPB, sebagaimana didokumentasikan oleh Anggota A. Analisis didasarkan pada 40 record hasil pipeline, bukan klaim mengenai seluruh kejadian banjir di Indonesia. Output agregasi dapat dilihat pada [notebook PySpark](https://github.com/Danarkcw/ipsd-flood-pipeline/blob/307ecfa36315b62e00dc81d4108a67e6d84b8eb0/notebooks/02_spark_warehouse.ipynb).

## 1. Persebaran kejadian

| Provinsi | Jumlah kejadian | Persentase |
|---|---:|---:|
| Sumatera Utara | 19 | 47,5% |
| Aceh | 12 | 30,0% |
| Sumatera Barat | 3 | 7,5% |
| Jawa Tengah | 3 | 7,5% |
| Jawa Timur | 2 | 5,0% |
| Jawa Barat | 1 | 2,5% |
| **Total** | **40** | **100%** |

Data mencakup 6 provinsi dan 29 kabupaten/kota. Sumatera Utara mencatat kejadian terbanyak (19), disusul Aceh (12). Kedua provinsi mencakup 31 dari 40 record (77,5%). Hal ini mendeskripsikan konsentrasi kejadian dalam dataset, bukan ukuran probabilitas atau risiko banjir nasional.

## 2. Jumlah penderita yang dilaporkan

| Kategori analitis | Jumlah kejadian | Persentase dari 40 |
|---|---:|---:|
| 0–99 | 5 | 12,5% |
| 100–999 | 11 | 27,5% |
| 1000+ | 20 | 50,0% |
| Unknown | 4 | 10,0% |

Sebanyak 20 record (50% dari seluruh dataset) mencatat nilai penderita minimal 1.000. Jumlah nilai penderita yang terisi adalah 151.149 pada 36 record. Sumatera Utara mencatat penjumlahan nilai penderita terbesar, yaitu 86.189 (17 record dengan nilai tersedia). Menurut definisi sementara tim yang merujuk istilah buletin BNPB, penderita bersatuan jiwa; satuan ini belum dikonfirmasi pada dokumentasi API yang digunakan. Penjumlahan antar-event tidak membuktikan jumlah individu yang unik.

Kategori yang digunakan adalah interval analitis untuk visualisasi proyek, bukan klasifikasi tingkat bahaya resmi.

## 3. Kerusakan rumah

| Kategori rumah rusak | Jumlah kejadian | Persentase |
|---|---:|---:|
| 0 | 28 | 70,0% |
| 1–10 | 6 | 15,0% |
| 11+ | 6 | 15,0% |

Total nilai rumah rusak yang tercatat adalah 514 dari 40 record. Aceh mencatat nilai agregat terbesar, yaitu 432 (84,0% dari total nilai rumah rusak). Ini menunjukkan jumlah kejadian dan besarnya kerusakan yang tercatat tidak selalu sebanding: Sumatera Utara memiliki event terbanyak, sedangkan Aceh memiliki nilai agregat rumah rusak terbesar.

## 4. Kelengkapan data dampak

| Atribut | Record terisi | Record kosong | Jumlah nilai terisi |
|---|---:|---:|---:|
| meninggal | 0 | 40 | Tidak tersedia |
| hilang | 1 | 39 | 1 |
| terluka | 1 | 39 | 1 |
| menderita | 36 | 4 | 151.149 |
| mengungsi | 14 | 26 | 16.795 |
| terendam | 32 | 8 | 33.577 |
| rumah_rusak | 40 | 0 | 514 |

Missing value dipertahankan sebagai NULL. Tidak adanya nilai meninggal tidak dapat disimpulkan sebagai tidak adanya korban meninggal. Jumlah pengungsi dan terendam hanya berasal dari record yang mempunyai nilai. Definisi sementara terendam adalah unit rumah menurut istilah buletin BNPB, tetapi satuan API perlu dikonfirmasi.

## 5. Implikasi bagi dashboard

- Grafik per provinsi menjawab wilayah dengan kejadian terbanyak pada periode yang dipilih.
- Grafik kategori penderita dan kerusakan menunjukkan distribusi dampak yang dilaporkan, termasuk kategori Unknown bila tersedia.
- Filter tanggal menggunakan UTC dan filter wilayah membaca tabel fakta `flood_events`; hasil ringkasan lintas jendela tumpang tindih tidak boleh dijumlahkan begitu saja.
- KPI agregat dampak idealnya disertai cakupan record terisi, agar data kosong tidak dianggap nol.
- Keterbatasan periode satu bulan, kelengkapan pelaporan yang berbeda, definisi satuan yang belum pasti, dan kemungkinan orang/rumah terdampak pada lebih dari satu event perlu diperhatikan. Tidak dilakukan inferensi kausal maupun generalisasi nasional.
