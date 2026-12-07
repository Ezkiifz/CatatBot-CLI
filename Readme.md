# CatatBot-CLI

Skrip catatan berbasis chatbot di command line interface (CLI) yang dibuat dengan Python dan SQLite. Pengguna dapat mendaftar, masuk, dan menyimpan catatan pribadi.

## Fitur

- Registrasi dan login pengguna
- Peran pengguna (`admin` dan `user`)
- Penyimpanan data lokal menggunakan SQLite

## Teknologi

[![My Skills](https://skillicons.dev/icons?i=py,sqlite)](https://skillicons.dev)

## Struktur Proyek

```
CatatBot-CLI/
├── main.py          
├── db.py            
├── .env            
├── .env.example     
├── .gitignore
└── README.md
```

## Instalasi untuk kolaborasi

1. Kloning repositori ini:

   ```bash
   git clone <url-repositori>
   cd CatatBot-CLI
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

## Command agar Mendapatkan Hak Akses Admin
```bash
py -c "import bcrypt; from db import get_db_connect; con = get_db_connect(); pw = bcrypt.hashpw(b'admin123', bcrypt.gensalt()); con.execute('INSERT INTO users (fullname, username, email, password, role, status) VALUES (?, ?, ?, ?, ?, ?)', ('Administrator', 'admin', 'admin@gmail.com', pw, 'admin', 'active')); con.commit(); con.close(); print('Admin created successfully')"
```




