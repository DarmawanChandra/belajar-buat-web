"""Aplikasi hafalan kosakata. Jalankan: streamlit run app.py"""
from datetime import date, timedelta
from html import escape

import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Kosakata", page_icon="📘", layout="centered")
db.siapkan()

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
html, body, [class*="st-"] { font-family: 'Plus Jakarta Sans', sans-serif; }
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded'; }
.kartu { background: linear-gradient(145deg,#1c2340,#161c34); border: 1px solid #2c3560;
  border-radius: 24px; padding: 56px 24px; text-align: center; margin: 16px 0;
  box-shadow: 0 18px 40px rgba(0,0,0,.35); }
.kartu .kata { font-size: 2.6rem; font-weight: 800; margin: 0; overflow-wrap: anywhere; }
.kartu .arti { color: #b9a6ff; font-size: 1.4rem; margin-top: 16px; }
.kartu .contoh { color: #9aa3c7; font-style: italic; margin-top: 8px; }
.stButton button, .stFormSubmitButton button { border-radius: 14px; font-weight: 600; width: 100%; }
.st-key-benar button { background: #2f6f57; border-color: #3f8f72; color: #eafff5; }
.st-key-salah button { background: #7a3b4a; border-color: #9c4e60; color: #fff0f2; }
</style>""", unsafe_allow_html=True)


def kartu(isi):
    st.markdown(f'<div class="kartu">{isi}</div>', unsafe_allow_html=True)


def nilai(id_kata, benar):
    db.jawab(id_kata, benar)
    st.session_state.buka = False


def buka_arti():
    st.session_state.buka = True


def halaman_latihan():
    antrean = db.hari_ini()
    if not antrean:
        pesan = "Beres untuk hari ini 🎉" if db.semua() else "Belum ada kata"
        saran = "Sampai ketemu besok." if db.semua() else "Tambahkan kata pertamamu di tab Tambah."
        kartu(f'<div class="kata">{pesan}</div><div class="contoh">{saran}</div>')
        return
    k = antrean[0]
    st.caption(f"{len(antrean)} kata menunggu")
    isi = f'<div class="kata">{escape(k["inggris"])}</div>'
    if st.session_state.get("buka"):
        isi += f'<div class="arti">{escape(k["arti"])}</div>'
        isi += f'<div class="contoh">{escape(k["contoh"])}</div>'
        kartu(isi)
        kiri, kanan = st.columns(2)
        kiri.button("Salah", key="salah", on_click=nilai, args=(k["id"], False), width="stretch")
        kanan.button("Benar", key="benar", on_click=nilai, args=(k["id"], True), width="stretch")
    else:
        kartu(isi)
        st.button("Lihat arti", type="primary", on_click=buka_arti, width="stretch")


def halaman_tambah():
    with st.form("tambah", clear_on_submit=True):
        inggris = st.text_input("Kata bahasa Inggris")
        arti = st.text_input("Arti")
        contoh = st.text_area("Contoh kalimat (boleh kosong)")
        if st.form_submit_button("Simpan", type="primary"):
            if inggris.strip() and arti.strip():
                db.tambah(inggris.strip(), arti.strip(), contoh.strip())
                st.toast("Kata tersimpan")
                st.rerun()
            else:
                st.warning("Kata dan arti wajib diisi.")

    for k in db.semua():
        with st.expander(f"{k['inggris']} — {k['arti']}"):
            with st.form(f"ubah{k['id']}"):
                inggris = st.text_input("Kata", k["inggris"])
                arti = st.text_input("Arti", k["arti"])
                contoh = st.text_area("Contoh", k["contoh"])
                kiri, kanan = st.columns(2)
                if kiri.form_submit_button("Simpan perubahan"):
                    if inggris.strip() and arti.strip():
                        db.ubah(k["id"], inggris.strip(), arti.strip(), contoh.strip())
                        st.rerun()
                    else:
                        st.warning("Kata dan arti wajib diisi.")
                if kanan.form_submit_button("Hapus"):
                    db.hapus(k["id"])
                    st.rerun()


def halaman_progres():
    a, b, c = st.columns(3)
    a.metric("Total kata", len(db.semua()))
    b.metric("Perlu diulang", len(db.hari_ini()))
    c.metric("Streak", f"{db.streak()} hari")
    riwayat = db.riwayat()
    tanggal = [(date.today() - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    data = pd.DataFrame({"Tanggal": tanggal, "Latihan": [riwayat.get(t, 0) for t in tanggal]})
    st.subheader("7 hari terakhir")
    st.bar_chart(data, x="Tanggal", y="Latihan", color="#9d86ff")


st.title("Kosakata")
tab1, tab2, tab3 = st.tabs(["Latihan", "Tambah", "Progres"])
with tab1:
    halaman_latihan()
with tab2:
    halaman_tambah()
with tab3:
    halaman_progres()
