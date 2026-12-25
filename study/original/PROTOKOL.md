# Protokol topik 1: validasi eksternal semu akibat sampel duplikat di dataset GEO kardiovaskular

Status: **v1.0 DIBEKUKAN 25 Desember 2026 atas persetujuan peneliti.** Belum didaftarkan di OSF. Perubahan sesudah ini hanya lewat AMANDEMEN.md.

Judul kerja: *Hidden sample duplication across public cardiovascular transcriptomic datasets inflates apparent external validation*

## 1. Pertanyaan dan hipotesis

| | Hipotesis | Ukuran utama |
|---|---|---|
| H1 (utama) | AUC di dataset duplikat lebih tinggi daripada di dataset independen, untuk signature yang sama | Selisih AUC median, IK95 bootstrap |
| H2 | Duplikasi antar-dataset juga ada di luar data internal | Proporsi pasangan dataset dengan >= 1 sampel duplikat terkonfirmasi, IK95 Clopper-Pearson |
| H3 | Artikel yang memakai GSE59867 dan GSE62646 umumnya tidak menyebut duplikasinya | Proporsi artikel, IK95 |

H1 tidak bergantung pada hasil H2. Bila H2 menemukan nol kasus baru, hasil itu tetap dilaporkan beserta batas atas IK95.

## 2. Yang sudah diketahui dari data internal

Bagian ini **eksploratif** dan harus dilaporkan demikian.

**Duplikat**

| Pasangan | Temuan | Tingkat bukti |
|---|---|---|
| GSE59867 / GSE62646 | 95 dari 98 sampel cocok satu-satu | 3 dari 3 pasangan yang dicek punya MD5 CEL sama; 92 lainnya belum dicek |
| GSE71226 / GSE97320 | Ketiga kontrol sehat sama; sampel pasien berbeda | 3 dari 3 MD5 CEL sama |
| GSE2240 / GSE3585 | 5 jantung non-gagal tampak berpasangan berurutan | **Dugaan.** CEL berbeda, tetapi satu pasang yang dicek dipindai di hari yang sama, selisih 12 menit (5 Nov 2002). Mungkin jantung yang sama |

Deskripsi GEO keempat dataset pada dua baris pertama tidak menyebut tumpang tindih di bagian yang saya baca (judul, desain, relasi).

**Inflasi AUC** (60 signature acak berisi 10 gen dari 300 gen teratas, dilatih di GSE59867)

| Model | Validasi silang | GSE62646 (duplikat) | GSE48060 (independen) | GSE60993 (independen) |
|---|---|---|---|---|
| Logistik | 0,916 | **0,980** | 0,767 | 0,777 |
| SVM-RBF | 0,885 | **0,968** | 0,730 | 0,765 |
| Random forest | 0,896 | **0,974** | 0,732 | 0,727 |
| Signature dengan AUC >= 0,80 | 99% | **100%** | 21% | 32% |

Dengan label acak, SVM tetap mencapai AUC 1,00 di GSE62646 terhadap label acak itu.

Perancu: dataset independen memakai kontrol sehat, platform lain, dan darah utuh, sedangkan pasangan duplikat memakai kontrol CAD dan PBMC. Jadi selisihnya bukan murni efek duplikasi. Analisis 4.1b mengatasi ini.

## 3. Data

- **Internal:** 37 dataset yang sudah diunduh (142 pasangan pada platform sama).
- **Eksternal:** 183 dataset, 12.030 sampel, di `hasil/daftar_dataset.csv`. Disusun hanya dari metadata; ekspresinya belum diunduh.
- **Syarat masuk:** manusia, microarray ekspresi, topik kardiovaskular di judul, 6-2.000 sampel, satu platform, minimal dua dataset pada platform itu.
- **Dikeluarkan:** SuperSeries dan subseries-nya, serta dataset yang di GEO sudah menyatakan memakai ulang sampel. Catat jumlahnya; yang terakhir dilaporkan terpisah sebagai duplikasi yang diungkapkan.
- **Artikel:** 59 hasil Europe PMC untuk kedua nomor dataset, di `hasil/artikel_59867_62646.csv`.

## 4. Analisis

### 4.1 Inflasi AUC (H1)
a. Ulangi tabel di atas dengan 1.000 signature; laporkan selisih AUC per signature dan IK95 bootstrap pada tingkat pasien.
b. **Analisis kunci, bebas perancu:** bagi pasien GSE59867 menjadi latih dan uji tanpa irisan. Bandingkan AUC pada (i) sampel GSE62646 yang pasiennya ada di data latih dan (ii) sampel GSE62646 yang pasiennya tidak ada di data latih. Platform, jaringan, dan kontrol sama, jadi selisihnya murni akibat duplikasi. Ulangi 500 kali.
c. Kontrol negatif dengan label acak pada rancangan yang sama. Harapan: jauh di atas 0,5 pada (i), sekitar 0,5 pada (ii).
d. Kurva dosis: proporsi duplikat 0, 25, 50, 75, 100%.

### 4.2 Pemindaian duplikat (H2)
1. Korelasi Spearman antar semua sampel pada platform sama (`04_detektor.py`).
2. Skor = (1 - r terbaik kedua) / (1 - r terbaik), dan pasangan harus saling terbaik.
3. **Skrining:** skor >= 2. **Konfirmasi:** MD5 CEL sama = duplikat pasti. Bila CEL tidak ada: skor >= 6 = duplikat mungkin. Selain itu = tidak terbukti.
4. Kalibrasi internal: sensitivitas 98/98 pada skor >= 2, dengan 2 sampel lain terjaring, keduanya dari GSE2240/GSE3585. Skor duplikat terendah 7,8 dan non-duplikat tertinggi 5,5. Ambang dipilih setelah melihat data internal, jadi kinerjanya harus dinilai di data eksternal.

Batas metode: hanya mendeteksi **array yang sama**. Orang yang sama pada waktu berbeda praktis tidak terdeteksi (0-1% pada uji GSE59867 dengan ambang sidik jari 0,7), jadi angka H2 adalah batas bawah.

### 4.3 Telaah artikel (H3)
Dua penelaah independen mengisi: peran tiap dataset, digabung atau tidak, AUC yang dilaporkan, dan apakah tumpang tindih disebut. Kesepakatan: kappa Cohen. Hitungan 46 dari 59 yang memuat kata seperti "validation set" atau "independent" hanya petunjuk kasar, bukan hasil.

## 5. Kriteria berhasil, ditetapkan di awal
- H1 terbukti bila batas bawah IK95 selisih AUC pada 4.1b (i dikurangi ii) di atas 0.
- H2 bersifat deskriptif, tanpa ambang keberhasilan.
- H3 terbukti bila batas bawah IK95 proporsi artikel yang tidak menyebut tumpang tindih di atas 50%.

## 6. Etika penulisan
- Gunakan istilah "sampel duplikat" atau "tidak diungkapkan di GEO", bukan "pelanggaran".
- Baca artikel asal keempat dataset lebih dulu; tumpang tindih mungkin disebut di sana.
- Hubungi pembuat dataset sebelum mengirim naskah dan sertakan jawabannya.
- Jangan membuat daftar nama artikel sebagai "pelaku"; laporkan secara agregat.
- Sitasi doppelgangR ([DOI](https://doi.org/10.1093/jnci/djw146)) sebagai metode pendahulu, dan bandingkan hasilnya dengan detektor ini.

## 7. Berkas
Hash SHA-256 detektor, skrip inflasi, dan daftar dataset ada di `hasil/hash_terkunci.txt`. Perubahan setelah persetujuan harus dicatat sebagai amandemen bertanggal.
