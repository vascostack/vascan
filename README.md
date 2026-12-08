<div align="center">
  <img src="docs/assets/logo.png" alt="Vascan Logo" width="400">

  <h1>VASCAN RECON TOOLKIT</h1>
  <p><b>A Modular Web Reconnaissance & Misconfiguration Scanner</b></p>

  <p>
    <img src="https://shields.io" alt="Version 0.1.0">
    <a href="https://www.python.org/downloads/"><img src="https://shields.io" alt="Python 3.10+"></a>
    <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-red.svg" alt="License: MIT"></a>
    <a href="http://makeapullrequest.com"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
  </p>
</div>


---

## Tentang Vascan

**Vascan Recon Toolkit** adalah alat CLI (*Command Line Interface*) berbasis Python yang dirancang khusus untuk membantu *penetration tester*, *bug hunter*, dan *security researcher* dalam melakukan *reconnaissance* (pengintaian) dan mendeteksi kesalahan konfigurasi (*misconfiguration*) pada aplikasi web secara cepat, efisien, dan otomatis.

Tools ini menggabungkan berbagai pengecekan mulai dari *security headers*, kerentanan CORS, *sensitive path probing*, hingga ekstraksi *secrets* dan metadata tersembunyi dari response API. Pengguna tetap dituntut untuk memahami konteks temuan dan memverifikasi hasil secara manual.

> ** Bukan *auto-pwner*:** Vascan tidak otomatis mengeksploitasi celah. Pengguna tetap harus menguji temuan secara etis dan mematuhi batasan *scope* yang diizinkan.

---

## Fitur Utama

Vascan dilengkapi dengan **5 modul pemindaian** dan **sistem pelaporan** yang lengkap:

| No | Modul | Deskripsi | Tipe |
| :--- | :--- | :--- | :--- |
| 1 |  **Security Headers** | Deteksi HSTS, CSP, X-Frame-Options, X-Content-Type-Options, `X-Powered-By`, dan banner server yang hilang/bocor. | Pasif |
| 2 |  **CORS Checker** | Deteksi *wildcard* (`*`), *reflected origin*, *credentials leak* (`ACAC: true`), preflight `OPTIONS`, dan teknik *bypass* (subdomain/prefix/suffix). | Aktif |
| 3 |  **Sensitive Paths** | *Probe* path umum yang sering bocor: `.env`, `.git/config`, `backup.zip`, `config.php`, `.DS_Store`, `robots.txt`, dll. | Aktif |
| 4 |  **Secrets Extractor** | *Grep* pola API Keys (Firebase, AWS, Stripe), JWT, dan flag CTF (`SML{...}`) dari body respons. | Pasif |
| 5 |  **Extract Metadata** | Ekstraksi data seperti `data_enc`, `nonce`, `VITE_LIBSODIUM_KEY`, email, URL internal, dan string Base64 panjang dari API/Bundle. | Pasif |
| 6 |  **Output Generator** | Menghasilkan laporan interaktif berwarna di terminal, serta file `report.json` (untuk automation) dan `report.html` (untuk client reporting). | Built-in |
| 7 |  **Multi-Target Mode** | Melakukan *scan* massal dari file `.txt`, atau *pipe* langsung dari tools lain (misal: hasil `crt.sh` atau `subfinder`). | Built-in |
| 8 |  **Rate Limiter & Proxy** | Dilengkapi pengatur kecepatan request (`--rate`), dukungan Proxy (Burp Suite/ZAP), dan *Retry* otomatis untuk mencegah blokir WAF. | Built-in |

---

## 🎛️ Tabel Flag / Opsi CLI

| Flag | Deskripsi | Default | Wajib? |
| :--- | :--- | :--- | :--- |
| `--url` | Target URL tunggal yang akan dipindai. | - | Ya (salah satu) |
| `--targets` | File teks berisi daftar URL (1 URL per baris). | - | Ya (salah satu) |
| `--rate` | Batas request per detik (Rate-limiting). | `5` | Tidak |
| `--active` | Mengaktifkan modul CORS & Sensitive Paths. | `False` | Tidak |
| `--i-have-permission` | Konfirmasi bahwa target in-scope. **Wajib jika pakai `--active`**. | `False` | Ya (jika aktif) |
| `--proxy` | Proxy HTTP/SOCKS (contoh: `http://127.0.0.1:8080`). | - | Tidak |
| `--ua` | Custom User-Agent. | `vascan/0.1` | Tidak |
| `--out` | Prefix nama file output (JSON & HTML). | `report` | Tidak |
| `--log` | Simpan log eksekusi ke file. | - | Tidak |
| `-v`, `--verbose` | Tampilkan log detail (DEBUG). | `False` | Tidak |
| `--no-banner` | Sembunyikan banner ASCII merah. | `False` | Tidak |
| `-h`, `--help` | Tampilkan menu bantuan. | - | Tidak |

---

##  Persyaratan Sistem

- **Python 3.10** atau lebih baru.
- **OS:** Linux, macOS, atau Windows (via WSL).
- **Dependencies:** Hanya menggunakan `requests`, `rich`, dan `jinja2` (sangat ringan).
- **Terminal:** Mendukung warna ANSI (untuk tampilan tabel).

---

---

## ⚠️ Legal Disclaimer

Penggunaan **Vascan Recon Toolkit** untuk memindai target tanpa izin tertulis adalah tindakan ilegal. Pengembang tidak bertanggung jawab atas penyalahgunaan atau kerusakan yang disebabkan oleh alat ini. Gunakan secara etis dan sesuai batasan *scope* yang diizinkan.

##  Instalasi dan Menjalankan

### Opsi 1: Kali Linux / Ubuntu / macOS

1. Pastikan Python dan Git tersedia:
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git

```

---

## 🤝 Contributors
- [@vascostack](https://github.com)
- [@Vascoai](https://github.com)




