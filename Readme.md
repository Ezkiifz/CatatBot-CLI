<p align="center">
  <img src="img/CB-Logo-4.png" width="160" alt="Logo-CB">
</p>
<h1 align="center">Catatbot-CLI</h1>
Alat catatan aktivitas semua orang berbasis chatbot Gemini pada command line interface (CLI) yang dibuat dengan Python dan SQLite. Pengguna dapat mendaftar, masuk, dan menyimpan catatan pribadi yang berisi aktivitas yang ingin dilakukan atau yang telah dilakukan pada kegiatan sehari-hari.

## Fitur
- Registrasi dan login pengguna
- Peran pengguna (`admin` dan `user`)
- Penyimpanan data lokal menggunakan SQLite

## Teknologi

[![My Skills](https://skillicons.dev/icons?i=py,sqlite)](https://skillicons.dev)

## Struktur Proyek Lokal
```
CatatBot-CLI/
├── main.py 
├── ui.py
├── auth.py
├── searchLogic.py
├── user_pages.py
├── admin_pages.py
├── db.py            
├── .env            
├── .env.example     
├── .gitignore
└── README.md
```

## Instalasi untuk kolaborasi 
1. Kloning repositori ini (disarankan buat folder secara mandiri):

   ```bash
   git clone <url-repositori> .
   ```

2. (Opsional) Buat dan aktifkan virtual environment:

   ```bash
   py -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. Salin file konfigurasi, lalu isi nilainya:

   ```bash
   # Windows
   copy .env.example .env
   # macOS / Linux
   cp .env.example .env
   ```

5. Jalankan database SQlite:

   ```bash
   py db.py
   ```

## Cara Menjalankan Skrip

```bash
py main.py
```

## Command untuk mendapatkan hak akses Admin (Sesuaikan name, username, email dan password)

```bash
python -c "from db import get_db_connect; con = get_db_connect(); con.execute(\"INSERT INTO users (fullname, username, email, password, role) VALUES ('', '', '', '', 'admin')\"); con.commit(); con.close(); print('Admin Created Succesfully!')"
```

## Panduan cara menggunakan CatatBot

[PANDUAN DAN DEMO](https://www.youtube.com/watch?v=Jn8vlTLeu8k)

## Tim Kami

| <img src="https://github.com/fanaism.png" width="100" alt="Safana"> | <img src="https://github.com/zalfalfh.png" width="100" alt="Ratu Zalfa"> | <img src="https://github.com/fannlawliet.png" width="100" alt="Shifan"> | <img src="https://github.com/Ezkiifz.png" width="100" alt="Ezkii"> |
|:---:|:---:|:---:|:---:|
| **Safana** | **Ratu Zalfa** | **Shifan** | **Ezkii** |
| [@fanaism](https://github.com/fanaism) | [@zalfalfh](https://github.com/zalfalfh) | [@fannlawliet](https://github.com/fannlawliet) | [@Ezkiifz](https://github.com/Ezkiifz) |