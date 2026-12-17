# Merkez Bankasi (TCMB) gunluk kurlarini kur.json dosyasina yazar. Gizli bilgi icermez.
import json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET

def indir(u):
    for i in range(4):
        try:
            q = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (atolye kur)"})
            return urllib.request.urlopen(q, timeout=30).read()
        except Exception as e:
            print("deneme", i + 1, e)
            if i == 3: sys.exit("TCMB'ye ulasilamadi")
            time.sleep(15 * (i + 1))

def coz(x):
    k = ET.fromstring(x)
    g, a, y = k.get("Tarih").split(".")
    assert re.fullmatch(r"\d{4}-\d\d-\d\d", f"{y}-{a}-{g}")
    s = {}
    for c in k.iter("Currency"):
        p = c.get("CurrencyCode")
        if p in ("EUR", "USD", "GBP", "SEK"):
            b = float(c.findtext("Unit"))
            al, sa = float(c.findtext("ForexBuying")) / b, float(c.findtext("ForexSelling")) / b
            assert 0.1 < al <= sa < 10000 and sa / al < 1.1, p
            s[p] = {"a": round(al, 6), "s": round(sa, 6)}
    assert len(s) == 4, "eksik kur"
    return {"tarih": f"{y}-{a}-{g}", "kaynak": "TCMB", "kur": s}

if __name__ == "__main__":
    v = coz(open(sys.argv[1], "rb").read() if len(sys.argv) > 1 else indir("https://www.tcmb.gov.tr/kurlar/today.xml"))
    open("kur.json", "w").write(json.dumps(v, sort_keys=True) + "\n")
    print(v)
