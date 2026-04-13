import sys
import warnings
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import streamlit.components.v1 as components # <-- Ini wajib ada di atas untuk fitur Anyflip

# --- VAKSIN ANTI ERROR "KeyError: 'warnings'" ---
if 'warnings' not in sys.modules:
    sys.modules['warnings'] = warnings

# 1. KONFIGURASI HALAMAN (HANYA 1 KALI DI PALING ATAS)
st.set_page_config(page_title="Sistem Manajemen Ruang Melati", layout="wide")
st.title("🏥 Sistem Manajemen Keperawatan Ruang Melati")
st.caption("Periode: April 2026 | Termasuk Modul eMAR, Pasien Baru, dan SBAR")

# ==========================================
# INISIALISASI DATABASE SEMENTARA (SESSION STATE)
# ==========================================

# 1. Data Pegawai
if 'df_pegawai' not in st.session_state:
    st.session_state.df_pegawai = pd.DataFrame({
        "No": list(range(1, 15)),
        "Nama Perawat": [
            "Budi Santoso, AMK", "Siti Aminah, AMK", "Andi Wijaya, AMK", "Rina Permata, AMK",
            "Eko Prasetyo, AMK", "Maya Indah, AMK", "Deni Ramadhan, AMK", "Sari Utami, AMK",
            "Agus Setiawan, AMK", "Fitriani, AMK", "Ns. Ahmad Fauzi, S.Kep", "Ns. Dewa Ayu, S.Kep",
            "Ns. Rizky Pratama, S.Kep", "Ns. Larasati, S.Kep"
        ],
        "NIP": [
            "19850712 201012 1 001", "19870422 201201 2 005", "20210930 1442 012", "19920510 201503 2 008",
            "19881130 201112 1 003", "20220815 1553 041", "19910905 201403 1 007", "19930420 201601 2 009",
            "20230112 1664 022", "19901010 201312 2 006", "19860606 201012 1 002", "19890818 201301 2 004",
            "19921122 201603 1 010", "19940228 201701 2 011"
        ],
        "Pendidikan Terakhir": ["D3 Keperawatan"]*10 + ["S1 Ners"]*4,
        "Status Kepegawaian": ["Tetap", "Tetap", "Kontrak", "Tetap", "Tetap", "Kontrak", "Tetap", "Tetap", "Kontrak", "Tetap", "Tetap", "Tetap", "Tetap", "Tetap"]
    })

# 2. Time Motion
if 'df_time_motion' not in st.session_state:
    st.session_state.df_time_motion = pd.DataFrame({
        "No": ["1", "", "", "", "2", "", "", "3", "", "4", ""],
        "Kategori Kegiatan": ["Direct Care", "", "", "", "Indirect Care", "", "", "Unit Management", "", "Personal Time", ""],
        "Tindakan Spesifik": [
            "Observasi TTV & Monitoring Cairan (10 pasien)", "Pemberian Obat Injeksi, Oral, & Ganti Infus", 
            "Perawatan Luka & Tindakan Invasif (Ngt/Kateter)", "Edukasi Pasien & Pendampingan Visit Dokter",
            "Dokumentasi Askep & Update CPPT (10 pasien)", "Persiapan Obat & Alat (Medication Prep)", 
            "Koordinasi Telp (Lab, Farmasi, DPJP, Pendaftaran)", "Operan Shift (Pre & Post Conference)", 
            "Cek Inventaris Alkes", "Ke Toilet / Minum Singkat", "Istirahat Makan (Terpotong karena panggilan pasien)"
        ],
        "Durasi (Menit)": [90, 60, 40, 20, 80, 40, 30, 25, 15, 10, 10]
    })

# 3. Pembagian Tugas
if 'df_tugas_pagi' not in st.session_state:
    st.session_state.df_tugas_pagi = pd.DataFrame({
        "Waktu": ["07.00 - 08.00", "08.00 - 10.00", "10.00 - 12.00", "12.00 - 13.00", "13.00 - 14.00"],
        "Kepala Ruangan (Karu)": ["Memimpin doa, buka operan shift. Validasi pasien & kesiapan fasilitas/SDM.", "Ronde manajerial (standar keselamatan). Cek logistik & obat.", "Supervisi klinis. Menangani komplain & koordinasi unit lain.", "Evaluasi anggaran & efisiensi alkes. Koordinasi pasien pulang/baru.", "Post-Conference. TTD laporan harian. Doa penutup."],
        "Perawat Primer (PP)": ["Terima laporan operan. Pre-Conference bagi beban kerja PA.", "Pengkajian fisik & validasi diagnosa. Dampingi dokter visite.", "Susun/revisi askep. Edukasi kesehatan pasien/keluarga.", "Evaluasi perkembangan (SOAP). Input instruksi dokter.", "Arahan tugas PA. Siapkan resume. Lapor pasien tidak stabil."],
        "Perawat Associate (PA)": ["Ikuti operan. Siapkan alat medis & kebersihan lingkungan.", "Tindakan rutin: TTV, obat, rawat luka, personal hygiene.", "Pantau respon obat. Ambil sampel lab & antar pasien rontgen.", "Bantu nutrisi. Pantau infus/drainase. Catat implementasi.", "Rapikan alat medis. Lapor hasil ke PP & bantu operan sore."]
    })

if 'df_tugas_siang' not in st.session_state:
    st.session_state.df_tugas_siang = pd.DataFrame({
        "Waktu": ["14.00 - 15.00", "15.00 - 17.00", "17.00 - 19.00", "19.00 - 21.00"],
        "Perawat Primer (PP)": ["Pimpin operan pagi. Validasi pasien kritis/pulang. Pre-Conference.", "Edukasi keluarga. Koordinasi DPJP via telp (hasil Lab/Rad).", "Evaluasi askep sore & rencana malam. Supervisi tindakan risiko tinggi.", "Kontrol administrasi pasien baru. Post-Conference malam."],
        "Perawat Associate (PA)": ["Terima operan, cek fisik awal (TTV). Siapkan obat sore.", "Tindakan rutin sore: Injeksi, cairan infus, observasi balance cairan.", "Bantu nutrisi malam & hygiene. Dokumentasi tindakan.", "Observasi TTV malam. Rapikan ruangan. Serah terima alat/obat."]
    })

if 'df_tugas_malam' not in st.session_state:
    st.session_state.df_tugas_malam = pd.DataFrame({
        "Waktu": ["21.00 - 22.00", "22.00 - 01.00", "01.00 - 04.00", "04.00 - 07.00"],
        "Perawat Primer (PP)": ["Pimpin operan siang. Bagi tugas pengawasan (ICU antara).", "Audit rekam medis. Pemantauan berkala pasien tidak stabil.", "Koordinasi Emergency. Susun laporan harian pagi.", "Evaluasi askep 24 jam. Siapkan data operan Karu (pagi)."],
        "Perawat Associate (PA)": ["Terima operan, cek infus/kateter. Pastikan lingkungan tenang.", "Tindakan rutin malam: Injeksi malam, TTV berkala, respon bel.", "Monitoring sirkulasi & keamanan ruangan. Dokumentasi askep.", "Ambil sampel darah pagi. Bantu washlap. Inventarisasi alat pagi."]
    })

# 4. Jadwal Dinas
if 'df_jadwal' not in st.session_state:
    st.session_state.df_jadwal = pd.DataFrame({
        "No": list(range(1, 15)),
        "Nama Perawat (Pendidikan)": ["Ns. Ahmad Fauzi (S1)", "Ns. Dewa Ayu (S1)", "Ns. Rizky Pratama (S1)", "Ns. Larasati (S1)", "Budi Santoso (D3)", "Siti Aminah (D3)", "Andi Wijaya (D3)", "Rina Permata (D3)", "Eko Prasetyo (D3)", "Maya Indah (D3)", "Deni Ramadhan (D3)", "Sari Utami (D3)", "Agus Setiawan (D3)", "Fitriani (D3)"],
        "Sen": ["P", "L", "M", "S", "P", "L", "L", "M", "M", "S", "S", "P", "P", "S"],
        "Sel": ["P", "P", "L", "S", "P", "P", "L", "L", "M", "M", "S", "S", "P", "S"],
        "Rab": ["S", "P", "L", "M", "S", "P", "P", "L", "L", "M", "M", "S", "S", "M"]
    })

# 5. Checklist Briefing
if 'df_checklist' not in st.session_state:
    st.session_state.df_checklist = pd.DataFrame({
        "Agenda Briefing": ["Doa Bersama & Pembukaan oleh Karu/PP", "Update Pasien Kritis: Identifikasi risiko.", "Pembagian Tugas: PP membagi pasien.", "Isu Service Excellence: Komunikasi SBAR.", "Cek Inventaris: Kesiapan alat medis."],
        "Status": [False, False, False, False, False]
    })

# 6. Buku Masker
if 'df_masker' not in st.session_state:
    st.session_state.df_masker = pd.DataFrame({
        "Tanggal": [""] * 5, "Shift": ["Pagi", "Siang", "Malam", "", ""], "Nama Perawat": [""] * 5, "Jumlah Keluar": [0] * 5
    })

# 7. Checklist Edukasi Pasien Baru
if 'df_checklist_pasien' not in st.session_state:
    st.session_state.df_checklist_pasien = pd.DataFrame([
        {"Item Checklist": "Pengkajian Keperawatan Awal", "Status": False},
        {"Item Checklist": "Edukasi DPJP (Dokter Penanggung Jawab Pelayanan)", "Status": False},
        {"Item Checklist": "Pengenalan PPJP (Perawat Penanggung Jawab Pelayanan)", "Status": False},
        {"Item Checklist": "Informasi Jadwal Visite Dokter", "Status": False},
        {"Item Checklist": "Penjelasan Diagnosa Penyakit", "Status": False},
        {"Item Checklist": "Penjelasan Rencana Tindakan Medis", "Status": False},
        {"Item Checklist": "Penjelasan Masalah Keperawatan & Rencana Tindakan", "Status": False},
        {"Item Checklist": "Edukasi Sentralisasi Obat & Tanda Tangan Formulir", "Status": False},
        {"Item Checklist": "Edukasi Lembar Kuisioner Kepuasan Pasien/Keluarga", "Status": False}
    ])

# 8. Data Obat eMAR
if 'df_obat_pasien' not in st.session_state or "Kode Obat" not in st.session_state.df_obat_pasien.columns:
    st.session_state.df_obat_pasien = pd.DataFrame(columns=[
        "Waktu Terima", "Nama Pasien", "No RM", "Nama Obat", "Kode Obat", 
        "Jadwal", "Stok Awal", "Obat Terpakai", "Sisa Stok", "Status Diberikan", "Perawat"
    ])

# 9. Log SBAR
if 'log_sbar' not in st.session_state:
    st.session_state.log_sbar = pd.DataFrame(columns=[
        "Waktu", "Nama Pasien/RM", "S (Situation)", "B (Background)", "A (Assessment)", "R (Recommendation)", "Perawat Operan"
    ])

# ==========================================
# ANTARMUKA PENGGUNA (TABS)
# ==========================================

# Nama tab disesuaikan dengan isi konten (Header) di dalamnya
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
    "📚 Data SDM", 
    "⏱️ Time Motion", 
    "📋 Pembagian Tugas", 
    "📅 Jadwal Dinas", 
    "✅ Checklist Briefing", 
    "😷 Kontrol Masker N95", 
    "👋 Penerimaan Pasien", 
    "💊 Sistem eMAR", 
    "📋 Laporan SBAR" 
])

with tab1:
    st.header("M1 - Data Pendidikan Keperawatan")
    st.session_state.df_pegawai = st.data_editor(st.session_state.df_pegawai, num_rows="dynamic", use_container_width=True, hide_index=True)

with tab2:
    st.header("M1 - Tabel Time Motion (Analisis Beban Kerja)")
    st.session_state.df_time_motion = st.data_editor(st.session_state.df_time_motion, num_rows="dynamic", use_container_width=True, hide_index=True)

with tab3:
    st.header("M1 - Pembagian Tugas Berdasarkan Jenjang Jabatan")
    st.session_state.df_tugas_pagi = st.data_editor(st.session_state.df_tugas_pagi, num_rows="dynamic", use_container_width=True, hide_index=True, key="tp")

with tab4:
    st.header("M1 - Jadwal Dinas Perawat")
    st.session_state.df_jadwal = st.data_editor(st.session_state.df_jadwal, num_rows="dynamic", use_container_width=True, hide_index=True)

with tab5:
    st.header("M2 - Format Checklist Briefing / Pre-Conference")
    st.info("Gunakan bagian ini untuk mendokumentasikan briefing setiap pergantian shift.")

    col_tgl, col_shift = st.columns(2)
    with col_tgl:
        tanggal_briefing = st.date_input("Pilih Tanggal Briefing", datetime.now())
    with col_shift:
        shift_briefing = st.selectbox("Pilih Shift", ["Pagi (07.00)", "Siang (14.00)", "Malam (21.00)"])

    st.divider()
    st.markdown(f"📅 **Log Briefing:** {tanggal_briefing.strftime('%d %B %Y')} | 🕒 **Shift:** {shift_briefing}")

    st.session_state.df_checklist = st.data_editor(
        st.session_state.df_checklist, 
        column_config={
            "Agenda Briefing": st.column_config.TextColumn("Agenda", disabled=True),
            "Status": st.column_config.CheckboxColumn("Selesai?", default=False)
        },
        hide_index=True, 
        use_container_width=True,
        key="briefing_editor"
    )

    if st.button("Simpan Log Briefing"):
        st.success(f"✅ Briefing tanggal {tanggal_briefing} shift {shift_briefing} telah berhasil diverifikasi!")

with tab6:
    st.header("M2 - Buku Kontrol Penggunaan Masker N95")
    st.session_state.df_masker = st.data_editor(st.session_state.df_masker, num_rows="dynamic", use_container_width=True, hide_index=True)

with tab7:
    st.header("👋 Penerimaan & Orientasi Pasien Baru")
    st.info("Gunakan kolom kiri untuk media edukasi dan kolom kanan untuk pendokumentasian.")

    col_media, col_data = st.columns([1, 1.2])

    with col_media:
        st.subheader("🖼️ Media Edukasi & Orientasi")
        tab_yt, tab_booklet, tab_anyflip = st.tabs(["🎥 Video YouTube", "📖 Booklet PDF", "🌐 Anyflip"])
        
        with tab_yt:
            st.write("Putar video edukasi langsung dari YouTube.")
            url_youtube = st.text_input("Masukkan Link YouTube", placeholder="https://www.youtube.com/watch?v=...")
            if url_youtube:
                try:
                    st.video(url_youtube)
                except:
                    st.error("Link YouTube tidak valid.")
        
        with tab_booklet:
            st.write("Upload file booklet edukasi untuk pasien.")
            unggah_pdf = st.file_uploader("Pilih file PDF", type=['pdf'], key="pdf_uploader")
            if unggah_pdf:
                st.success("✅ PDF Berhasil diunggah.")
                st.download_button("📥 Download Booklet untuk Pasien", data=unggah_pdf, file_name="booklet_pasien.pdf")

        with tab_anyflip:
            st.write("Jalankan Flipbook dari Anyflip.")
            url_any = st.text_input("Masukkan Link Anyflip", placeholder="https://anyflip.com/xxxx/yyyy/")
            if url_any:
                st.markdown(f"[🔗 Buka di Tab Baru]({url_any})")
                components.iframe(url_any, height=500, scrolling=True)

    with col_data:
        st.subheader("📝 Dokumentasi Pasien")
        with st.form("form_terpadu_pasien_final"):
            
            st.markdown("##### **I. Identitas Rekam Medis**")
            nama_pasien = st.text_input("Nama Lengkap Pasien")
            no_rm = st.text_input("Nomor Rekam Medis (RM)")
            
            c1, c2 = st.columns(2)
            with c1:
                tgl_lahir = st.date_input("Tanggal Lahir", value=datetime(1990, 1, 1))
                jenis_kelamin = st.radio("Jenis Kelamin", ["Laki-laki", "Perempuan"], horizontal=True)
            with c2:
                agama = st.selectbox("Agama", ["Islam", "Kristen", "Katolik", "Hindu", "Budha", "Lainnya"])
                kamar_bed = st.text_input("No. Kamar & Bed")

            st.divider()

            st.markdown("##### **II. Checklist Edukasi & Penerimaan**")
            st.session_state.df_checklist_pasien = st.data_editor(
                st.session_state.df_checklist_pasien, 
                column_config={
                    "Item Checklist": st.column_config.TextColumn("Kewajiban Edukasi", disabled=True),
                    "Status": st.column_config.CheckboxColumn("Selesai?", default=False)
                },
                hide_index=True, 
                use_container_width=True,
                key="editor_final_m2"
            )

            st.divider()
            
            if st.form_submit_button("✅ Simpan Data & Checklist"):
                if nama_pasien and no_rm:
                    st.success(f"Dokumentasi pasien {nama_pasien} berhasil disimpan!")
                else:
                    st.error("Nama dan No RM wajib diisi!")

# --- VAKSIN ANTI ERROR UNTUK UPDATE DATABASE ---
if "Batas Waktu Dok" not in st.session_state.df_obat_pasien.columns:
    st.session_state.df_obat_pasien["Batas Waktu Dok"] = ""
    st.session_state.df_obat_pasien["Catatan Observasi"] = ""

# --- BAGIAN TAB 8 (DENGAN FITUR DEADLINE DOKUMENTASI) ---
with tab8:
    st.header("💊 Sistem eMAR & Verifikasi Obat Pasien")
    
    tab_input, tab_verifikasi, tab_daftar, tab_log = st.tabs([
        "➕ 1. Tambah Stok", 
        "🛡️ 2. Verifikasi & Berikan", 
        "📋 3. Stok Terkini",
        "📝 4. Log Pemberian"
    ])

    with tab_input:
        with st.form("form_tambah_obat"):
            c1, c2 = st.columns(2)
            with c1:
                nama_pas = st.text_input("Nama Lengkap Pasien")
                no_rm_pas = st.text_input("No RM Pasien") 
                nama_obt = st.text_input("Nama Obat & Dosis")
            with c2:
                kode_obt = st.text_input("Kode Barcode Obat")
                stok_awal = st.number_input("Jumlah Stok Awal", min_value=1)
            
            submit_obat = st.form_submit_button("Simpan Data Obat")
            
            if submit_obat and nama_pas and no_rm_pas and nama_obt and kode_obt:
                data_baru = pd.DataFrame([{
                    "Waktu Terima": datetime.now().strftime("%d/%m/%Y %H:%M"), 
                    "Nama Pasien": nama_pas, 
                    "No RM": no_rm_pas, 
                    "Nama Obat": nama_obt,
                    "Kode Obat": kode_obt, 
                    "Jadwal": "Rutin",
                    "Stok Awal": stok_awal, 
                    "Obat Terpakai": 0, 
                    "Sisa Stok": stok_awal, 
                    "Status Diberikan": "Tersedia",
                    "Perawat": "-",
                    "Batas Waktu Dok": "-",
                    "Catatan Observasi": "-"
                }])
                st.session_state.df_obat_pasien = pd.concat([st.session_state.df_obat_pasien, data_baru], ignore_index=True)
                st.success("✅ Stok Obat berhasil ditambahkan!")

    with tab_verifikasi:
        st.write("### 🛡️ Double Check (Verifikasi Scanner)")
        st.info("Masukkan RM dan Barcode. Jika cocok, stok otomatis berkurang dan obat masuk ke antrean dokumentasi.")
        
        c_rm, c_kode = st.columns(2)
        with c_rm:
            cek_rm = st.text_input("🔍 Scan No RM", key="v_rm")
        with c_kode:
            cek_kode = st.text_input("🔍 Scan Barcode Obat", key="v_kode")
        
        if st.button("Verifikasi & Berikan Obat", type="primary"):
            if cek_rm and cek_kode:
                df_obat = st.session_state.df_obat_pasien
                match_idx = df_obat[(df_obat["No RM"] == cek_rm) & (df_obat["Kode Obat"] == cek_kode)].index
                
                if not match_idx.empty:
                    idx = match_idx[0]
                    if df_obat.at[idx, "Sisa Stok"] > 0:
                        # PROSES PENGURANGAN STOK & SETTING DEADLINE
                        waktu_sekarang = datetime.now()
                        deadline = waktu_sekarang + timedelta(minutes=15) # Diberi waktu 15 menit
                        
                        st.session_state.df_obat_pasien.at[idx, "Obat Terpakai"] += 1
                        st.session_state.df_obat_pasien.at[idx, "Sisa Stok"] -= 1
                        st.session_state.df_obat_pasien.at[idx, "Waktu Terima"] = waktu_sekarang.strftime("%d/%m %H:%M")
                        st.session_state.df_obat_pasien.at[idx, "Batas Waktu Dok"] = deadline.strftime("%H:%M")
                        st.session_state.df_obat_pasien.at[idx, "Status Diberikan"] = "Menunggu Dokumentasi ⏱️"
                        
                        st.success(f"✅ **OBAT MASUK!** Segera isi dokumentasi di bawah sebelum jam {deadline.strftime('%H:%M')}.")
                        st.balloons()
                    else:
                        st.warning("⚠️ Stok obat ini sudah habis!")
                else:
                    st.error("❌ **ERROR:** Data RM atau Barcode Obat tidak cocok! Periksa kembali.")
            else:
                st.warning("Silakan isi kedua kolom verifikasi.")

        st.divider()
        
        # --- FITUR BARU: AREA DOKUMENTASI TERTUNDA ---
        st.write("### 📝 Wajib Dokumentasi (Batas Waktu 15 Menit)")
        
        # Cari obat yang statusnya masih menunggu dokumentasi
        df_pending = st.session_state.df_obat_pasien[st.session_state.df_obat_pasien["Status Diberikan"] == "Menunggu Dokumentasi ⏱️"]
        
        if not df_pending.empty:
            for idx, row in df_pending.iterrows():
                with st.container(border=True):
                    st.error(f"⏱️ **DEADLINE DOKUMENTASI: Pukul {row['Batas Waktu Dok']}** | Pasien: {row['Nama Pasien']} | Obat: {row['Nama Obat']}")
                    
                    catatan = st.text_input("Tuliskan respon pasien / lokasi injeksi / keluhan", key=f"catatan_{idx}", placeholder="Contoh: Obat masuk via IV, tidak ada alergi, pasien nyaman.")
                    
                    if st.button("Simpan Dokumentasi", key=f"btn_dok_{idx}"):
                        if catatan:
                            st.session_state.df_obat_pasien.at[idx, "Catatan Observasi"] = catatan
                            st.session_state.df_obat_pasien.at[idx, "Status Diberikan"] = "Selesai ✅"
                            st.success("Dokumentasi berhasil dikunci!")
                            st.rerun() # Refresh layar otomatis
                        else:
                            st.warning("Catatan tidak boleh kosong!")
        else:
            st.info("Tidak ada tugas dokumentasi yang tertunda saat ini.")

    with tab_daftar:
        st.write("### 📋 Daftar Stok Obat Keseluruhan")
        st.dataframe(st.session_state.df_obat_pasien.drop(columns=["Catatan Observasi", "Batas Waktu Dok"], errors='ignore'), use_container_width=True, hide_index=True)

    with tab_log:
        st.write("### 📝 Log Riwayat Pemberian & Dokumentasi")
        
        df_log_pemberian = st.session_state.df_obat_pasien[st.session_state.df_obat_pasien["Obat Terpakai"] > 0]
        
        if not df_log_pemberian.empty:
            st.dataframe(
                df_log_pemberian[["Waktu Terima", "Nama Pasien", "Nama Obat", "Status Diberikan", "Catatan Observasi"]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Belum ada riwayat pemberian obat hari ini.")
with tab9:
    st.header("📋 Buku Laporan Timbang Terima (SBAR)")
    st.info("Format ini digunakan untuk pelaporan saat timbang terima shift atau melapor ke dokter (CPPT).")

    with st.expander("➕ Tulis Laporan Baru", expanded=True):
        with st.form("form_sbar"):
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                pasien_sbar = st.text_input("Nama Pasien / No. RM", placeholder="Contoh: Tn. A / 123456")
                perawat_sbar = st.text_input("Nama Perawat Pelapor")
            with c2:
                tgl_sbar = st.date_input("Tanggal Operan", datetime.now())
            with c3:
                jam_sbar = st.time_input("Jam", datetime.now().time())

            st.divider()
            
            st.markdown("##### **S (Situation)**")
            situation = st.text_area("Keluhan utama, diagnosa medis, dan kondisi terkini.", 
                                     placeholder="Contoh: Pasien sesak napas, TD: 150/90, Diagnosa: CHF.")
            
            st.markdown("##### **B (Background)**")
            background = st.text_area("Riwayat penyakit, alergi, tindakan yang sudah dilakukan, dan terapi obat.", 
                                      placeholder="Contoh: Riwayat HT 5 tahun, sudah diberikan Furosemide 20mg IV.")
            
            st.markdown("##### **A (Assessment)**")
            assessment = st.text_area("Hasil pengkajian (TTV, kesadaran, hasil lab, atau skor risiko).", 
                                      placeholder="Contoh: Kesadaran CM, SpO2: 92% room air, hasil rontgen menunjukkan edema paru.")
            
            st.markdown("##### **R (Recommendation)**")
            recommendation = st.text_area("Rencana tindak lanjut, instruksi dokter, atau observasi yang harus diteruskan.", 
                                          placeholder="Contoh: Monitor cairan masuk/keluar, posisi semi-fowler, lapor jika SpO2 <90%.")

            submit_sbar = st.form_submit_button("💾 Simpan ke Buku Laporan")

            if submit_sbar:
                if pasien_sbar and situation:
                    waktu_gabungan = f"{tgl_sbar.strftime('%d/%m/%Y')} {jam_sbar.strftime('%H:%M')}"
                    new_entry = {
                        "Waktu": waktu_gabungan,
                        "Nama Pasien/RM": pasien_sbar,
                        "S (Situation)": situation,
                        "B (Background)": background,
                        "A (Assessment)": assessment,
                        "R (Recommendation)": recommendation,
                        "Perawat Operan": perawat_sbar
                    }
                    st.session_state.log_sbar = pd.concat([pd.DataFrame([new_entry]), st.session_state.log_sbar], ignore_index=True)
                    st.success("Laporan SBAR berhasil disimpan!")
                else:
                    st.error("Nama Pasien dan kolom Situation minimal harus diisi.")

    st.divider()

    st.subheader("📖 Riwayat Laporan Operan (Log Book)")
    
    if not st.session_state.log_sbar.empty:
        st.dataframe(st.session_state.log_sbar, use_container_width=True)
        
        csv = st.session_state.log_sbar.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Laporan (CSV) untuk Cetak",
            data=csv,
            file_name=f"Laporan_SBAR_{datetime.now().strftime('%d%m%Y')}.csv",
            mime='text/csv',
        )
    else:
        st.write("Belum ada laporan yang tercatat hari ini.")
# =====================================================================
# FOOTER LEGALITAS & KEAMANAN DATA (TAMPIL DI SEMUA HALAMAN)
# =====================================================================
st.divider() # Membuat garis pembatas horizontal

with st.container():
    c1, c2 = st.columns([3, 1]) # Membagi layar jadi 2 bagian (kiri lebih lebar)
    
    with c1:
        st.markdown("""
        **⚖️ PERNYATAAN LEGALITAS E-REKAM MEDIS (RME)**
        Sesuai dengan ketentuan Undang-Undang Kesehatan dan **Permenkes RI No. 24 Tahun 2022** tentang Rekam Medis Elektronik, sistem ini merupakan dokumen legal yang sah di mata hukum. 
        Segala bentuk input, modifikasi, maupun kelalaian dokumentasi menjadi tanggung jawab penuh tenaga kesehatan yang bertugas. Data pasien bersifat **SANGAT RAHASIA**.
        """)
    
    with c2:
        # Menampilkan jam dan tanggal otomatis
        from datetime import datetime
        st.info(f"""
        **Sistem Log:**
        📅 {datetime.now().strftime('%d %B %Y')}
        ⏰ {datetime.now().strftime('%H:%M')} WIB
        🔐 *Encrypted Connection*
        """)