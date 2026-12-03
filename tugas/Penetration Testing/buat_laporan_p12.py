"""
Generator Lembar Kerja P12 - Broken Access Control
M. Arifin Ilham | NIM. 6404240008
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ─── PAGE SETUP ────────────────────────────────────────────────────────────────
section = doc.sections[0]
section.page_width  = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin    = Cm(2.5)
section.bottom_margin = Cm(2.5)
section.left_margin   = Cm(3.0)
section.right_margin  = Cm(2.5)

# ─── HELPER FUNCTIONS ──────────────────────────────────────────────────────────
def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        tag = OxmlElement(f'w:{edge}')
        tag.set(qn('w:val'), kwargs.get('val', 'single'))
        tag.set(qn('w:sz'), kwargs.get('sz', '4'))
        tag.set(qn('w:space'), '0')
        tag.set(qn('w:color'), kwargs.get('color', '000000'))
        tcBorders.append(tag)
    tcPr.append(tcBorders)

def set_table_border(table, color='BFBFBF'):
    tbl = table._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    tblBorders = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        tag = OxmlElement(f'w:{edge}')
        tag.set(qn('w:val'), 'single')
        tag.set(qn('w:sz'), '4')
        tag.set(qn('w:space'), '0')
        tag.set(qn('w:color'), color)
        tblBorders.append(tag)
    tblPr.append(tblBorders)

def add_heading(doc, text, level=1, size=14, bold=True, color=None, space_before=12, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*bytes.fromhex(color))
    return p

def add_para(doc, text, size=10, bold=False, italic=False, space_before=2, space_after=2, indent=None, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*bytes.fromhex(color))
    return p

def add_note(doc, text, size=9, color='7F7F7F'):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.left_indent  = Cm(0.3)
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*bytes.fromhex(color))
    return p

def add_blank(doc, n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)

def header_row(table, row_idx, texts, bg='1F4E79', fg='FFFFFF', size=10):
    row = table.rows[row_idx]
    for i, text in enumerate(texts):
        if i >= len(row.cells):
            break
        cell = row.cells[i]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(*bytes.fromhex(fg))

def data_row(table, row_idx, col_idx, text, bold=False, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, bg=None):
    cell = table.rows[row_idx].cells[col_idx]
    cell.text = ''
    if bg:
        set_cell_bg(cell, bg)
    para = cell.paragraphs[0]
    para.alignment = align
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    return cell

def set_col_widths(table, widths_cm):
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            if j < len(widths_cm):
                cell.width = Cm(widths_cm[j])

# ─── HALAMAN JUDUL / HEADER ────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after  = Pt(2)
run = p.add_run('POLITEKNIK NEGERI BENGKALIS')
run.bold = True
run.font.size = Pt(14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after  = Pt(2)
run = p.add_run('LEMBAR KERJA PRAKTIKUM — MODUL P12')
run.bold = True
run.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after  = Pt(8)
run = p.add_run('Broken Access Control: Autentikasi & Manajemen Sesi, Parameter Tampering (IDOR)')
run.bold = True
run.font.size = Pt(12)

# ─── TABEL INFO MAHASISWA ──────────────────────────────────────────────────────
info_table = doc.add_table(rows=5, cols=4)
info_table.style = 'Table Grid'
set_table_border(info_table, '2E75B6')

info_data = [
    ('Nama Mahasiswa', 'M. Arifin Ilham',                    'NIM',        '6404240008'),
    ('Program Studi',  'Sarjana Terapan Keamanan Sistem Informasi', 'Kelas', '5A'),
    ('Mata Kuliah',    'Penetration Testing (KSI251522)',     'Pertemuan',  'Ke-12'),
    ('Dosen',          'Nurmi Hidayasari',                   'Tanggal',    '20 November 2026'),
    ('Target Uji',     'nyamankost.ours.web.id',             'Metode',     'PTES — Vulnerability Analysis'),
]

for r_i, (k1, v1, k2, v2) in enumerate(info_data):
    row = info_table.rows[r_i]
    for c_i, (txt, is_key) in enumerate([(k1,True),(v1,False),(k2,True),(v2,False)]):
        cell = row.cells[c_i]
        cell.text = ''
        para = cell.paragraphs[0]
        run  = para.add_run(txt)
        run.bold = is_key
        run.font.size = Pt(10)
        if is_key:
            set_cell_bg(cell, 'DEEAF1')
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

set_col_widths(info_table, [3.5, 6.5, 2.5, 3.0])
add_blank(doc, 1)

# ─── ATURAN PRAKTIK ────────────────────────────────────────────────────────────
add_heading(doc, 'ATURAN PRAKTIK (Wajib Dibaca)', size=12, color='C00000')

aturan = [
    ('⚠️  Konfirmasi, bukan eksploitasi.', 'Tujuan: membuktikan ada/tidaknya kerentanan, lalu berhenti. Dilarang mengambil alih akun, menarik data pengguna lain, atau mengubah kata sandi akun lain.'),
    ('⚠️  Pakai akun uji sendiri.', 'Seluruh pengujian memakai akun uji yang disiapkan (A & B), bukan akun atau data pengguna nyata.'),
    ('⚠️  Nol perubahan data.', 'Hanya membaca perilaku. Dilarang menyelesaikan transaksi dengan nilai dimanipulasi atau menghapus data.'),
    ('•  Jaringan pribadi, dalam RoE.', 'Hanya domain/endpoint yang diizinkan (UU ITE Pasal 30); gunakan koneksi pribadi, bukan jaringan kampus.'),
    ('•  Temuan serius segera dilaporkan.', 'Bila akun benar-benar dapat diambil alih atau hak akses tertembus, hentikan, catat, dan laporkan ke dosen & tim pengembang.'),
]

for icon_text, body_text in aturan:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after  = Pt(1)
    p.paragraph_format.left_indent  = Cm(0.3)
    r1 = p.add_run(icon_text + ' ')
    r1.bold = True
    r1.font.size = Pt(10)
    r2 = p.add_run(body_text)
    r2.font.size = Pt(10)

add_blank(doc)

# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN A — AUTENTIKASI & MANAJEMEN SESI
# ══════════════════════════════════════════════════════════════════════════════
add_heading(doc, 'BAGIAN A — AUTENTIKASI & MANAJEMEN SESI', size=13, color='1F4E79')
add_para(doc, 'Autentikasi memastikan SIAPA pengguna; manajemen sesi menjaga "tiket masuk" (ID sesi) setelah login. '
              'Kelemahan di sini membuat akun bisa diambil alih.',
         size=10, space_before=0, space_after=6)

# ── A1. Titik Uji ──────────────────────────────────────────────────────────────
add_heading(doc, 'A1. Titik Uji yang Diperiksa', size=11, color='2E75B6')
add_para(doc, 'Lima titik uji utama (semua memakai Akun Uji A):', size=10, space_before=0, space_after=4)

a1_table = doc.add_table(rows=6, cols=4)
a1_table.style = 'Table Grid'
set_table_border(a1_table)
header_row(a1_table, 0, ['No', 'Titik Uji (Fitur)', 'Yang Diperiksa', 'Indikasi jika Rentan'])
a1_data = [
    ('1', 'Form Login',         'Pembatasan percobaan login?',              'Tidak ada lockout / CAPTCHA setelah banyak percobaan salah'),
    ('2', 'Cookie Sesi',        'Atribut HttpOnly, Secure, SameSite',       'Salah satu atau lebih atribut tidak ada'),
    ('3', 'ID Sesi saat Login', 'Berubah sebelum vs sesudah login?',        'ID sesi tetap sama setelah login (Session Fixation)'),
    ('4', 'Logout',             'Sesi dibatalkan di server setelah logout?','Cookie lama masih dapat dipakai setelah logout'),
    ('5', 'Masa Berlaku Sesi',  'Sesi kedaluwarsa setelah idle?',           'Sesi masih valid sangat lama tanpa aktivitas'),
]
for i, (no, fitur, periksa, indikasi) in enumerate(a1_data):
    r = i + 1
    bg = 'F2F2F2' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, fitur, periksa, indikasi]):
        cell = a1_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(a1_table, [1.0, 3.0, 4.0, 7.5])
add_blank(doc)

# ── A2. Konfirmasi Manual ───────────────────────────────────────────────────────
add_heading(doc, 'A2. Konfirmasi Manual (Burp Repeater + DevTools)', size=11, color='2E75B6')
add_para(doc, 'Untuk setiap titik uji, catat hasil konfirmasi manual berikut:', size=10, space_before=0, space_after=4)

a2_table = doc.add_table(rows=7, cols=5)
a2_table.style = 'Table Grid'
set_table_border(a2_table)
header_row(a2_table, 0, ['No', 'Titik Uji (Fitur)', 'Langkah / Payload Uji', 'Respons / Bukti Diamati', 'Kesimpulan'])
a2_data = [
    ('1', 'Atribut Cookie Sesi\n(CWE-614)',
     'F12 → Application → Cookies\nPeriksa kolom: HttpOnly, Secure, SameSite',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('2', 'Session Fixation\n(CWE-384)',
     'Catat ID sesi sebelum login\nLogin Akun A\nBandingkan ID sesi sesudahnya',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('3', 'Pembatalan Sesi\nsaat Logout (CWE-613)',
     'Salin cookie sesi Akun A saat aktif\nLogout\nKirim ulang request terautentikasi\ndi Burp Repeater dengan cookie lama',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('4', 'Masa Berlaku Sesi\n(CWE-613)',
     'Send to Repeater request terautentikasi\nDiamkan 15–30 menit (idle)\nKirim ulang di Repeater',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('5', 'Rate Limiting Login\n(CWE-307)',
     'Lakukan 5–10 percobaan login salah\npada Akun Uji A secara manual\nAmati respons setiap percobaan',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('6', 'Kekuatan Token Sesi\n(Entropi)',
     'Burp Sequencer → Send request login\nStart live capture → Analyze\nBurp Decoder → decode token (Base64/Hex)',
     '',
     '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
]
for i, (no, titik, langkah, bukti, kesimpulan) in enumerate(a2_data):
    r = i + 1
    bg = 'F9F9F9' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, titik, langkah, bukti, kesimpulan]):
        cell = a2_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (0, 4) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(a2_table, [0.8, 2.8, 4.5, 4.5, 2.9])

add_note(doc, '📎  Lampirkan screenshot untuk setiap baris: DevTools Application (uji 1), perbandingan cookie (uji 2), Burp Repeater request+respons (uji 3,4), percobaan login (uji 5), Burp Sequencer/Decoder (uji 6).')
add_blank(doc)

# ── A3. Konfirmasi dengan Tools ─────────────────────────────────────────────────
add_heading(doc, 'A3. Konfirmasi dengan Tools Burp Suite', size=11, color='2E75B6')
add_para(doc, 'Semua dalam mode pemeriksaan — bukan pengambilalihan akun:', size=10, space_before=0, space_after=4)

a3_table = doc.add_table(rows=5, cols=4)
a3_table.style = 'Table Grid'
set_table_border(a3_table)
header_row(a3_table, 0, ['No', 'Tool Burp', 'Tujuan & Langkah', 'Hasil / Output'])
a3_data = [
    ('1', 'Burp Comparer',   'Bandingkan respons sesi aktif vs pasca-logout\n'
                              '→ Send respons sesi aktif ke Comparer\n'
                              '→ Send respons pasca-logout ke Comparer\n'
                              '→ Pilih Words / Bytes → amati perbedaan', ''),
    ('2', 'Burp Sequencer',  'Analisis keacakan (entropi) token sesi\n'
                              '→ Send request login (Set-Cookie) ke Sequencer\n'
                              '→ Start live capture → tunggu 100+ token\n'
                              '→ Analyze now → catat estimasi entropi', ''),
    ('3', 'Burp Decoder',    'Periksa apakah token sekadar encoding dari data tertebak\n'
                              '→ Tempel nilai cookie sesi ke Decoder\n'
                              '→ Decode as: Base64, URL, Hex\n'
                              '→ Catat apakah hasil decode bermakna', ''),
    ('4', 'Browser DevTools','Periksa atribut cookie & header Set-Cookie\n'
                              '→ F12 → Application → Cookies\n'
                              '→ F12 → Network → login ulang → lihat Set-Cookie', ''),
]
for i, (no, tool, langkah, hasil) in enumerate(a3_data):
    r = i + 1
    bg = 'F2F2F2' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, tool, langkah, hasil]):
        cell = a3_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(a3_table, [0.7, 2.5, 7.0, 5.3])
add_note(doc, '📎  Lampirkan screenshot/output untuk setiap baris di atas.')
add_blank(doc)

# ── A5. Lembar Dokumentasi ────────────────────────────────────────────────────
add_heading(doc, 'A5. Lembar Dokumentasi — Autentikasi & Manajemen Sesi (Rekapitulasi)', size=11, color='2E75B6')
add_para(doc, 'Rekap seluruh temuan Bagian A:', size=10, space_before=0, space_after=4)

a5_table = doc.add_table(rows=8, cols=5)
a5_table.style = 'Table Grid'
set_table_border(a5_table)
header_row(a5_table, 0, ['No', 'Titik Uji (Fitur)', 'Metode\n(Manual/Tool)', 'Yang Diamati / Bukti', 'Indikasi / Kesimpulan'])
a5_items = [
    ('1', 'Atribut Cookie Sesi',       '[ ] Manual\n[ ] Tool'),
    ('2', 'Session Fixation',           '[ ] Manual\n[ ] Tool'),
    ('3', 'Pembatalan Sesi (Logout)',   '[ ] Manual\n[ ] Tool'),
    ('4', 'Masa Berlaku Sesi',          '[ ] Manual\n[ ] Tool'),
    ('5', 'Rate Limiting Login',        '[ ] Manual\n[ ] Tool'),
    ('6', 'Kekuatan Token (Entropi)',   '[ ] Manual\n[ ] Tool'),
    ('7', '(Tambahan / N/A)',           '[ ] Manual\n[ ] Tool'),
]
for i, (no, titik, metode) in enumerate(a5_items):
    r = i + 1
    bg = 'F9F9F9' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, titik, metode, '', '[ ] Rentan\n[ ] Aman\n[ ] N/A']):
        cell = a5_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (0, 2, 4) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(a5_table, [0.7, 3.0, 2.5, 6.0, 3.3])
add_note(doc, '📌  Jika uji tidak dapat dilakukan karena sifat target, isi kolom kesimpulan dengan "N/A — [alasan teknis]" dan lampirkan artefak pendukung.')
add_blank(doc)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE BREAK sebelum Bagian B
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN B — PARAMETER TAMPERING (IDOR)
# ══════════════════════════════════════════════════════════════════════════════
add_heading(doc, 'BAGIAN B — PARAMETER TAMPERING (TERMASUK IDOR)', size=13, color='1F4E79')
add_para(doc, 'Parameter tampering: aplikasi memercayai nilai dari klien yang seharusnya divalidasi di server. '
              'Referensi: CWE-472 & CWE-639; OWASP Top 10:2021 A01.',
         size=10, space_before=0, space_after=6)

# ── B1. Titik Uji ──────────────────────────────────────────────────────────────
add_heading(doc, 'B1. Titik Uji yang Ditemukan', size=11, color='2E75B6')
add_para(doc, 'Tangkap request di Burp HTTP History, perhatikan parameter yang nilainya mestinya ditetapkan server:', size=10, space_before=0, space_after=4)

b1_table = doc.add_table(rows=7, cols=5)
b1_table.style = 'Table Grid'
set_table_border(b1_table)
header_row(b1_table, 0, ['No', 'Jenis', 'URL / Endpoint', 'Parameter (Contoh)', 'Lokasi Parameter'])
b1_data = [
    ('1', 'IDOR\n(Referensi Objek)',   '', 'id, user_id, order_id,\nno, doc_id',
                                            '[ ] URL  [ ] POST\n[ ] JSON  [ ] Cookie'),
    ('2', 'Nilai Bisnis',              '', 'price, amount, qty,\ndiscount, total',
                                            '[ ] URL  [ ] POST\n[ ] JSON  [ ] Cookie'),
    ('3', 'Kontrol Akses / Peran',    '', 'role, isAdmin, status,\nlevel, type',
                                            '[ ] URL  [ ] POST\n[ ] JSON  [ ] Cookie'),
    ('4', 'Hidden Field / Cookie',    '', 'Field tersembunyi\ndi form atau cookie',
                                            '[ ] URL  [ ] POST\n[ ] JSON  [ ] Cookie'),
    ('5', 'Forced Browsing\n(Endpoint Admin)', 'nyamankost.ours.web.id/admin\nnyamankost.ours.web.id/manage', 'Path URL langsung',
                                            '[ ] URL  [ ] Path'),
    ('6', '(Tambahan)',               '', '',
                                            '[ ] URL  [ ] POST\n[ ] JSON  [ ] Cookie'),
]
for i, row_data in enumerate(b1_data):
    r = i + 1
    bg = 'F2F2F2' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate(row_data):
        cell = b1_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(b1_table, [0.7, 2.8, 4.0, 3.5, 4.5])
add_blank(doc)

# ── B2. Konfirmasi Manual ────────────────────────────────────────────────────
add_heading(doc, 'B2. Konfirmasi Manual (Burp Repeater)', size=11, color='2E75B6')
add_para(doc, 'Di Burp Repeater, ubah SATU parameter, lalu amati apakah server menerima/menuruti nilai yang dimanipulasi:', size=10, space_before=0, space_after=4)

b2_table = doc.add_table(rows=6, cols=5)
b2_table.style = 'Table Grid'
set_table_border(b2_table)
header_row(b2_table, 0, ['No', 'Jenis Uji', 'Parameter & Lokasi', 'Nilai Asli → Nilai Uji', 'Respons Server / Kesimpulan'])
b2_data = [
    ('1', 'IDOR\n(Akun A akses\nobjek Akun B)',
     'Akun A login di browser utama\nAkun B login di incognito\nGanti id=milikA → id=milikB\ndi Burp Repeater (sesi Akun A)',
     'id=___ → id=___', '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('2', 'Nilai Bisnis\n(Price / Amount)',
     'Tangkap request transaksi/booking\nUbah nilai harga/jumlah:\nprice / amount / discount',
     'price=___ → price=___', '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('3', 'Kontrol Akses\n(Role / isAdmin)',
     'Cari parameter role/isAdmin\ndi request terautentikasi\nUbah nilainya di Repeater',
     'role=user → role=admin', '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('4', 'Forced Browsing\n(Endpoint Admin)',
     'Login sebagai Akun A (user biasa)\nAkses langsung URL admin:\n/admin, /admin/dashboard, /manage',
     'GET /admin HTTP/1.1', '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
    ('5', '(Tambahan)',
     '', '', '[ ] Rentan\n[ ] Aman\n[ ] N/A'),
]
for i, (no, jenis, langkah, nilai, kesimpulan) in enumerate(b2_data):
    r = i + 1
    bg = 'F9F9F9' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, jenis, langkah, nilai, kesimpulan]):
        cell = b2_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (0, 4) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(b2_table, [0.7, 2.5, 4.5, 3.5, 4.3])

add_note(doc, '📎  Lampirkan screenshot Burp Repeater (request+respons) untuk setiap baris. IDOR: wajib tunjukkan perubahan id dan data yang muncul.')
add_blank(doc)

# ── B3. Konfirmasi dengan Tools ─────────────────────────────────────────────
add_heading(doc, 'B3. Konfirmasi dengan Tools (Burp Intruder, Param Miner, Arjun, ffuf)', size=11, color='2E75B6')
add_para(doc, 'Semua dijalankan dalam mode deteksi — bukan enumerasi massal:', size=10, space_before=0, space_after=4)

b3_table = doc.add_table(rows=5, cols=4)
b3_table.style = 'Table Grid'
set_table_border(b3_table)
header_row(b3_table, 0, ['No', 'Tool', 'Perintah / Langkah yang Dijalankan', 'Output / Hasil Diamati'])
b3_data = [
    ('1', 'Burp Intruder\n(Pemetaan id terbatas)',
     'Send request ke Intruder\nTandai posisi: id=§X§\nPayload: Numbers, 10 nilai kecil\nRate: set delay 500ms\nStart → urutkan berdasarkan Length/Status',
     '[ ] Ditemukan pola\n[ ] Tidak ada pola\n[ ] N/A'),
    ('2', 'Param Miner\n(Ekstensi Burp)',
     'Burp → Extender → BApp Store → install Param Miner\nKlik kanan request → Extensions\n→ Param Miner → Guess parameters',
     '[ ] Ditemukan parameter\n[ ] Tidak ada\n[ ] N/A'),
    ('3', 'Arjun (CLI)',
     'arjun -u "https://nyamankost.ours.web.id/endpoint" -m GET\narjun -u "https://nyamankost.ours.web.id/login" -m POST',
     '[ ] Ditemukan parameter\n[ ] Tidak ada\n[ ] N/A'),
    ('4', 'ffuf\n(Pemetaan objek)',
     'Catat ukuran respons "ditolak" via Repeater (-fs)\nffuf -u "https://nyamankost.ours.web.id/endpoint?id=FUZZ"\n     -w ids-kecil.txt -mc 200 -fs [ukuran] -t 10 -p 0.3\nBerhenti setelah pola terbukti',
     '[ ] Ditemukan pola\n[ ] Tidak ada\n[ ] N/A'),
]
for i, (no, tool, langkah, output) in enumerate(b3_data):
    r = i + 1
    bg = 'F2F2F2' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([no, tool, langkah, output]):
        cell = b3_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(b3_table, [0.7, 2.5, 8.0, 4.3])
add_note(doc, '📎  Lampirkan screenshot / copy output terminal untuk setiap tool yang dijalankan.')
add_blank(doc)

# ── B5. Lembar Dokumentasi IDOR ────────────────────────────────────────────────
add_heading(doc, 'B5. Lembar Dokumentasi — Parameter Tampering / IDOR (Rekapitulasi)', size=11, color='2E75B6')
add_para(doc, 'Rekap seluruh temuan Bagian B:', size=10, space_before=0, space_after=4)

b5_table = doc.add_table(rows=7, cols=5)
b5_table.style = 'Table Grid'
set_table_border(b5_table)
header_row(b5_table, 0, ['No', 'Titik Uji\n(Parameter & Lokasi)', 'Jenis\n(IDOR/Nilai/Peran)', 'Nilai Asli → Uji\n& Respons Server', 'Kesimpulan'])
b5_items = ['1','2','3','4','5','6']
for i, no in enumerate(b5_items):
    r = i + 1
    bg = 'F9F9F9' if i % 2 == 0 else 'FFFFFF'
    jenis_opt = '[ ] IDOR\n[ ] Nilai Bisnis\n[ ] Peran/Akses\n[ ] Hidden Field'
    kesimpulan_opt = '[ ] Rentan\n[ ] Aman\n[ ] N/A'
    for c, txt in enumerate([no, '', jenis_opt, '', kesimpulan_opt]):
        cell = b5_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (0, 2, 4) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(b5_table, [0.7, 3.0, 2.8, 5.5, 3.5])
add_note(doc, '📌  Jika tidak dapat diuji (mis. aplikasi hanya 1 peran/pengguna), isi "N/A — [alasan]" + lampirkan artefak (screenshot halaman manajemen peran/user).')
add_blank(doc)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE BREAK sebelum Pertanyaan
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# PERTANYAAN EVALUASI
# ══════════════════════════════════════════════════════════════════════════════
add_heading(doc, 'PERTANYAAN EVALUASI', size=13, color='1F4E79')
add_para(doc, 'Dijawab individual setelah seluruh praktik selesai, mencakup Bagian A dan Bagian B.', size=10, space_before=0, space_after=8)

pertanyaan = [
    ('1.', 'Jelaskan perbedaan autentikasi dan otorisasi, serta sebutkan kategori OWASP Top 10:2021 yang sesuai untuk masing-masing.'),
    ('2.', 'Sebutkan tiga atribut keamanan cookie sesi (HttpOnly, Secure, SameSite) dan jelaskan fungsi masing-masing dalam mencegah penyalahgunaan sesi.'),
    ('3.', 'Apa itu session fixation, dan bagaimana langkah mengonfirmasinya memakai akun uji sendiri tanpa mengambil alih akun orang lain?'),
    ('4.', 'Mengapa sesi yang tidak dibatalkan saat logout berbahaya? Tool Burp apa yang dipakai untuk membuktikannya, dan bagaimana langkahnya?'),
    ('5.', 'Jelaskan IDOR dan beri dua contoh parameter khasnya. Bagaimana cara mengonfirmasi IDOR dengan dua akun uji tanpa melanggar UU PDP No. 27/2022?'),
    ('6.', 'Prinsip keamanan apa yang dilanggar pada parameter tampering (kepercayaan sisi klien vs validasi sisi server)? Beri satu contoh nilai parameter yang rawan.'),
    ('7.', 'Mengapa penggunaan Burp Intruder dan ffuf pada target nyata harus dibatasi? Sebutkan risiko teknis dan risiko hukum bila dilakukan secara massal.'),
    ('8.', 'Petakan masing-masing temuan (kelemahan autentikasi/sesi, IDOR, dan parameter tampering) ke CWE dan kategori OWASP Top 10:2021 yang sesuai.'),
]

LINES = '\n' + ('_' * 110 + '\n') * 4

for nomor, teks in pertanyaan:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(1)
    r1 = p.add_run(nomor + '  ')
    r1.bold = True
    r1.font.size = Pt(10)
    r2 = p.add_run(teks)
    r2.font.size = Pt(10)

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after  = Pt(4)
    p2.paragraph_format.left_indent  = Cm(0.5)
    run = p2.add_run('Jawaban:\n' + ('_' * 108 + '\n') * 5)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)

add_blank(doc)

# ══════════════════════════════════════════════════════════════════════════════
# KESIMPULAN AKHIR
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()
add_heading(doc, 'KESIMPULAN AKHIR', size=13, color='1F4E79')

kes_table = doc.add_table(rows=4, cols=4)
kes_table.style = 'Table Grid'
set_table_border(kes_table)
header_row(kes_table, 0, ['Jenis Kerentanan', 'Jumlah Titik Rentan', 'Jumlah Titik Tidak Rentan / N/A', 'Status Keseluruhan'])
kes_data = [
    ('Kelemahan Autentikasi & Manajemen Sesi', '', '', '[ ] Ditemukan\n[ ] Tidak Ditemukan'),
    ('Parameter Tampering / IDOR',              '', '', '[ ] Ditemukan\n[ ] Tidak Ditemukan'),
    ('Forced Browsing / Broken Access Control', '', '', '[ ] Ditemukan\n[ ] Tidak Ditemukan'),
]
for i, (jenis, rentan, aman, status) in enumerate(kes_data):
    r = i + 1
    bg = 'F2F2F2' if i % 2 == 0 else 'FFFFFF'
    for c, txt in enumerate([jenis, rentan, aman, status]):
        cell = kes_table.rows[r].cells[c]
        cell.text = ''
        set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (1, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(txt)
        run.font.size = Pt(9)
set_col_widths(kes_table, [5.0, 3.0, 4.0, 3.5])
add_blank(doc)

add_heading(doc, 'Catatan Tambahan / Observasi:', size=11, bold=True)
for _ in range(6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after  = Pt(1)
    run = p.add_run('_' * 110)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)

add_blank(doc, 2)

# ── TANDA TANGAN ──────────────────────────────────────────────────────────────
p_ttd = doc.add_paragraph()
p_ttd.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_ttd.paragraph_format.space_before = Pt(10)
run = p_ttd.add_run('Bengkalis, 20 November 2026')
run.font.size = Pt(10)

p_ttd2 = doc.add_paragraph()
p_ttd2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run2 = p_ttd2.add_run('Mahasiswa,')
run2.font.size = Pt(10)

for _ in range(4):
    p_sp = doc.add_paragraph()
    p_sp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sp.add_run('').font.size = Pt(10)

p_nama = doc.add_paragraph()
p_nama.alignment = WD_ALIGN_PARAGRAPH.RIGHT
rn = p_nama.add_run('M. Arifin Ilham')
rn.bold = True
rn.font.size = Pt(10)

p_nim = doc.add_paragraph()
p_nim.alignment = WD_ALIGN_PARAGRAPH.RIGHT
rnim = p_nim.add_run('NIM. 6404240008')
rnim.font.size = Pt(10)

# ─── SIMPAN ────────────────────────────────────────────────────────────────────
out = 'Lembar_Kerja_P12_Broken_Access_Control_M_Arifin_Ilham.docx'
doc.save(out)
print(f'[OK] File tersimpan: {out}')
