"""Semua urusan database (SQLite) dan jadwal ulang."""
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta

DB_FILE = "kosakata.db"
JARAK = [1, 3, 7, 14, 30]  # jeda hari setiap kali jawaban benar


@contextmanager
def koneksi():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # otomatis commit
            yield conn
    finally:
        conn.close()


def siapkan():
    with koneksi() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS kata (
            id INTEGER PRIMARY KEY,
            inggris TEXT NOT NULL,
            arti TEXT NOT NULL,
            contoh TEXT DEFAULT '',
            level INTEGER DEFAULT 0,
            jadwal TEXT NOT NULL)""")
        c.execute("CREATE TABLE IF NOT EXISTS latihan (tanggal TEXT, benar INTEGER)")


def tambah(inggris, arti, contoh):
    with koneksi() as c:
        c.execute("INSERT INTO kata (inggris, arti, contoh, jadwal) VALUES (?,?,?,?)",
                  (inggris, arti, contoh, date.today().isoformat()))


def ubah(id_kata, inggris, arti, contoh):
    with koneksi() as c:
        c.execute("UPDATE kata SET inggris=?, arti=?, contoh=? WHERE id=?",
                  (inggris, arti, contoh, id_kata))


def hapus(id_kata):
    with koneksi() as c:
        c.execute("DELETE FROM kata WHERE id=?", (id_kata,))


def semua():
    with koneksi() as c:
        return c.execute("SELECT * FROM kata ORDER BY id DESC").fetchall()


def hari_ini():
    """Kata yang jadwalnya sudah tiba."""
    with koneksi() as c:
        return c.execute("SELECT * FROM kata WHERE jadwal <= ? ORDER BY jadwal, id",
                         (date.today().isoformat(),)).fetchall()


def jawab(id_kata, benar):
    """Benar: jarak naik (1, 3, 7, 14, 30). Salah: kembali ke 1 hari."""
    with koneksi() as c:
        level = c.execute("SELECT level FROM kata WHERE id=?", (id_kata,)).fetchone()["level"]
        level = min(level + 1, len(JARAK)) if benar else 0
        jeda = JARAK[level - 1] if level else 1
        besok = date.today() + timedelta(days=jeda)
        c.execute("UPDATE kata SET level=?, jadwal=? WHERE id=?",
                  (level, besok.isoformat(), id_kata))
        c.execute("INSERT INTO latihan VALUES (?,?)",
                  (date.today().isoformat(), int(benar)))


def riwayat():
    """{tanggal: jumlah latihan}"""
    with koneksi() as c:
        return dict(c.execute("SELECT tanggal, COUNT(*) FROM latihan GROUP BY tanggal"))


def streak():
    """Jumlah hari berturut-turut latihan."""
    hari = riwayat()
    t = date.today()
    if t.isoformat() not in hari:  # hari ini belum latihan, streak belum putus
        t -= timedelta(days=1)
    n = 0
    while t.isoformat() in hari:
        n, t = n + 1, t - timedelta(days=1)
    return n
