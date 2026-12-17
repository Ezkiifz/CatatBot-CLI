<p align="center">
  <img src="img/CB-Logo-4.png" width="160" alt="CatatBot Logo">
</p>
<h1 align="center">CatatBot-CLI</h1>

CatatBot is a Gemini-powered chatbot for tracking daily activities through a command line interface (CLI), built with Python and SQLite. Users can register, log in, and save personal notes about activities they plan to do or have already done.

## Features
- User registration and login
- User roles (`admin` and `user`)
- Local data storage with SQLite

## Tech Stack

[![My Skills](https://skillicons.dev/icons?i=py,sqlite)](https://skillicons.dev)

## Project Structure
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

## Installation
1. Clone this repository:

   ```bash
   git clone <repository-url>
   cd CatatBot-CLI
   ```

2. (Optional) Create and activate a virtual environment:

   ```bash
   py -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux (use python3 instead of py)
   source venv/bin/activate
   ```

3. Copy the configuration file, then fill in the values:

   ```bash
   # Windows
   copy .env.example .env
   # macOS / Linux
   cp .env.example .env
   ```

4. Set up the database:

   ```bash
   py db.py
   ```

## How to Run the Application

```bash
py main.py
```

## Creating an Administrator Account

Fill in the full name, username, email, and password before running this command:

```bash
python -c "from db import get_db_connect; con = get_db_connect(); con.execute(\"INSERT INTO users (fullname, username, email, password, role) VALUES ('', '', '', '', 'admin')\"); con.commit(); con.close(); print('Admin created successfully!')"
```

## User Guide

[Watch the demo and guide](https://www.youtube.com/watch?v=Jn8vlTLeu8k)

## Our Team

| <img src="https://github.com/fanaism.png" width="100" alt="Safana"> | <img src="https://github.com/zalfalfh.png" width="100" alt="Ratu Zalfa"> | <img src="https://github.com/fannlawliet.png" width="100" alt="Shifan"> | <img src="https://github.com/Ezkiifz.png" width="100" alt="Ezkii"> |
|:---:|:---:|:---:|:---:|
| **Safana** | **Ratu Zalfa** | **Shifan** | **Ezkii** |
| [@fanaism](https://github.com/fanaism) | [@zalfalfh](https://github.com/zalfalfh) | [@fannlawliet](https://github.com/fannlawliet) | [@Ezkiifz](https://github.com/Ezkiifz) |