"""
Script Otomatis Pengumpul Bukti Penetration Testing P12
Target: nyamankost.ours.web.id
Mahasiswa: M. Arifin Ilham | NIM. 6404240008
"""
import asyncio
import os
import json
import time
from pathlib import Path
from playwright.async_api import async_playwright

TARGET = "https://nyamankost.ours.web.id"
EVIDENCE_DIR = Path(r"c:\laragon\www\usaha\print memorie's\tugas\Penetration Testing\evidence_p12")
EVIDENCE_DIR.mkdir(exist_ok=True)

# Akun uji
AKUN_A = {"username": "testA_arifin", "email": "testA_arifin@mailinator.com", "password": "TestA@12345!"}
AKUN_B = {"username": "testB_arifin", "email": "testB_arifin@mailinator.com", "password": "TestB@12345!"}

findings = {}

async def save_ss(page, name, full=False):
    path = EVIDENCE_DIR / f"{name}.png"
    await page.screenshot(path=str(path), full_page=full)
    print(f"  [SS] Saved: {name}.png")
    return str(path)

async def get_cookies(context, domain=None):
    cookies = await context.cookies()
    if domain:
        cookies = [c for c in cookies if domain in c.get("domain","")]
    return cookies

async def try_register(page, akun, label="A"):
    """Coba daftar akun, return True jika berhasil/sudah ada"""
    print(f"\n[REG] Mencoba daftar Akun {label}...")
    # Cari halaman register
    for reg_path in ["/register", "/daftar", "/signup", "/auth/register"]:
        try:
            await page.goto(TARGET + reg_path, wait_until="domcontentloaded", timeout=10000)
            if page.url != TARGET + "/" and "404" not in await page.title():
                print(f"  [REG] Form register ditemukan di {reg_path}")
                await save_ss(page, f"B1_register_page_{label}")
                break
        except:
            pass

async def try_login(page, akun, label="A"):
    """Coba login, return True jika berhasil"""
    print(f"\n[LOGIN] Mencoba login Akun {label}...")
    login_paths = ["/login", "/masuk", "/auth/login", "/signin"]
    for lp in login_paths:
        try:
            await page.goto(TARGET + lp, wait_until="domcontentloaded", timeout=10000)
            url_now = page.url
            if "login" in url_now or "masuk" in url_now or "signin" in url_now:
                print(f"  [LOGIN] Halaman login ditemukan di {lp}")
                await save_ss(page, f"B1_login_page_{label}")
                return lp
        except:
            pass
    # Coba halaman utama
    await page.goto(TARGET, wait_until="domcontentloaded", timeout=15000)
    await save_ss(page, f"B1_homepage_{label}")
    return None

async def main():
    print("=" * 60)
    print("PENGUMPUL BUKTI PENTEST P12 - BROKEN ACCESS CONTROL")
    print(f"Target: {TARGET}")
    print(f"Evidence dir: {EVIDENCE_DIR}")
    print("=" * 60)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )
        context_a = await browser.new_context(viewport={"width": 1280, "height": 800})
        page_a = await context_a.new_page()

        # ══════════════════════════════════════════════════════
        # FASE 1: JELAJAH WEBSITE & SCREENSHOT HALAMAN UTAMA
        # ══════════════════════════════════════════════════════
        print("\n[FASE 1] Jelajah website dan screenshot halaman utama")

        await page_a.goto(TARGET, wait_until="domcontentloaded", timeout=20000)
        await page_a.wait_for_timeout(2000)
        await save_ss(page_a, "B1_homepage", full=True)
        print(f"  [INFO] Homepage title: {await page_a.title()}")
        print(f"  [INFO] Homepage URL: {page_a.url}")

        # Screenshot semua link yang ada
        links = await page_a.evaluate("""
            () => Array.from(document.querySelectorAll('a')).map(a => ({
                href: a.href, text: a.innerText.trim().substring(0, 50)
            })).filter(l => l.href && l.href.startsWith('http'))
        """)
        # Simpan daftar link
        with open(EVIDENCE_DIR / "B1_links_found.txt", "w") as f:
            f.write(f"Links found on {TARGET}:\n")
            for l in links:
                f.write(f"  {l['text']}: {l['href']}\n")
        print(f"  [INFO] Found {len(links)} links")

        # ══════════════════════════════════════════════════════
        # FASE 2: COOKIE SEBELUM LOGIN
        # ══════════════════════════════════════════════════════
        print("\n[FASE 2] Periksa cookie sebelum login (Session Fixation - Before)")

        cookies_before = await get_cookies(context_a)
        session_cookie_before = None
        cookie_names_before = []
        for ck in cookies_before:
            cookie_names_before.append(ck["name"])
            if any(k in ck["name"].lower() for k in ["session","phpsessid","laravel","token","auth"]):
                session_cookie_before = ck
                print(f"  [COOKIE-BEFORE] {ck['name']} = {ck['value'][:30]}...")
                print(f"    HttpOnly={ck.get('httpOnly')}, Secure={ck.get('secure')}, SameSite={ck.get('sameSite')}")

        # Simpan info cookie ke file
        with open(EVIDENCE_DIR / "A1_cookie_before_login.json", "w") as f:
            json.dump(cookies_before, f, indent=2)
        print(f"  [INFO] Total cookies sebelum login: {len(cookies_before)}")

        # Screenshot halaman awal (cookies panel tidak bisa di-screenshot via Playwright tapi bisa annotate)
        await save_ss(page_a, "A2_session_fixation_before_login", full=False)

        # ══════════════════════════════════════════════════════
        # FASE 3: TEMUKAN & AKSES HALAMAN LOGIN
        # ══════════════════════════════════════════════════════
        print("\n[FASE 3] Mencari halaman login...")

        login_path = None
        login_found = False
        for lp in ["/login", "/masuk", "/auth/login", "/signin", "/user/login"]:
            try:
                resp = await page_a.goto(TARGET + lp, timeout=10000)
                await page_a.wait_for_timeout(1500)
                cur_url = page_a.url
                title = await page_a.title()
                # Cek apakah ada form login
                has_login_form = await page_a.evaluate("""
                    () => {
                        const inputs = document.querySelectorAll('input[type=password]');
                        return inputs.length > 0;
                    }
                """)
                if has_login_form:
                    login_path = lp
                    login_found = True
                    print(f"  [LOGIN] Form login ditemukan di: {cur_url}")
                    await save_ss(page_a, "B1_login_page", full=True)
                    break
            except Exception as e:
                print(f"  [SKIP] {lp}: {e}")

        if not login_found:
            # Coba dari homepage - cari link login
            await page_a.goto(TARGET, timeout=15000)
            await page_a.wait_for_timeout(2000)
            login_links = await page_a.evaluate("""
                () => Array.from(document.querySelectorAll('a')).filter(a =>
                    a.innerText.toLowerCase().includes('login') ||
                    a.innerText.toLowerCase().includes('masuk') ||
                    a.innerText.toLowerCase().includes('sign in')
                ).map(a => ({text: a.innerText.trim(), href: a.href}))
            """)
            if login_links:
                print(f"  [LOGIN] Link login ditemukan: {login_links[0]}")
                await page_a.goto(login_links[0]["href"], timeout=10000)
                await page_a.wait_for_timeout(2000)
                await save_ss(page_a, "B1_login_page", full=True)
                login_found = True

        # ══════════════════════════════════════════════════════
        # FASE 4: UJI RATE LIMITING LOGIN
        # ══════════════════════════════════════════════════════
        print("\n[FASE 4] Uji Rate Limiting Login (5 percobaan salah)...")

        if login_found:
            rate_limit_found = False
            for attempt in range(1, 8):
                try:
                    # Isi form login dengan kredensial salah
                    email_fields = await page_a.query_selector_all('input[type=email], input[name*=email], input[name*=username], input[placeholder*=email], input[placeholder*=Email]')
                    pass_fields  = await page_a.query_selector_all('input[type=password]')

                    if email_fields:
                        await email_fields[0].fill(AKUN_A["email"])
                    if pass_fields:
                        await pass_fields[0].fill("WrongPassword999!")

                    # Submit
                    submit_btns = await page_a.query_selector_all('button[type=submit], input[type=submit], button:has-text("Login"), button:has-text("Masuk")')
                    if submit_btns:
                        await submit_btns[0].click()
                        await page_a.wait_for_timeout(2000)

                    await save_ss(page_a, f"A2_rate_limiting_attempt{attempt:02d}")
                    page_text = await page_a.inner_text("body")

                    # Cek indikasi rate limiting / lockout / CAPTCHA
                    has_captcha = await page_a.query_selector('iframe[src*="recaptcha"], div.g-recaptcha, div[class*=captcha]')
                    lockout_keywords = ["terlalu banyak", "too many", "locked", "dikunci", "blocked", "rate limit", "percobaan", "tunggu", "wait"]
                    has_lockout_msg = any(kw in page_text.lower() for kw in lockout_keywords)

                    if has_captcha:
                        print(f"  [RATE] Percobaan {attempt}: CAPTCHA muncul! → AMAN (rate limited)")
                        rate_limit_found = True
                        findings["rate_limiting"] = f"AMAN - CAPTCHA muncul setelah {attempt} percobaan"
                        break
                    elif has_lockout_msg:
                        print(f"  [RATE] Percobaan {attempt}: Pesan lockout ditemukan → AMAN (rate limited)")
                        rate_limit_found = True
                        findings["rate_limiting"] = f"AMAN - Pesan lockout muncul setelah {attempt} percobaan"
                        break
                    else:
                        print(f"  [RATE] Percobaan {attempt}: Tidak ada lockout/CAPTCHA (login gagal biasa)")

                    # Reload halaman login untuk percobaan berikutnya
                    if login_path:
                        await page_a.goto(TARGET + login_path, timeout=10000)
                        await page_a.wait_for_timeout(1000)
                except Exception as e:
                    print(f"  [RATE] Error percobaan {attempt}: {e}")
                    break

            if not rate_limit_found:
                findings["rate_limiting"] = "RENTAN - Tidak ada lockout/CAPTCHA setelah 7 percobaan"
                print(f"  [RATE] HASIL: RENTAN - Tidak ada rate limiting setelah 7 percobaan!")
                await save_ss(page_a, "A2_rate_limiting_RENTAN_summary")

        # ══════════════════════════════════════════════════════
        # FASE 5: LOGIN DENGAN AKUN UJI
        # ══════════════════════════════════════════════════════
        print("\n[FASE 5] Login dengan akun uji (atau daftar dulu)...")

        logged_in = False
        # Coba register dulu
        for reg_path in ["/register", "/daftar", "/signup", "/auth/register"]:
            try:
                await page_a.goto(TARGET + reg_path, timeout=10000)
                await page_a.wait_for_timeout(1500)
                has_reg_form = await page_a.evaluate("() => document.querySelectorAll('input[type=password]').length > 0")
                if has_reg_form:
                    await save_ss(page_a, "B1_register_page", full=True)
                    # Isi form register
                    fields = await page_a.evaluate("""
                        () => Array.from(document.querySelectorAll('input')).map(i => ({
                            name: i.name, type: i.type, placeholder: i.placeholder, id: i.id
                        }))
                    """)
                    print(f"  [REG] Form fields: {[f['name'] or f['placeholder'] or f['type'] for f in fields]}")

                    name_sel = 'input[name*=name], input[placeholder*=name], input[placeholder*=Nama]'
                    email_sel = 'input[type=email], input[name*=email], input[placeholder*=email], input[placeholder*=Email]'
                    pass_sel  = 'input[type=password]'

                    name_f = await page_a.query_selector(name_sel)
                    email_f = await page_a.query_selector(email_sel)
                    pass_fs = await page_a.query_selector_all(pass_sel)

                    if name_f:  await name_f.fill("Test A Arifin")
                    if email_f: await email_f.fill(AKUN_A["email"])
                    if pass_fs:
                        await pass_fs[0].fill(AKUN_A["password"])
                        if len(pass_fs) > 1:
                            await pass_fs[1].fill(AKUN_A["password"])

                    await save_ss(page_a, "B1_register_filled")
                    submit = await page_a.query_selector('button[type=submit], input[type=submit]')
                    if submit:
                        await submit.click()
                        await page_a.wait_for_timeout(3000)
                        await save_ss(page_a, "B1_register_result")
                        print(f"  [REG] Setelah submit: {page_a.url}")
                    break
            except Exception as e:
                print(f"  [REG] {reg_path}: {e}")

        # Coba login
        if login_path:
            await page_a.goto(TARGET + login_path, timeout=10000)
            await page_a.wait_for_timeout(1500)
            email_fields = await page_a.query_selector_all('input[type=email], input[name*=email], input[name*=username], input[placeholder*=Email], input[placeholder*=email]')
            pass_fields  = await page_a.query_selector_all('input[type=password]')
            if email_fields and pass_fields:
                await email_fields[0].fill(AKUN_A["email"])
                await pass_fields[0].fill(AKUN_A["password"])
                await save_ss(page_a, "A2_login_filled")
                submit = await page_a.query_selector('button[type=submit], input[type=submit]')
                if submit:
                    await submit.click()
                    await page_a.wait_for_timeout(3000)
                    after_url = page_a.url
                    print(f"  [LOGIN] URL setelah submit: {after_url}")
                    if "login" not in after_url and "masuk" not in after_url:
                        logged_in = True
                        await save_ss(page_a, "A2_after_login_dashboard", full=True)
                        print(f"  [LOGIN] BERHASIL LOGIN!")

        # ══════════════════════════════════════════════════════
        # FASE 6: COOKIE SETELAH LOGIN (Session Fixation Test)
        # ══════════════════════════════════════════════════════
        print("\n[FASE 6] Periksa cookie setelah login (Session Fixation - After)...")

        cookies_after = await get_cookies(context_a)
        session_cookie_after = None
        with open(EVIDENCE_DIR / "A1_cookie_after_login.json", "w") as f:
            json.dump(cookies_after, f, indent=2)

        for ck in cookies_after:
            if any(k in ck["name"].lower() for k in ["session","phpsessid","laravel","token","auth"]):
                session_cookie_after = ck
                print(f"  [COOKIE-AFTER] {ck['name']} = {ck['value'][:30]}...")
                print(f"    HttpOnly={ck.get('httpOnly')}, Secure={ck.get('secure')}, SameSite={ck.get('sameSite')}")

        await save_ss(page_a, "A2_session_fixation_after_login")

        # Analisis Session Fixation
        sf_result = {}
        if session_cookie_before and session_cookie_after:
            same_name = session_cookie_before["name"] == session_cookie_after["name"]
            same_val  = session_cookie_before["value"] == session_cookie_after["value"]
            if same_val:
                sf_result["status"] = "RENTAN"
                sf_result["detail"] = f"ID sesi SAMA sebelum dan sesudah login: {session_cookie_before['value'][:20]}..."
            else:
                sf_result["status"] = "AMAN"
                sf_result["detail"] = f"ID sesi BERUBAH setelah login (before≠after)"
            print(f"  [SESSION FIXATION] {sf_result['status']}: {sf_result['detail']}")
        else:
            sf_result["status"] = "N/A"
            sf_result["detail"] = "Cookie sesi tidak teridentifikasi"
        findings["session_fixation"] = sf_result

        # Analisis Atribut Cookie
        cookie_attrs = {}
        if cookies_after:
            session_cks = [ck for ck in cookies_after if any(k in ck["name"].lower() for k in ["session","phpsessid","laravel","token","auth"])]
            if session_cks:
                ck = session_cks[0]
                cookie_attrs = {
                    "name": ck["name"],
                    "httpOnly": ck.get("httpOnly", False),
                    "secure": ck.get("secure", False),
                    "sameSite": ck.get("sameSite", "None"),
                    "rentan_httponly": not ck.get("httpOnly", False),
                    "rentan_secure": not ck.get("secure", False),
                    "rentan_samesite": ck.get("sameSite", "").lower() in ["", "none"],
                }
                print(f"  [COOKIE ATTRS] {ck['name']}: HttpOnly={ck.get('httpOnly')}, Secure={ck.get('secure')}, SameSite={ck.get('sameSite')}")
        findings["cookie_attributes"] = cookie_attrs

        # ══════════════════════════════════════════════════════
        # FASE 7: JELAJAH HALAMAN TERAUTENTIKASI
        # ══════════════════════════════════════════════════════
        print("\n[FASE 7] Jelajah halaman terautentikasi (cari parameter & endpoint)...")

        auth_url = page_a.url
        endpoints_found = []

        if logged_in:
            # Jelajah berbagai halaman
            explore_paths = [
                "/dashboard", "/profil", "/profile", "/akun", "/account",
                "/booking", "/pesanan", "/order", "/kost", "/search",
                "/riwayat", "/history", "/notifikasi", "/notification"
            ]
            for ep in explore_paths:
                try:
                    resp = await page_a.goto(TARGET + ep, timeout=8000)
                    await page_a.wait_for_timeout(1000)
                    cur = page_a.url
                    if "login" not in cur and "404" not in await page_a.title():
                        # Cek apakah ada parameter di URL
                        if "?" in cur or any(f"/{c}" in cur for c in ["id","user","order","booking","kost"] if cur.count(c) > 1):
                            endpoints_found.append({"url": cur, "has_param": True})
                            await save_ss(page_a, f"B1_endpoint_{ep.strip('/').replace('/','-')}", full=True)
                        else:
                            endpoints_found.append({"url": cur, "has_param": False})
                except:
                    pass

            # Screenshot dashboard utama
            await page_a.goto(auth_url, timeout=10000)
            await page_a.wait_for_timeout(2000)
            await save_ss(page_a, "B1_dashboard_authenticated", full=True)

            # Ambil semua link di halaman terautentikasi
            auth_links = await page_a.evaluate("""
                () => Array.from(document.querySelectorAll('a')).map(a => ({
                    href: a.href, text: a.innerText.trim().substring(0, 50)
                })).filter(l => l.href.includes('?') || l.href.match(/\\/\\d+/))
            """)
            print(f"  [PARAM] Link dengan parameter/ID: {len(auth_links)}")
            for lk in auth_links[:10]:
                print(f"    {lk['text']}: {lk['href']}")

            with open(EVIDENCE_DIR / "B1_authenticated_links.txt", "w") as f:
                f.write("Authenticated links with parameters:\n")
                for lk in auth_links:
                    f.write(f"  {lk['text']}: {lk['href']}\n")

        # ══════════════════════════════════════════════════════
        # FASE 8: FORCED BROWSING (Akses Endpoint Admin)
        # ══════════════════════════════════════════════════════
        print("\n[FASE 8] Forced Browsing - Akses endpoint admin...")

        admin_endpoints = [
            "/admin", "/admin/dashboard", "/admin/users", "/admin/kost",
            "/admin/booking", "/manage", "/dashboard-admin", "/administrator",
            "/cms", "/backoffice", "/panel", "/cpanel", "/kontrolpanel"
        ]

        fb_results = []
        for ep in admin_endpoints:
            try:
                resp = await page_a.goto(TARGET + ep, timeout=8000)
                await page_a.wait_for_timeout(1500)
                cur_url = page_a.url
                title = await page_a.title()
                status = resp.status if resp else "?"

                # Cek apakah halaman admin terbuka
                is_admin = any(kw in title.lower() for kw in ["admin","manage","dashboard admin","panel"])
                is_blocked = any(kw in cur_url for kw in ["login","403","404","forbidden"])

                result = {
                    "endpoint": ep,
                    "final_url": cur_url,
                    "status_code": status,
                    "title": title,
                    "verdict": "RENTAN - Terbuka!" if (is_admin and not is_blocked) else "AMAN - Dialihkan/Ditolak"
                }
                fb_results.append(result)
                print(f"  [FB] {ep} → {status} | {cur_url[:60]} | {result['verdict']}")

                ss_name = f"B2_forced_browsing_{ep.strip('/').replace('/','-')}"
                await save_ss(page_a, ss_name)
            except Exception as e:
                print(f"  [FB] {ep}: Error - {e}")

        findings["forced_browsing"] = fb_results

        # ══════════════════════════════════════════════════════
        # FASE 9: LOGOUT & UJI PEMBATALAN SESI
        # ══════════════════════════════════════════════════════
        print("\n[FASE 9] Uji Pembatalan Sesi saat Logout...")

        # Simpan cookie sesi aktif
        cookies_active = await get_cookies(context_a)
        session_active = [ck for ck in cookies_active if any(k in ck["name"].lower() for k in ["session","phpsessid","laravel","token","auth"])]

        if logged_in and auth_url:
            await save_ss(page_a, "A2_before_logout_active_session")

            # Cari tombol logout
            logout_found = False
            logout_selectors = [
                'a:has-text("Logout")', 'a:has-text("Keluar")', 'a:has-text("Sign out")',
                'button:has-text("Logout")', 'button:has-text("Keluar")',
                'a[href*="logout"]', 'a[href*="keluar"]', 'form[action*="logout"] button'
            ]
            await page_a.goto(auth_url, timeout=10000)
            await page_a.wait_for_timeout(2000)

            for sel in logout_selectors:
                try:
                    el = await page_a.query_selector(sel)
                    if el:
                        await el.click()
                        await page_a.wait_for_timeout(2500)
                        after_logout_url = page_a.url
                        print(f"  [LOGOUT] Logout berhasil → {after_logout_url}")
                        await save_ss(page_a, "A2_after_logout_page")
                        logout_found = True
                        break
                except:
                    pass

            if not logout_found:
                # Coba akses /logout langsung
                for lout in ["/logout", "/keluar", "/auth/logout", "/signout"]:
                    try:
                        await page_a.goto(TARGET + lout, timeout=8000)
                        await page_a.wait_for_timeout(2000)
                        after_logout_url = page_a.url
                        if "login" in after_logout_url or "home" in after_logout_url or after_logout_url == TARGET + "/":
                            print(f"  [LOGOUT] Logout via URL berhasil → {after_logout_url}")
                            await save_ss(page_a, "A2_after_logout_page")
                            logout_found = True
                            break
                    except:
                        pass

        # ══════════════════════════════════════════════════════
        # FASE 10: RINGKASAN & GENERATE LAPORAN
        # ══════════════════════════════════════════════════════
        print("\n[FASE 10] Membuat ringkasan temuan...")

        all_cookies_info = []
        for ck in cookies_after:
            info = {
                "name": ck["name"],
                "httpOnly": ck.get("httpOnly", False),
                "secure": ck.get("secure", False),
                "sameSite": ck.get("sameSite", "tidak ada"),
                "rentan": not ck.get("httpOnly", False) or not ck.get("secure", False),
            }
            all_cookies_info.append(info)
            print(f"  Cookie: {ck['name']:30s} | HttpOnly={str(ck.get('httpOnly',False)):5} | Secure={str(ck.get('secure',False)):5} | SameSite={ck.get('sameSite','')}")

        # Buat laporan teks
        report_lines = [
            "=" * 70,
            "LAPORAN BUKTI PENETRATION TESTING P12 — BROKEN ACCESS CONTROL",
            f"Target: {TARGET}",
            f"Mahasiswa: M. Arifin Ilham | NIM: 6404240008",
            "=" * 70,
            "",
            "BAGIAN A — AUTENTIKASI & MANAJEMEN SESI",
            "-" * 40,
        ]

        # Cookie attributes
        report_lines.append("\n[A1-A2 Uji 1] ATRIBUT COOKIE SESI:")
        for ck_info in all_cookies_info:
            if any(k in ck_info["name"].lower() for k in ["session","phpsessid","laravel","token","auth"]):
                report_lines.append(f"  Cookie: {ck_info['name']}")
                report_lines.append(f"    HttpOnly : {ck_info['httpOnly']} ({'AMAN' if ck_info['httpOnly'] else 'RENTAN'})")
                report_lines.append(f"    Secure   : {ck_info['secure']} ({'AMAN' if ck_info['secure'] else 'RENTAN'})")
                report_lines.append(f"    SameSite : {ck_info['sameSite']} ({'AMAN' if ck_info['sameSite'] not in ['None',''] else 'RENTAN'})")

        # Session Fixation
        report_lines.append(f"\n[A2 Uji 2] SESSION FIXATION:")
        sf = findings.get("session_fixation", {})
        report_lines.append(f"  Status: {sf.get('status','N/A')}")
        report_lines.append(f"  Detail: {sf.get('detail','Tidak dapat diuji')}")

        # Rate Limiting
        report_lines.append(f"\n[A2 Uji 5] RATE LIMITING LOGIN:")
        report_lines.append(f"  Status: {findings.get('rate_limiting','Tidak diuji')}")

        # Forced Browsing
        report_lines.append(f"\n\nBAGIAN B — PARAMETER TAMPERING & IDOR")
        report_lines.append("-" * 40)
        report_lines.append(f"\n[B2 Uji 4] FORCED BROWSING:")
        fb = findings.get("forced_browsing", [])
        for r in fb:
            report_lines.append(f"  {r['endpoint']:30s} → {r['status_code']} | {r['verdict']}")

        # Daftar screenshot
        report_lines.append(f"\n\nDAftar Screenshot yang Dikumpulkan:")
        report_lines.append("-" * 40)
        ss_files = list(EVIDENCE_DIR.glob("*.png"))
        for ss in sorted(ss_files):
            report_lines.append(f"  {ss.name}")

        with open(EVIDENCE_DIR / "00_RINGKASAN_TEMUAN.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))

        with open(EVIDENCE_DIR / "00_findings.json", "w", encoding="utf-8") as f:
            json.dump(findings, f, indent=2, ensure_ascii=False)

        print("\n" + "=" * 60)
        print("SELESAI! Semua bukti tersimpan di:")
        print(str(EVIDENCE_DIR))
        print(f"Total screenshot: {len(ss_files)}")
        print("=" * 60)

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
