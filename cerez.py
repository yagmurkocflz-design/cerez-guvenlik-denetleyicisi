import requests
import json
from datetime import datetime

def cerezleri_denetle(hedef_url):
    rapor = {
        "hedef_url": hedef_url,
        "tarama_zamani": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "toplam_cerez": 0,
        "bulgular": []
    }

    try:
        yanit = requests.get(hedef_url, timeout=10)
    except requests.exceptions.RequestException as hata:
        rapor["hata"] = str(hata)
        return rapor

    cerezler = yanit.cookies
    rapor["toplam_cerez"] = len(cerezler)

    for cerez in cerezler:
        eksik_bayraklar = []
        ozellikler = [k.lower() for k in cerez._rest.keys()]

        if not cerez.secure:
            eksik_bayraklar.append("Secure")

        if "httponly" not in ozellikler:
            eksik_bayraklar.append("HttpOnly")

        if len(eksik_bayraklar) == 2:
            severity = "High"
            oneri = "Cerez hem HTTPS disinda gonderilebilir hem de JavaScript ile okunabilir. Set-Cookie basligina HttpOnly ve Secure bayraklarini ekleyin."
        elif "HttpOnly" in eksik_bayraklar:
            severity = "Medium"
            oneri = "XSS saldirisinda cerez document.cookie ile calinabilir. Set-Cookie basligina HttpOnly bayragini ekleyin."
        elif "Secure" in eksik_bayraklar:
            severity = "Medium"
            oneri = "Cerez sifresiz HTTP uzerinden iletilerek dinlenebilir. Set-Cookie basligina Secure bayragini ekleyin."
        else:
            severity = "Low"
            oneri = "HttpOnly ve Secure bayraklari mevcut. Ek olarak SameSite bayragi da kontrol edilmelidir."

        bulgu = {
            "cerez_adi": cerez.name,
            "secure_var_mi": cerez.secure,
            "httponly_var_mi": "httponly" in ozellikler,
            "eksik_bayraklar": eksik_bayraklar,
            "severity": severity,
            "oneri": oneri
        }
        rapor["bulgular"].append(bulgu)

    return rapor

def main():
    hedef_url = input("Test URL adresini girin (izole lab): ").strip()
    sonuc = cerezleri_denetle(hedef_url)

    dosya_adi = "cerez_raporu.json"
    with open(dosya_adi, "w", encoding="utf-8") as dosya:
        json.dump(sonuc, dosya, ensure_ascii=False, indent=4)

    print("Analiz tamamlandi. Sonuc kaydedildi:", dosya_adi)

if __name__ == "__main__":
    main()
