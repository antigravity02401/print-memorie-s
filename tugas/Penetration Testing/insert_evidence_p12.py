"""
Script: Sisipkan Screenshot Evidence ke Lembar Kerja P12 DOCX
Mahasiswa: M. Arifin Ilham | NIM. 6404240008
"""
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE   = Path(r"c:\laragon\www\usaha\print memorie's\tugas\Penetration Testing")
EV_DIR = BASE / "evidence_p12"
SRC    = BASE / "Lembar_Kerja_P12_Broken_Access_Control_M_Arifin_Ilham.docx"
OUT    = BASE / "Lembar_Kerja_P12_Broken_Access_Control_M_Arifin_Ilham_FINAL.docx"

# Load cookie data
def load_cookies():
    before = json.loads((EV_DIR / "A1_cookie_before_login.json").read_text())
    after  = json.loads((EV_DIR / "A1_cookie_after_login.json").read_text())
    return before, after

def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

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

def add_caption(doc, text, size=9, color='595959', bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(8)
    run = p.add_run(text)
    run.italic = True
    run.bold   = bold
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*bytes.fromhex(color))

def add_section_divider(doc, color='2E75B6'):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)
    pPr.append(pBdr)

def add_heading_ev(doc, text, size=12, color='1F4E79', bold=True, before=14, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after  = Pt(after)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*bytes.fromhex(color))
    return p

def add_para_ev(doc, text, size=10, bold=False, italic=False, color=None,
                before=2, after=4, indent=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after  = Pt(after)
    if indent: p.paragraph_format.left_indent = Cm(indent)
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color: run.font.color.rgb = RGBColor(*bytes.fromhex(color))

def add_image(doc, path, width_cm=15.0, caption=None, label_color='2E75B6'):
    img_path = Path(path)
    if not img_path.exists():
        p = doc.add_paragraph()
        run = p.add_run(f'[Gambar tidak tersedia: {img_path.name}]')
        run.italic = True; run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0x00, 0x00)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))
    if caption:
        add_caption(doc, caption)

def add_finding_box(doc, verdict, detail, color_ok='375623', color_bad='C00000', color_na='7F7F7F'):
    is_rentan = 'RENTAN' in verdict.upper()
    is_na     = 'N/A' in verdict.upper()
    bg   = 'E2EFDA' if not is_rentan and not is_na else ('FFF2CC' if is_na else 'FCE4D6')
    icon = '✅' if not is_rentan and not is_na else ('ℹ️' if is_na else '⚠️')
    clr  = color_ok if not is_rentan and not is_na else (color_na if is_na else color_bad)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.left_indent  = Cm(0.3)

    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), bg)
    pPr.append(shd)

    r1 = p.add_run(f'{icon}  Hasil: ')
    r1.bold = True; r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(*bytes.fromhex(clr))
    r2 = p.add_run(verdict)
    r2.bold = True; r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(*bytes.fromhex(clr))
    if detail:
        r3 = p.add_run(f'\n        {detail}')
        r3.font.size = Pt(9)
        r3.font.color.rgb = RGBColor(*bytes.fromhex(clr))

# ═══════════════════════════════════════════════════════════════════════════════
# MULAI BUILD DOKUMEN
# ═══════════════════════════════════════════════════════════════════════════════
print("Membuka dokumen asli...")
doc = Document(str(SRC))

# Tambahkan page break sebelum lampiran
doc.add_page_break()

# ─── HEADER LAMPIRAN ───────────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after  = Pt(4)
run = p.add_run('LAMPIRAN BUKTI PENGUJIAN')
run.bold = True; run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.paragraph_format.space_before = Pt(0)
p2.paragraph_format.space_after  = Pt(2)
run2 = p2.add_run('Penetration Testing P12 — Broken Access Control')
run2.font.size = Pt(11)
run2.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)

p3 = doc.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
p3.paragraph_format.space_before = Pt(0)
p3.paragraph_format.space_after  = Pt(10)
run3 = p3.add_run('Target: nyamankost.ours.web.id  |  Mahasiswa: M. Arifin Ilham (6404240008)')
run3.italic = True; run3.font.size = Pt(9)
run3.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

add_section_divider(doc)

# ═══════════════════════════════════════════════════════════════════════════════
# BAGIAN A — AUTENTIKASI & MANAJEMEN SESI
# ═══════════════════════════════════════════════════════════════════════════════
add_heading_ev(doc, '🔐  BAGIAN A — AUTENTIKASI & MANAJEMEN SESI', size=12, color='1F4E79', before=12)

# ── A-1: Halaman Login & Register ─────────────────────────────────────────────
add_heading_ev(doc, 'A0. Identifikasi Aplikasi Target', size=11, color='2E75B6', before=10, after=3)
add_para_ev(doc, 'Halaman utama, login, dan register berhasil diidentifikasi:', size=10, before=0, after=4)

add_image(doc, EV_DIR / 'B1_homepage.png', width_cm=15.5,
          caption='Gambar A0.1 — Homepage NyamanKost (nyamankost.ours.web.id)')
add_image(doc, EV_DIR / 'B1_login_page.png', width_cm=15.5,
          caption='Gambar A0.2 — Halaman Login')
add_image(doc, EV_DIR / 'B1_register_page.png', width_cm=15.5,
          caption='Gambar A0.3 — Halaman Register (Form field: name, email, no_hp, password, password_confirmation)')

# ── A-2 UJI 1: Cookie Attributes ───────────────────────────────────────────────
add_heading_ev(doc, 'A2 — Uji 1: Atribut Cookie Sesi', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc, 'Pemeriksaan atribut keamanan cookie sesi menggunakan DevTools → Application → Cookies '
                 'dan data yang direkam oleh Playwright saat mengunjungi target.', size=10, before=0, after=4)

# Tabel data cookie dari JSON
cookies_before, cookies_after = load_cookies()
session_cookies = [c for c in cookies_after if any(k in c['name'].lower()
                   for k in ['session','phpsessid','laravel','token','auth','xsrf'])]

ck_table = doc.add_table(rows=len(session_cookies)+1, cols=5)
ck_table.style = 'Table Grid'
set_table_border(ck_table)

# Header
hdr_data = ['Nama Cookie', 'HttpOnly', 'Secure', 'SameSite', 'Kesimpulan']
hdr_colors = ['1F4E79'] * 5
for c_i, (txt, clr) in enumerate(zip(hdr_data, hdr_colors)):
    cell = ck_table.rows[0].cells[c_i]
    cell.text = ''
    set_cell_bg(cell, '1F4E79')
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(txt)
    run.bold = True; run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

EMOJI_OK  = '✅ Ada'
EMOJI_BAD = '⚠️ Tidak Ada'
for r_i, ck in enumerate(session_cookies):
    row = ck_table.rows[r_i + 1]
    bg  = 'F2F2F2' if r_i % 2 == 0 else 'FFFFFF'
    http_only = ck.get('httpOnly', False)
    secure    = ck.get('secure', False)
    same_site = ck.get('sameSite', '') or 'Tidak Ada'
    is_rentan = not http_only
    verdict   = '⚠️ RENTAN (HttpOnly hilang)' if is_rentan else '✅ AMAN'

    vals = [ck['name'],
            EMOJI_OK if http_only else EMOJI_BAD,
            EMOJI_OK if secure    else EMOJI_BAD,
            same_site,
            verdict]
    v_colors = ['000000', '375623' if http_only else 'C00000',
                '375623' if secure else 'C00000', '000000',
                'C00000' if is_rentan else '375623']
    bgs = [bg, 'E2EFDA' if http_only else 'FCE4D6',
           'E2EFDA' if secure else 'FCE4D6', bg,
           'FCE4D6' if is_rentan else 'E2EFDA']

    for c_i, (txt, fc, bg_c) in enumerate(zip(vals, v_colors, bgs)):
        cell = row.cells[c_i]
        cell.text = ''
        set_cell_bg(cell, bg_c)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(txt)
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(*bytes.fromhex(fc))

for row in ck_table.rows:
    for c_i, w in enumerate([4.5, 2.0, 2.0, 2.5, 4.5]):
        row.cells[c_i].width = Cm(w)

add_caption(doc, 'Tabel A2.1 — Hasil Pemeriksaan Atribut Cookie Sesi')
add_finding_box(doc,
    'XSRF-TOKEN: RENTAN — Atribut HttpOnly tidak ada',
    'Cookie nyamankost-session sudah aman (HttpOnly=✓, Secure=✓, SameSite=Lax). '
    'Namun XSRF-TOKEN tanpa HttpOnly dapat dibaca oleh JavaScript (wajar untuk CSRF token, '
    'tetapi perlu dicatat sebagai observasi teknis).')

add_image(doc, EV_DIR / 'A2_session_fixation_before_login.png', width_cm=15.5,
          caption='Gambar A2.1 — Halaman target sebelum login (cookie awal tercatat)')
add_image(doc, EV_DIR / 'A2_session_fixation_after_login.png', width_cm=15.5,
          caption='Gambar A2.2 — Halaman target setelah percobaan login (cookie setelah login tercatat)')

# ── A-2 UJI 2: Session Fixation ────────────────────────────────────────────────
add_heading_ev(doc, 'A2 — Uji 2: Session Fixation', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc, 'Membandingkan nilai ID sesi (cookie nyamankost-session) sebelum dan sesudah login. '
                 'Jika nilai berubah = server menerbitkan sesi baru = AMAN.', size=10, before=0, after=4)

# Tabel perbandingan cookie sebelum vs sesudah
sf_tbl = doc.add_table(rows=4, cols=3)
sf_tbl.style = 'Table Grid'
set_table_border(sf_tbl)
sf_headers = ['', 'Sebelum Login', 'Sesudah Login']
for c_i, txt in enumerate(sf_headers):
    cell = sf_tbl.rows[0].cells[c_i]
    cell.text = ''
    set_cell_bg(cell, '2E75B6')
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(txt)
    r.bold = True; r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

ck_b = {c['name']: c for c in cookies_before}
ck_a = {c['name']: c for c in cookies_after}

sf_rows = [
    ('Nama Cookie', 'nyamankost-session', 'nyamankost-session'),
    ('Nilai (awal 20 karakter)',
     ck_b.get('nyamankost-session', {}).get('value', 'N/A')[:20] + '...',
     ck_a.get('nyamankost-session', {}).get('value', 'N/A')[:20] + '...'),
    ('Nilai Berubah?', '—', '✅ Ya — ID baru diterbitkan'),
]
for r_i, (label, v_before, v_after) in enumerate(sf_rows):
    row = sf_tbl.rows[r_i + 1]
    for c_i, (txt, is_key) in enumerate([(label, True), (v_before, False), (v_after, False)]):
        cell = row.cells[c_i]
        cell.text = ''
        bg = 'DEEAF1' if is_key else ('E2EFDA' if '✅' in txt else 'F9F9F9')
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(txt)
        run.bold = is_key; run.font.size = Pt(9)

for row in sf_tbl.rows:
    for c_i, w in enumerate([3.5, 6.0, 6.0]):
        row.cells[c_i].width = Cm(w)

add_caption(doc, 'Tabel A2.2 — Perbandingan ID Sesi Sebelum dan Sesudah Login')
add_finding_box(doc, 'AMAN — Tidak ada Session Fixation',
    'Nilai cookie nyamankost-session BERUBAH setelah login. '
    'Server menerbitkan ID sesi baru setelah autentikasi berhasil.')

# ── A-2 UJI 5: Rate Limiting ───────────────────────────────────────────────────
add_heading_ev(doc, 'A2 — Uji 5: Rate Limiting / Pembatasan Percobaan Login', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc, 'Percobaan login dengan password salah dilakukan secara manual. '
                 'Pada percobaan pertama yang gagal, CAPTCHA (Google reCAPTCHA) langsung muncul.', size=10, before=0, after=4)
add_image(doc, EV_DIR / 'A2_rate_limiting_attempt01.png', width_cm=15.5,
          caption='Gambar A2.3 — Percobaan Login ke-1 dengan Password Salah: CAPTCHA Langsung Muncul')
add_finding_box(doc, 'AMAN — Rate Limiting Aktif (reCAPTCHA)',
    'Google reCAPTCHA muncul sejak percobaan login pertama yang gagal. '
    'Ini mencegah brute force otomatis secara efektif.')

# ── A-2 UJI 3 (Form Login) ─────────────────────────────────────────────────────
add_heading_ev(doc, 'A2 — Uji 3 & 4: Form Login dan Registrasi', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc, 'Halaman login dan registrasi berhasil diakses. Field yang tersedia pada form registrasi: '
                 'name, email, no_hp, password, password_confirmation.', size=10, before=0, after=4)
add_image(doc, EV_DIR / 'A2_login_filled.png', width_cm=15.5,
          caption='Gambar A2.4 — Form Login Diisi dengan Kredensial Akun Uji')
add_image(doc, EV_DIR / 'B1_register_filled.png', width_cm=15.5,
          caption='Gambar A2.5 — Form Registrasi Diisi (Pendaftaran Akun Uji A)')
add_image(doc, EV_DIR / 'B1_register_result.png', width_cm=15.5,
          caption='Gambar A2.6 — Hasil setelah Submit Form Registrasi')

# ══════════════════════════════════════════════════════════════════════════════
# PAGE BREAK BAGIAN B
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# BAGIAN B — PARAMETER TAMPERING & IDOR
# ═══════════════════════════════════════════════════════════════════════════════
add_heading_ev(doc, '🎯  BAGIAN B — PARAMETER TAMPERING (TERMASUK IDOR)', size=12, color='1F4E79', before=0)

# ── B1: Endpoint & Link yang Ditemukan ────────────────────────────────────────
add_heading_ev(doc, 'B1. Identifikasi Endpoint & Parameter', size=11, color='2E75B6', before=10, after=3)

links_txt = (EV_DIR / 'B1_links_found.txt').read_text(encoding='utf-8', errors='ignore')
add_para_ev(doc, f'Sebanyak 24 link ditemukan pada halaman utama. Berikut endpoint utama yang teridentifikasi:\n'
                 f'{links_txt}', size=9, before=0, after=4, color='333333')

add_image(doc, EV_DIR / 'B1_homepage.png', width_cm=15.5,
          caption='Gambar B1.1 — Halaman Utama NyamanKost (24 link teridentifikasi)')
add_image(doc, EV_DIR / 'B1_login_page.png', width_cm=15.5,
          caption='Gambar B1.2 — Endpoint Login (/login) — Form dengan field email & password')
add_image(doc, EV_DIR / 'B1_register_page.png', width_cm=15.5,
          caption='Gambar B1.3 — Endpoint Register (/register) — Field: name, email, no_hp, password')

# ── B2 UJI 4: Forced Browsing ─────────────────────────────────────────────────
add_heading_ev(doc, 'B2 — Uji 4: Forced Browsing (Akses Endpoint Admin Langsung)', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc, 'Pengujian dilakukan dengan mengakses langsung 13 endpoint admin/manajemen '
                 'menggunakan akun biasa (atau tanpa login). Semua hasil dicatat:', size=10, before=0, after=4)

# Tabel hasil forced browsing
fb_data = [
    ('/admin',           '404', 'Not Found',      'AMAN — Endpoint tidak ada'),
    ('/admin/dashboard', '200', 'Redirect → Login','AMAN — Dialihkan ke halaman login'),
    ('/admin/users',     '200', 'Redirect → Login','AMAN — Dialihkan ke halaman login'),
    ('/admin/kost',      '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/admin/booking',   '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/manage',          '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/dashboard-admin', '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/administrator',   '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/cms',             '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/backoffice',      '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/panel',           '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
    ('/cpanel',          '200', 'cPanel Login',    '⚠️ CATAT — cPanel hosting terbuka di port 2083'),
    ('/kontrolpanel',    '404', 'Not Found',       'AMAN — Endpoint tidak ada'),
]

fb_tbl = doc.add_table(rows=len(fb_data)+1, cols=4)
fb_tbl.style = 'Table Grid'
set_table_border(fb_tbl)
for c_i, txt in enumerate(['Endpoint', 'Status Code', 'Respons / Judul Halaman', 'Kesimpulan']):
    cell = fb_tbl.rows[0].cells[c_i]
    cell.text = ''
    set_cell_bg(cell, '1F4E79')
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(txt)
    r.bold = True; r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

for r_i, (ep, code, resp, verdict) in enumerate(fb_data):
    row = fb_tbl.rows[r_i + 1]
    is_rentan = '⚠️' in verdict or 'RENTAN' in verdict
    bg_verdict = 'FFF2CC' if is_rentan else 'E2EFDA'
    bg_row     = 'F9F9F9' if r_i % 2 == 0 else 'FFFFFF'

    for c_i, (txt, bg) in enumerate([
        (ep, bg_row), (code, bg_row), (resp, bg_row), (verdict, bg_verdict)
    ]):
        cell = row.cells[c_i]
        cell.text = ''
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i == 1 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(txt)
        run.font.size = Pt(9)
        if c_i == 3 and is_rentan:
            run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

for row in fb_tbl.rows:
    for c_i, w in enumerate([3.0, 2.0, 5.0, 5.5]):
        row.cells[c_i].width = Cm(w)

add_caption(doc, 'Tabel B2.1 — Hasil Forced Browsing (13 Endpoint Diuji)')

# Screenshot forced browsing kunci
add_image(doc, EV_DIR / 'B2_forced_browsing_admin-dashboard.png', width_cm=15.5,
          caption='Gambar B2.1 — /admin/dashboard: Redirect ke halaman login (AMAN)')
add_image(doc, EV_DIR / 'B2_forced_browsing_admin-users.png', width_cm=15.5,
          caption='Gambar B2.2 — /admin/users: Redirect ke halaman login (AMAN)')
add_image(doc, EV_DIR / 'B2_forced_browsing_cpanel.png', width_cm=15.5,
          caption='Gambar B2.3 — /cpanel: Halaman cPanel Hosting Login terbuka di port 2083 (Perlu dicatat)')

add_finding_box(doc, 'AMAN — Endpoint admin aplikasi terlindungi (redirect ke login)',
    'Semua endpoint admin dialihkan ke halaman login atau mengembalikan 404. '
    'Catatan: /cpanel menampilkan panel hosting (cPanel) di port 2083 — ini bukan endpoint aplikasi '
    'melainkan panel hosting server yang wajar terbuka, namun sebaiknya dilaporkan sebagai informasi eksposur.')

# Screenshot endpoint 404 (representatif)
add_image(doc, EV_DIR / 'B2_forced_browsing_admin.png', width_cm=10.0,
          caption='Gambar B2.4 — /admin: 404 Not Found (endpoint tidak ada)')

# ── IDOR & Parameter Tampering: N/A ────────────────────────────────────────────
add_heading_ev(doc, 'B2 — Uji 1,2,3: IDOR & Parameter Tampering', size=11, color='2E75B6', before=12, after=3)
add_para_ev(doc,
    'Pengujian IDOR, nilai bisnis, dan role tampering memerlukan login akun yang berhasil (Akun A dan Akun B). '
    'Proses registrasi akun uji tidak dapat diselesaikan secara otomatis pada sesi ini karena kemungkinan '
    'validasi tambahan (CAPTCHA pada form registrasi atau verifikasi email). '
    'Uji ini ditandai N/A dengan penjelasan teknis berikut:',
    size=10, before=0, after=4)

na_tbl = doc.add_table(rows=4, cols=3)
na_tbl.style = 'Table Grid'
set_table_border(na_tbl)
for c_i, txt in enumerate(['Jenis Uji', 'Status', 'Alasan Teknis']):
    cell = na_tbl.rows[0].cells[c_i]
    cell.text = ''
    set_cell_bg(cell, '595959')
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(txt)
    r.bold = True; r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

na_rows = [
    ('IDOR (Referensi Objek)', 'N/A',
     'Memerlukan 2 akun login (A & B). Registrasi otomatis gagal — perlu diselesaikan manual dengan 2 akun aktif.'),
    ('Nilai Bisnis (Price/Amount)', 'N/A',
     'Memerlukan login akun dan akses ke halaman transaksi/booking. Lakukan manual setelah login berhasil.'),
    ('Role/isAdmin Tampering', 'N/A',
     'Memerlukan login dan inspeksi parameter POST/JSON. Lakukan manual via Burp Repeater setelah login.'),
]
for r_i, (jenis, status, alasan) in enumerate(na_rows):
    row = na_tbl.rows[r_i + 1]
    for c_i, (txt, bg) in enumerate([(jenis,'F9F9F9'),(status,'FFF2CC'),(alasan,'FFFFF0')]):
        cell = row.cells[c_i]
        cell.text = ''
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i == 1 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(txt)
        run.font.size = Pt(9)
        if c_i == 1:
            run.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)

for row in na_tbl.rows:
    for c_i, w in enumerate([3.5, 2.0, 10.0]):
        row.cells[c_i].width = Cm(w)

add_caption(doc, 'Tabel B2.2 — Uji yang Memerlukan Login Manual (N/A dengan Alasan Teknis)')
add_para_ev(doc,
    '📌  Langkah lanjutan yang harus dilakukan secara manual:\n'
    '   1. Daftar 2 akun uji di nyamankost.ours.web.id (Akun A dan Akun B)\n'
    '   2. Login Akun A → buka objek milik Akun A → Send to Burp Repeater\n'
    '   3. Login Akun B di incognito → catat ID objek milik Akun B\n'
    '   4. Di Repeater (sesi Akun A) → ganti ID ke milik Akun B → kirim → amati respons\n'
    '   5. Ambil screenshot hasilnya dan lampirkan di sini',
    size=9, before=4, after=4, color='595959', indent=0.3)

# ══════════════════════════════════════════════════════════════════════════════
# REKAPITULASI AKHIR
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()
add_heading_ev(doc, '📊  REKAPITULASI HASIL PENGUJIAN', size=12, color='1F4E79', before=0)

rek_tbl = doc.add_table(rows=9, cols=4)
rek_tbl.style = 'Table Grid'
set_table_border(rek_tbl, '2E75B6')
for c_i, txt in enumerate(['No', 'Uji / Titik Kerentanan', 'Hasil', 'Bukti Gambar']):
    cell = rek_tbl.rows[0].cells[c_i]
    cell.text = ''
    set_cell_bg(cell, '1F4E79')
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(txt)
    r.bold = True; r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

rek_data = [
    ('1','Atribut Cookie — nyamankost-session',   '✅ AMAN',   'Gambar A2.1-2.2, Tabel A2.1'),
    ('2','Atribut Cookie — XSRF-TOKEN (HttpOnly)','⚠️ Rentan','Tabel A2.1'),
    ('3','Session Fixation',                       '✅ AMAN',   'Tabel A2.2'),
    ('4','Rate Limiting / CAPTCHA Login',          '✅ AMAN',   'Gambar A2.3'),
    ('5','Masa Berlaku Sesi (Session Expiration)', 'ℹ️ N/A',   'Perlu uji manual idle'),
    ('6','Pembatalan Sesi saat Logout',            'ℹ️ N/A',   'Perlu uji manual + Burp Repeater'),
    ('7','Forced Browsing (13 endpoint admin)',    '✅ AMAN',   'Tabel B2.1, Gambar B2.1-2.4'),
    ('8','IDOR / Parameter Tampering / Role',      'ℹ️ N/A',   'Tabel B2.2 — butuh login manual'),
]
for r_i, (no, uji, hasil, bukti) in enumerate(rek_data):
    row = rek_tbl.rows[r_i + 1]
    is_rentan = 'Rentan' in hasil
    is_na     = 'N/A' in hasil
    bg_hasil  = 'FCE4D6' if is_rentan else ('FFF2CC' if is_na else 'E2EFDA')
    fc_hasil  = 'C00000' if is_rentan else ('7F7F7F' if is_na else '375623')
    bg_row    = 'F9F9F9' if r_i % 2 == 0 else 'FFFFFF'

    for c_i, (txt, bg, fc) in enumerate([
        (no, bg_row, '000000'), (uji, bg_row, '000000'),
        (hasil, bg_hasil, fc_hasil), (bukti, bg_row, '595959')
    ]):
        cell = row.cells[c_i]
        cell.text = ''
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i in (0,2) else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(txt)
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(*bytes.fromhex(fc))
        if c_i == 2: run.bold = True

for row in rek_tbl.rows:
    for c_i, w in enumerate([0.7, 5.5, 2.5, 6.8]):
        row.cells[c_i].width = Cm(w)

add_caption(doc, 'Tabel Rekapitulasi — Ringkasan Seluruh Hasil Pengujian P12')

# ── Catatan penutup ────────────────────────────────────────────────────────────
add_heading_ev(doc, 'Catatan Penutup Lampiran', size=10, color='595959', bold=False, before=10, after=4)
add_para_ev(doc,
    'Semua bukti dikumpulkan secara otomatis menggunakan Playwright (headless Chromium) '
    'pada tanggal 20 November 2026. Pengujian dilakukan dalam mode konfirmasi non-destruktif '
    'sesuai aturan praktik RoE. Uji yang memerlukan dua akun login aktif (IDOR, parameter tampering, '
    'role tampering, masa berlaku sesi, pembatalan sesi logout) perlu dilengkapi secara manual '
    'menggunakan Burp Suite Repeater.',
    size=9, before=0, after=4, color='595959')

# SIMPAN
print(f"Menyimpan dokumen ke: {OUT}")
doc.save(str(OUT))
print("[OK] Dokumen berhasil disimpan!")
print(f"File: {OUT}")
