# Menjalankan workflow (n8n + Google Sheets)

> Versi bahasa Inggris: [setup-n8n.md](setup-n8n.md). Isinya sama.

Pertama kali kira-kira 20 menit. Semuanya jalan di laptop kamu, kecuali
spreadsheet-nya, yang disimpan di akun Google kamu.

## 1. Nyalakan stack

```bash
make up        # build service-nya, lalu jalankan service + n8n
make import    # sekali saja: masukkan workflow ke n8n
```

Jalankan `make import` lagi **hanya** kalau mau mereset workflow: perintah ini
menimpa semua yang sudah kamu ubah di n8n (ID spreadsheet dan credential).

- Service: http://localhost:8000/health
- n8n: http://localhost:5678

Keduanya cuma bisa diakses dari laptop ini (`127.0.0.1`). Waktu pertama dibuka,
n8n minta kamu bikin akun owner. Akun ini lokal di n8n kamu, bukan akun cloud.

## 2. Spreadsheet

Bikin Google Spreadsheet dengan tiga tab yang namanya persis **Statements**,
**Review**, dan **Payouts**. Paste baris header di bawah ke baris 1 tiap tab
(copy satu baris utuh; Sheets otomatis memecahnya jadi kolom):

| Tab | Baris 1 |
|---|---|
| Statements | `received_at	file	format	currency	lines	auto	review	stated_total	computed_total	payable	issues` |
| Review | `received_at	file	row	title	amount	currency	suggestion	method	score	reasons	flags	note	decision	decided_by` |
| Payouts | `received_at	file	currency	writer_id	name	amount` |

Pemisahnya karakter tab. Kalau semuanya masuk ke satu sel, pakai
*Data → Split text to columns → Tab*.

Copy ID spreadsheet dari URL-nya:
`https://docs.google.com/spreadsheets/d/<BAGIAN INI>/edit`.

## 3. Credential Google untuk n8n

n8n butuh izin kamu untuk menulis ke spreadsheet itu. Google menyebutnya
OAuth client. Client ini milik kamu sendiri; tidak ada aplikasi pihak lain.

1. Buka https://console.cloud.google.com, lalu bikin project (nama bebas,
   misalnya `royalty-statement-automation`). Organisasi: *No organization*.
2. **APIs & Services → Library**: aktifkan **Google Sheets API** dan
   **Google Drive API**.
3. **Google Auth Platform** (OAuth consent screen), klik *Get started*:
   - *App information*: nama app bebas (misalnya `n8n local`), support email
     pakai email kamu.
   - *Audience*: **External**.
   - *Contact information*: email kamu.
   - Setujui kebijakan data Google, lalu *Create*.
   - Lalu buka **Audience → Test users → Add users** dan tambahkan alamat
     Google yang nanti dipakai login. Kalau lupa, login dari n8n ditolak
     (`access_denied`).
   - Status publikasi biarkan **Testing**. Jangan *Publish app*.
   - Scope tidak perlu diisi; n8n yang memintanya waktu login.
4. **Clients → Create client**:
   - Kalau ditanya data apa yang diakses, pilih **User data** (bukan
     *Application data*, itu untuk service account).
   - Tipe: **Web application** (bukan *Desktop app*).
   - *Authorized redirect URIs*:
     `http://localhost:5678/rest/oauth2-credential/callback`
     (n8n menampilkan URL yang sama di form credential-nya).
   - *Create*, dan jangan tutup jendela yang menampilkan client ID dan secret.
5. Di n8n: **Credentials → Add credential → Google Sheets OAuth2 API**. Paste
   client ID dan secret, klik **Sign in with Google**, pilih akun kamu. Google
   akan bilang app-nya belum diverifikasi; itu wajar untuk app sendiri dalam
   mode testing. Klik *Advanced → Go to ... (unsafe)* untuk lanjut.

Client secret jangan disimpan di file repo. Selama app masih mode testing,
login Google kedaluwarsa setelah 7 hari; sambungkan ulang credential-nya
kalau itu terjadi.

Kalau n8n menawarkan *Connect a model* untuk AI Assistant-nya, tutup saja.
Workflow ini tidak memakainya.

## 4. Sambungkan workflow

Buka **Statement intake** di n8n:

1. Di node **Prepare file**, ganti `PASTE_YOUR_SPREADSHEET_ID_HERE` dengan ID
   spreadsheet kamu.
2. Di masing-masing node **Add to Statements / Review / Payouts**, pilih
   credential dari langkah 3.
3. Simpan, lalu aktifkan (publish) workflow-nya.

## 5. Coba

Buka URL form dari node **Upload statement** (production URL), lalu upload
file dari `data/statements/`:

| File | Yang seharusnya terlihat |
|---|---|
| `harbour_2026Q2.csv` | 14/14 otomatis, payout ditambahkan |
| `harbour_2026Q3.csv` | 14/14 otomatis, tapi **DITAHAN** (HELD): total yang tertulis selisih 25,00; tidak ada payout |
| `stream_north_2026-09.csv` | 14 otomatis, 11 masuk Review (salah ketik dengan saran, lagu yang bukan milik kita, satu duplikat) |
| `pacific_2026H1.csv` | 11 otomatis, penyesuaian negatif masuk Review |
| CSV lain | "Could not process this file" |

## Data apa yang keluar dari laptop kamu

Hanya yang ditulis workflow ke spreadsheet: nama file, judul lagu, nominal,
saran, dan total payout (di sini semuanya data sintetis). File statement dan
katalognya tetap lokal. Kalau nanti pakai data asli, di titik inilah harus
dicek dulu dengan aturan data perusahaan sebelum disambungkan.
