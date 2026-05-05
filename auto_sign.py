"""
╔══════════════════════════════════════════════════════════════╗
║           KARBIN AUTO-SIGN SYSTEM                           ║
║   یەک کۆماند → Sign → GitHub → لینکی نصب ئامادە           ║
╚══════════════════════════════════════════════════════════════╝

بەکارهێنان:
    python auto_sign.py          ← هەموو IPAکان Sign دەکات
    python auto_sign.py Esign    ← تەنها یەک IPA Sign دەکات
"""

import os
import sys
import json
import zipfile
import plistlib
import subprocess
from datetime import datetime

# ════════════════════════════════════════════
#  ⚙️  SETTINGS — تەنها ئەمانە دەگۆڕیت
# ════════════════════════════════════════════

ZSIGN_PATH    = r"C:\zsign\zsign.exe"
CERT_PATH     = r"R:\zsign\cert\cert.p12"
PROFILE_PATH  = r"R:\zsign\cert\profile.mobileprovision"
PASSWORD      = "AppleP12.com"

GITHUB_REPO   = "Karbin18/kara-serverUpload"
RELEASE_TAG   = "Karbin-Apps-v1.0"          # کاتی Revoke ئەمە بگۆڕە بۆ v2.0 هتد

GITHUB_PAGES_URL = "https://karbin18.github.io/kara-serverUpload"
ICON_URL      = "https://github.com/Karbin18/kara-store-image/releases/download/kara-img-1/KARBIN.PNG"

# ════════════════════════════════════════════
#  📁  PATHS
# ════════════════════════════════════════════

BASE_DIR    = r"C:\zsign"
APPS_DIR    = os.path.join(BASE_DIR, "apps")
SIGNED_DIR  = os.path.join(BASE_DIR, "output", "apps")
PLIST_DIR   = os.path.join(BASE_DIR, "output", "plist")
JSON_PATH   = os.path.join(BASE_DIR, "output", "data", "apps.json")
HTML_PATH   = os.path.join(BASE_DIR, "output", "index.html")

for d in [SIGNED_DIR, PLIST_DIR, os.path.dirname(JSON_PATH)]:
    os.makedirs(d, exist_ok=True)

IPA_BASE_URL = f"https://github.com/{GITHUB_REPO}/releases/download/{RELEASE_TAG}"

# ════════════════════════════════════════════
#  🔍  PRE-FLIGHT CHECK
# ════════════════════════════════════════════

def check():
    ok = True
    print("\n🔍 چێکی سیستەم...")
    for label, path in [
        ("zsign.exe",            ZSIGN_PATH),
        ("cert.p12",             CERT_PATH),
        ("mobileprovision",      PROFILE_PATH),
    ]:
        if os.path.isfile(path):
            print(f"   ✅ {label}")
        else:
            print(f"   ❌ {label} — نەدۆزرایەوە: {path}")
            ok = False

    ipas = [f for f in os.listdir(APPS_DIR) if f.endswith(".ipa")] if os.path.isdir(APPS_DIR) else []
    print(f"   📦 {len(ipas)} IPA فایل دۆزرایەوە")
    if not ipas:
        ok = False

    if not ok:
        print("\n❌ ڕێکخستن ناتەواوە — فایلەکانت چێک بکەرەوە\n")
        sys.exit(1)

    return ipas

# ════════════════════════════════════════════
#  📖  BUNDLE ID لە IPA دەخوێنێتەوە
# ════════════════════════════════════════════

def read_bundle(ipa_path):
    try:
        with zipfile.ZipFile(ipa_path) as z:
            plists = [
                n for n in z.namelist()
                if n.startswith("Payload/") and n.endswith("Info.plist") and n.count("/") == 2
            ]
            if not plists:
                return None, None, None
            with z.open(plists[0]) as f:
                p = plistlib.load(f)
            bundle_id = p.get("CFBundleIdentifier", "").strip()
            name      = p.get("CFBundleDisplayName") or p.get("CFBundleName") or "App"
            version   = p.get("CFBundleShortVersionString", "1.0").strip()
            return bundle_id, name, version
    except Exception as e:
        return None, None, None

# ════════════════════════════════════════════
#  ✍️  SIGN
# ════════════════════════════════════════════

def sign(input_ipa, output_ipa):
    try:
        r = subprocess.run([
            ZSIGN_PATH, "-k", CERT_PATH, "-m", PROFILE_PATH,
            "-p", PASSWORD, "-f", "-o", output_ipa, input_ipa
        ], capture_output=True, text=True, timeout=180)

        if r.returncode != 0:
            return False, (r.stderr or r.stdout or "zsign خەتا").strip()
        if not os.path.isfile(output_ipa):
            return False, "فایلی output دروست نەبوو"
        return True, ""
    except subprocess.TimeoutExpired:
        return False, "Timeout — زیاتر لە 3 خولەک"
    except Exception as e:
        return False, str(e)

# ════════════════════════════════════════════
#  📄  PLIST دروست دەکات
# ════════════════════════════════════════════

def make_plist(bundle_id, version, ipa_file, app_name):
    ipa_url = f"{IPA_BASE_URL}/{ipa_file}"
    plist_name = ipa_file.replace(".ipa", ".plist")
    plist_path = os.path.join(PLIST_DIR, plist_name)

    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
   "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
   <key>items</key>
   <array>
      <dict>
         <key>assets</key>
         <array>
            <dict>
               <key>kind</key>
               <string>software-package</string>
               <key>url</key>
               <string>{ipa_url}</string>
            </dict>
            <dict>
               <key>kind</key>
               <string>display-image</string>
               <key>needs-shine</key>
               <true/>
               <key>url</key>
               <string>{ICON_URL}</string>
            </dict>
            <dict>
               <key>kind</key>
               <string>full-size-image</string>
               <key>needs-shine</key>
               <true/>
               <key>url</key>
               <string>{ICON_URL}</string>
            </dict>
         </array>
         <key>metadata</key>
         <dict>
            <key>bundle-identifier</key>
            <string>{bundle_id}</string>
            <key>bundle-version</key>
            <string>{version}</string>
            <key>kind</key>
            <string>software</string>
            <key>title</key>
            <string>{app_name}</string>
         </dict>
      </dict>
   </array>
</dict>
</plist>"""

    with open(plist_path, "w", encoding="utf-8") as f:
        f.write(content)

    plist_url    = f"{GITHUB_PAGES_URL}/plist/{plist_name}"
    install_link = f"itms-services://?action=download-manifest&url={plist_url}"
    return install_link, plist_url

# ════════════════════════════════════════════
#  🌐  HTML INSTALL PAGE دروست دەکات
# ════════════════════════════════════════════

def make_html(apps_data):
    cards = ""
    for name, info in apps_data.items():
        link    = info.get("link", "")
        version = info.get("version", "1.0")
        bid     = info.get("bundle_id", "")
        if not link:
            continue
        cards += f"""
        <div class="card">
            <div class="app-icon">📱</div>
            <div class="app-info">
                <div class="app-name">{name}</div>
                <div class="app-meta">v{version} • {bid}</div>
            </div>
            <a class="install-btn" href="{link}">
                ⬇ نصب
            </a>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="ku" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Karbin Store</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, sans-serif;
    background: #0d0d0d;
    color: #fff;
    min-height: 100vh;
    padding: 20px;
  }}
  h1 {{
    text-align: center;
    font-size: 2rem;
    margin: 30px 0 10px;
    background: linear-gradient(135deg, #a78bfa, #60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .sub {{
    text-align: center;
    color: #666;
    margin-bottom: 30px;
    font-size: 0.9rem;
  }}
  .card {{
    display: flex;
    align-items: center;
    gap: 14px;
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
    max-width: 500px;
    margin-left: auto;
    margin-right: auto;
  }}
  .app-icon {{
    font-size: 2.2rem;
    width: 52px;
    text-align: center;
  }}
  .app-info {{ flex: 1; }}
  .app-name {{
    font-size: 1rem;
    font-weight: 600;
    margin-bottom: 4px;
  }}
  .app-meta {{
    font-size: 0.75rem;
    color: #555;
  }}
  .install-btn {{
    background: linear-gradient(135deg, #7c3aed, #2563eb);
    color: #fff;
    text-decoration: none;
    padding: 10px 20px;
    border-radius: 10px;
    font-size: 0.9rem;
    font-weight: 600;
    white-space: nowrap;
    transition: opacity 0.2s;
  }}
  .install-btn:hover {{ opacity: 0.85; }}
  .notice {{
    text-align: center;
    color: #444;
    font-size: 0.8rem;
    margin-top: 30px;
  }}
</style>
</head>
<body>
<h1>🛍 Karbin Store</h1>
<p class="sub">بۆ نصبکردن Safari بەکاربهێنە</p>
{cards}
<p class="notice">⚠️ تەنها لە Safari کار دەکات</p>
</body>
</html>"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"   🌐 Install Page دروستکرا: {HTML_PATH}")

# ════════════════════════════════════════════
#  ☁️  GITHUB — IPA بار دەکات
# ════════════════════════════════════════════

def upload_github(ipa_path):
    filename = os.path.basename(ipa_path)
    print(f"   ☁️  GitHub بار دەکات: {filename}")
    r = subprocess.run(
        ["gh", "release", "upload", RELEASE_TAG, ipa_path,
         "--repo", GITHUB_REPO, "--clobber"],
        capture_output=True, text=True
    )
    if r.returncode != 0:
        print(f"   ⚠️  GitHub خەتا: {r.stderr.strip()}")
        return False
    return True

# ════════════════════════════════════════════
#  🔁  PROCESS — یەک IPA
# ════════════════════════════════════════════

def process_one(filename, data):
    print(f"\n{'─'*50}")
    print(f"📦  {filename}")

    input_path  = os.path.join(APPS_DIR, filename)
    signed_path = os.path.join(SIGNED_DIR, filename)

    # ١ — Bundle ID بخوێنەرەوە
    bundle_id, app_name, version = read_bundle(input_path)
    if not bundle_id:
        print("   ❌ Bundle ID نەدۆزرایەوە")
        return None

    print(f"   🆔  {bundle_id}")
    print(f"   📛  {app_name}  v{version}")

    # ٢ — Sign
    print("   ✍️   Sign دەکات...")
    ok, err = sign(input_path, signed_path)
    if not ok:
        print(f"   ❌ Sign شکست: {err}")
        return None
    print("   ✅  Sign سەرکەوتوو")

    # ٣ — Plist دروست بکە
    install_link, plist_url = make_plist(bundle_id, version, filename, app_name)
    print(f"   📄  Plist دروستکرا")

    # ٤ — GitHub بار بکە
    upload_github(signed_path)

    # ٥ — JSON نوێ بکەرەوە
    key = app_name
    data[key] = {
        "link":      install_link,
        "bundle_id": bundle_id,
        "version":   version,
        "file":      filename,
        "updated":   datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    print(f"   🔗  {install_link}")
    return install_link

# ════════════════════════════════════════════
#  🚀  MAIN
# ════════════════════════════════════════════

def main():
    print("╔══════════════════════════════════════════╗")
    print("║      KARBIN AUTO-SIGN SYSTEM             ║")
    print("╚══════════════════════════════════════════╝")

    # ئایا تەنها یەک IPA؟
    target = sys.argv[1].lower() if len(sys.argv) > 1 else None

    all_ipas = check()

    if target:
        ipas = [f for f in all_ipas if target in f.lower()]
        if not ipas:
            print(f"\n❌ IPA نەدۆزرایەوە: {target}")
            sys.exit(1)
        print(f"\n🎯 تەنها: {ipas}")
    else:
        ipas = sorted(all_ipas)

    # Load JSON
    data = {}
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

    success, failed = 0, 0

    for filename in ipas:
        result = process_one(filename, data)
        if result:
            success += 1
        else:
            failed += 1

    # Save JSON
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    # HTML دروست بکە
    make_html(data)

    # ════ ڕاپۆرتی کۆتایی ════
    print(f"\n{'═'*50}")
    print(f"   ✅  سەرکەوتوو : {success}")
    print(f"   ❌  شکستهێنا : {failed}")
    print(f"{'═'*50}")
    print(f"\n📁 Plist فایلەکان : {PLIST_DIR}")
    print(f"📋 JSON           : {JSON_PATH}")
    print(f"🌐 Install Page   : {HTML_PATH}")
    print(f"\n⬆️  ئێستا ئەمانە بکە Push بۆ GitHub Pages:")
    print(f"   git add output/plist output/index.html")
    print(f"   git commit -m 'update apps'")
    print(f"   git push")
    print(f"\n✅ تەواوبوو!\n")

if __name__ == "__main__":
    main()