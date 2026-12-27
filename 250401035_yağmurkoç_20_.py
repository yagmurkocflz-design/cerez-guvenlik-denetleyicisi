import threading
import time
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

class SahteSunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.send_header("Set-Cookie", "oturum_id=12345abc; Path=/")
        self.send_header("Set-Cookie", "tema=koyu; HttpOnly; Path=/")
        self.send_header("Set-Cookie", "guvenli_cerez=xyz; HttpOnly; Secure; SameSite=Strict")
        self.end_headers()
        self.wfile.write(b"Sahte test sunucusu calisiyor.")

    def log_message(self, format, *args):
        return

def sunucuyu_baslat(port=8080):
    server = HTTPServer(("127.0.0.1", port), SahteSunucu)
    server.serve_forever()

def cerez_analiz_et(hedef_url):
    print(f"[*] Hedef taraniyor: {hedef_url}")
    rapor = {
        "hedef_url": hedef_url,
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "bulgular": []
    }

    try:
        response = requests.get(hedef_url, timeout=5)
        raw_cookies = response.headers.get("Set-Cookie", "")
        
        if not raw_cookies and not response.cookies:
            print("[-] Cerez bulunamadi.")
            return rapor

        set_cookie_headers = response.raw.headers.getlist("Set-Cookie")
        
        for header in set_cookie_headers:
            parcalar = [p.strip() for p in header.split(";")]
            isim_deger = parcalar[0].split("=", 1)
            cerez_adi = isim_deger[0]
            bayraklar = [p.lower() for p in parcalar[1:]]

            eksikler = []
            if "httponly" not in bayraklar:
                eksikler.append("HttpOnly")
            if "secure" not in bayraklar:
                eksikler.append("Secure")
            if not any(b.startswith("samesite") for b in bayraklar):
                eksikler.append("SameSite")

            if eksikler:
                severity = "Yuksek" if "HttpOnly" in eksikler or "Secure" in eksikler else "Orta"
                oneri = f"Eksik bayraklari ({', '.join(eksikler)}) Set-Cookie basligina ekleyin."
            else:
                severity = "Bilgi (Guvenli)"
                oneri = "Tum temel guvenlik bayraklari mevcut."

            rapor["bulgular"].append({
                "cerez_adi": cerez_adi,
                "eksik_bayraklar": eksikler,
                "severity": severity,
                "oneri": oneri
            })

    except Exception as e:
        print(f"[!] Hata olustu: {e}")

    return rapor

if __name__ == "__main__":
    PORT = 8080
    yerel_url = f"http://127.0.0.1:{PORT}"

    t = threading.Thread(target=sunucuyu_baslat, args=(PORT,), daemon=True)
    t.start()
    time.sleep(0.5)

    girilen_url = input(f"Analiz edilecek URL (Enter'a basarsan yerel sunucu '{yerel_url}' taranir): ").strip()
    hedef_url = girilen_url if girilen_url else yerel_url

    sonuc = cerez_analiz_et(hedef_url)

    cikti_json = json.dumps(sonuc, indent=4, ensure_ascii=False)
    print("\n--- ANALIZ RAPORU ---")
    print(cikti_json)

    dosya_adi = "250401035_cerez_raporu.json"
    with open(dosya_adi, "w", encoding="utf-8") as f:
        f.write(cikti_json)

    print(f"\n[+] Rapor '{dosya_adi}' dosyasina kaydedildi.")
