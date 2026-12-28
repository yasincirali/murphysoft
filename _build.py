"""
Site üreteci: legal/<uygulama>/<sayfa>.md -> <uygulama>/<sayfa>/index.html (GitHub Pages, main kökü).

Çalıştırma (repo kökünden): python3 _build.py

Neden böyle (2026-11-07, yasin: stüdyo alanı murphysoft.app):
- Tek kaynak md'dir; HTML elle düzenlenmez. Metin değişince md'deki "Sürüm" artar, betik koşulur, ikisi aynı commit'e girer.
  Her sayfaya kaynak md'nin sha256'sı gömülür (`kaynak-sha256`): md değişip betik koşulmadıysa fark görünür.
- Adresler klasör biçiminde (/birdie-smash/privacy/): mağazaya verilen link uzantısız ve kısa kalır.
- Dış kaynak yok (yazı tipi, betik, analitik): gizlilik sayfası okuyanın IP'sini kimseye götürmesin.
- Tasarım (2026-12-29): alt sayfalar ana sayfanın renk ve yazı ailesinden, tek stil assets/site.css. Ürün sayfaları
  (/<uygulama>/ ve /<uygulama>/tr/) ana sayfadaki sahneden üretilir; 404.html elle yazılır, yalnız <style> bloğu yenilenir.
- Birdie'nin yasal metni önceden birdie-smash reposunda (legal/, docs/) duruyordu; kaynak artık burası, eski sayfalar buraya yönlenir.
"""
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEGAL = ROOT / "legal"

# kaynak (uygulama/sayfa.md) -> dil
DIL = {"privacy": "en", "support": "en", "gizlilik": "tr", "destek": "tr",
       # Harçlıklarım'ın mağaza dilleri (2026-11-10): metin piggy-crew/legal'den buraya taşındı.
       "datenschutz": "de", "privacidad": "es", "confidentialite": "fr", "privacidade": "pt"}

CSS = (ROOT / "assets" / "site.css").read_text(encoding="utf-8").strip()

# Elle yazılan ama stili site.css'ten gelen sayfalar. Ana sayfa listede YOK: stili kendi içinde; buraya eklenirse
# betik o stili ezer. Ürün sayfaları da burada değil: onları urun_sayfalari() üretir.
EL_SAYFALARI = ["404.html"]

# Logo (2026-11-11, yasin: "Kayan y"): yazının içindeki y 13 derece kaymış durur. Alt sayfalarda da yazının kendisi.
MARKA = '<a href="{ev}" class="marka" aria-label="{ad}">Murph<b>y</b>soft</a>'


def kafa(dil: str, yol: str, baslik: str, ek: str = "") -> str:
    """Üretilen her sayfanın ortak <head> bölümü."""
    return f"""<!doctype html>
<html lang="{dil}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f0eadc" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#17150f" media="(prefers-color-scheme: dark)">
{ek}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml">
<link rel="manifest" href="/site.webmanifest">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="canonical" href="https://murphysoft.app{yol}">
<link rel="preload" href="/assets/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>
<title>{html.escape(baslik)}</title>
<style>
{CSS}
</style>
</head>
"""

# Uygulama klasörü -> görünen ad (yasal sayfanın üst şeridinde uygulama sayfasına dönüş).
# coverline ve pocket-money (2026-11-10): mağazadaki gizlilik bağlantısı GitHub dosyasıydı (Rafım) ya da hiç yoktu
# (Harçlıklarım, Kids kategorisinde zorunlu); metin buraya taşındı, iletişim support@murphysoft.app oldu.
UYGULAMA_ADI = {"birdie-smash": "Birdie Smash", "coverline": "Coverline", "pocket-money": "My Pocket Money",
                "tennis-smash": "Tennis Smash", "padel-smash": "Padel Smash"}

# Türkçe sayfalarda görünen ad (Rafım ve Harçlıklarım Türkiye'de başka adla çıkıyor).
UYGULAMA_ADI_TR = {**UYGULAMA_ADI, "coverline": "Rafım", "pocket-money": "Harçlıklarım"}

# Henüz duyurulmayan uygulamalar: sayfaları açılır (App Store iki adresi ister) ama noindex taşır ve sitemap'e girmez.
# Tennis Smash 2026-12-29'da duyuruldu (yasin: "tennis smash ve padeli murphysoft'a eklememiz lazım"), liste boş.
DUYURULMADI = set()

# Harçlıklarım'ın öteki dillerdeki gizlilik metinleri (mağaza dilleri).
EK_DILLER = {"pocket-money": [("datenschutz", "de", "Datenschutzerklärung", "Deutsch"), ("privacidad", "es", "Política de privacidad", "Español"),
                              ("confidentialite", "fr", "Politique de confidentialité", "Français"), ("privacidade", "pt", "Política de privacidade", "Português")]}

# iPhone'da Safari üstte App Store şeridi gösterir (yalnız yayındaki uygulama).
APP_STORE_ID = {"birdie-smash": "6824684283"}


def satir_ici(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r'(?<![\w.:/"])([\w.+-]+@murphysoft\.app)', r'<a href="mailto:\1">\1</a>', s)
    return s


def donustur(md: str):
    baslik, parcalar, paragraf, liste = "", [], [], []
    sirali = False  # "1. " ile başlayan liste <ol> olur (Rafım/Harçlıklarım metinleri numaralı).

    def bosalt():
        if paragraf:
            metin = " ".join(paragraf)
            sinif = ' class="surum"' if re.match(r"^(Sürüm|Version|Versión|Versão)\b", metin) else ""
            parcalar.append(f"<p{sinif}>{satir_ici(metin)}</p>")
            paragraf.clear()
        if liste:
            etiket = "ol" if sirali else "ul"
            parcalar.append(f"<{etiket}>" + "".join(f"<li>{satir_ici(x)}</li>" for x in liste) + f"</{etiket}>")
            liste.clear()

    for satir in md.splitlines():
        t = satir.strip()
        if not t:
            bosalt()
        elif t.startswith("# "):
            bosalt(); baslik = t[2:].strip(); parcalar.append(f"<h1>{satir_ici(baslik)}</h1>")
        elif t.startswith("## "):
            bosalt(); parcalar.append(f"<h2>{satir_ici(t[3:].strip())}</h2>")
        elif t.startswith("- ") or re.match(r"^\d+\. ", t):
            yeni_sirali = not t.startswith("- ")
            if paragraf or (liste and yeni_sirali != sirali): bosalt()
            sirali = yeni_sirali
            liste.append(re.sub(r"^(- |\d+\. )", "", t).strip())
        elif liste:
            liste[-1] += " " + t
        else:
            paragraf.append(t)
    bosalt()
    return baslik, "\n".join(parcalar)


def main() -> None:
    for kaynak in sorted(LEGAL.glob("*/*.md")):
        uyg, sayfa = kaynak.parent.name, kaynak.stem
        md = kaynak.read_text(encoding="utf-8").lstrip("﻿").replace("\r\n", "\n").rstrip() + "\n"
        ozet = hashlib.sha256(md.encode("utf-8")).hexdigest()
        baslik, govde = donustur(md)
        dil = DIL.get(sayfa, "en")
        turkce = dil == "tr"
        ad = (UYGULAMA_ADI_TR if turkce else UYGULAMA_ADI).get(uyg, uyg)
        robots = '<meta name="robots" content="noindex">\n' if uyg in DUYURULMADI else ""
        marka = MARKA.format(ev="/tr/" if turkce else "/", ad="Murphysoft ana sayfa" if turkce else "Murphysoft home")
        cikti = ROOT / uyg / sayfa / "index.html"
        cikti.parent.mkdir(parents=True, exist_ok=True)
        cikti.write_text(kafa(dil, f"/{uyg}/{sayfa}/", f"{baslik} · Murphysoft", f'<meta name="kaynak-sha256" content="{ozet}">\n{robots}') + f"""<body>
<!-- legal/{uyg}/{sayfa}.md kaynağından _build.py ile üretildi; elle düzenleme. -->
<header class="ust kap">{marka}<nav aria-label="Site"><a href="/{uyg}/{"tr/" if turkce else ""}">{html.escape(ad)}</a></nav></header>
<main class="kap metin">
{govde}
</main>
<footer class="kap">© 2026 Murphysoft · <a href="mailto:support@murphysoft.app">support@murphysoft.app</a></footer>
</body>
</html>
""", encoding="utf-8")
        print(f"{kaynak.relative_to(ROOT)} -> {cikti.relative_to(ROOT)} ({ozet[:12]})")

    ana_sayfa()
    urun_sayfalari()
    sitemap_yaz()

    for yol in EL_SAYFALARI:
        dosya = ROOT / yol
        metin = dosya.read_text(encoding="utf-8")
        yeni = re.sub(r"<style>.*?</style>", lambda _: f"<style>\n{CSS}\n</style>", metin, count=1, flags=re.S)
        if yeni != metin:
            dosya.write_text(yeni, encoding="utf-8")
        print(f"{yol}: stil yenilendi")


# Ana sayfa (2026-12-29): _ana.tmpl şablonu + _uygulamalar/uygulamalar.json -> index.html (İngilizce) ve tr/index.html (Türkçe).
# Uygulamaya ait her metin json'da iki dilde durur; şablondaki sabit metinlerin Türkçesi aşağıdaki çiftlerdir. Çiftin
# İngilizcesi şablonda bulunmazsa betik durur: yarı çevrilmiş sayfa yayına çıkmaz.
# YENİ UYGULAMA: json'a bir kayıt, _uygulamalar/<kimlik>.svg (sahne dekoru, boş olabilir), assets/apps/<ikon>-{600,800}.webp,
# assets/shots/ altında üç ekran, legal/<klasor>/ metinleri. Sıra, karo genişliği, ikon yığını ve ürün sayfası kendiliğinden gelir.
UYGULAMALAR = json.loads((ROOT / "_uygulamalar" / "uygulamalar.json").read_text(encoding="utf-8"))

TR = [
    ('<html lang="en"', '<html lang="tr"'),
    ("Murphysoft is an independent studio making small games and apps: ", "Murphysoft küçük oyunlar ve uygulamalar yapan bağımsız bir stüdyodur: "),
    ('content="Whatever can go wrong, we test first. Small games and apps that respect your time and your privacy."',
     'content="Ters gidebilecek ne varsa önce biz deneriz. Zamanına ve gizliliğine saygılı küçük oyunlar ve uygulamalar."'),
    ('<meta property="og:url" content="https://murphysoft.app/">', '<meta property="og:url" content="https://murphysoft.app/tr/">'),
    ("Murphysoft wordmark with the icons of its apps", "Murphysoft yazısı ve uygulamalarının ikonları"),
    ('<link rel="canonical" href="https://murphysoft.app/">', '<link rel="canonical" href="https://murphysoft.app/tr/">'),
    ("Murphysoft · Small games and apps, tested first", "Murphysoft · Önce denenmiş küçük oyunlar ve uygulamalar"),
    ('type="font/woff2" crossorigin>\n<title>', 'type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/bricolage-latin-ext.woff2" as="font" type="font/woff2" crossorigin>\n<title>'),
    (">Skip to the apps</a>", ">Uygulamalara geç</a>"),
    ('<a href="#apps">Apps</a><a href="#contact">Contact</a><a href="/tr/" lang="tr" hreflang="tr" aria-label="TR: Türkçe">TR</a>',
     '<a href="#apps">Uygulamalar</a><a href="#contact">İletişim</a><a href="/" lang="en" hreflang="en" aria-label="EN: English">EN</a>'),
    ("<h1>Whatever can go wrong, we test first.</h1>", "<h1>Ters gidebilecek ne varsa önce biz deneriz.</h1>"),
    ("An independent studio making small games and apps that respect your time and your privacy.",
     "Zamanına ve gizliliğine saygılı küçük oyunlar ve uygulamalar yapan bağımsız bir stüdyo."),
    (">See the apps</a>", ">Uygulamaları gör</a>"),
    (">Shake it</button>", ">Salla</button>"),
    (">Grab an icon and throw it.</p>", ">Bir ikonu tut, fırlat.</p>"),
    ('aria-label="Fix the letter y"', 'aria-label="y harfini düzelt"'),
    ("<span>On the way</span>", "<span>Yoldakiler</span>"),
    ("<b>More are coming</b><span>Each new game or app gets its own tile here, and its icon joins the pile at the top.</span>",
     "<b>Yenileri geliyor</b><span>Her yeni oyun ya da uygulama burada kendi karosunu alır, ikonu da en üstteki yığına düşer.</span>"),
    ('<span class="satir"><span>When things</span></span><span class="satir" style="--g:.08s"><span>go wrong</span></span>',
     '<span class="satir"><span>İşler ters</span></span><span class="satir" style="--g:.08s"><span>gidince</span></span>'),
    ("A price source stops responding", "Fiyat kaynağı yanıt vermez"),
    ("Sandık leaves that point off the chart. No number is ever made up.", "Sandık o noktayı grafiğe koymaz. Hiçbir sayı uydurulmaz."),
    ("Someone signs in on another phone", "Biri başka telefondan giriş yapar"),
    ("Sandık sends a code to your email and the old session closes.", "Sandık e-postana bir kod yollar, eski oturum kapanır."),
    ("You don’t want another account", "Bir hesap daha açmak istemezsin"),
    ("Birdie Smash needs no account. Your progress stays with you.", "Birdie Smash hesap istemez. İlerlemen sende kalır."),
    ("You lose your signal", "Telefonun çekmez"),
    ("Tennis Smash keeps going. Only live matches need the internet.", "Tennis Smash sürer. İnternet yalnız canlı maçta gerekir."),
    ("The same pair beats you twice in a row", "Aynı çifte üst üste iki kez yenilirsin"),
    ("In Padel Smash they ease off a little, and the screen tells you so.", "Padel Smash’te rakip biraz daha sakin oynar, ekranda da bunu yazar."),
    ("A child is holding the phone", "Telefon bir çocuğun elinde"),
    ("My Pocket Money shows no ads and tracks nothing.", "Harçlıklarım reklam göstermez, hiçbir şeyi takip etmez."),
    ("<span>Write to us</span>", "<span>Bize yaz</span>"),
    ("Questions, bug reports or ideas for any of our apps. We read every message and usually reply within two days.",
     "Uygulamalarımızla ilgili soru, hata bildirimi ya da fikir. Her mesajı okuruz, genellikle iki gün içinde yanıtlarız."),
    (">Copy the address</button>", ">Adresi kopyala</button>"),
    ('aria-label="Legal"', 'aria-label="Yasal"'),
    ("'Nice throw. It landed, we checked.'", "'Güzel atış. İndi, baktık.'"),
    ("'Fixed. We had tested that first.'", "'Düzeldi. Önce biz denemiştik.'"),
    ("'Reduce Motion is on, so nothing moved. We tested that too.'", "'Hareketi azalt açık, hiçbir şey oynamadı. Bunu da denedik.'"),
    ("'Shaken. Everything still works.'", "'Salladık. Her şey hâlâ çalışıyor.'"),
    ("'Rally ' + n", "'Ralli ' + n"),
    ("'40–0', 'Game!'", "'40–0', 'Oyun!'"),
    ("'Off the glass: ' + n", "'Camdan dönen: ' + n"),
    ("'Coins in the jar: ' + n", "'Kumbaradaki para: ' + n"),
    ("['Return window: checked', 'Warranty: checked', 'Receipt: safe']", "['İade süresi: baktık', 'Garanti: baktık', 'Fiş: yerinde']"),
    ("['Gold', 'Funds', 'Stocks', 'Currencies']", "['Altın', 'Fon', 'Hisse', 'Döviz']"),
    ("(tur === 1 ? ' orbit' : ' orbits')", "' tur'"),
    ("'Launched'", "'Fırlatıldı'"),
    ("kopya.textContent = 'Copied'", "kopya.textContent = 'Kopyalandı'"),
    ("kopya.textContent = 'Copy the address'", "kopya.textContent = 'Adresi kopyala'"),
    ("'Selected, now copy'", "'Seçildi, şimdi kopyala'"),
]
# Sandık'ın gizlilik metni kendi reposunda durur; Kepler Drift'in henüz yok.
YASAL_DIS = {"sandik": {"en": "https://yasincirali.github.io/sandikapp/privacy-en/", "tr": "https://yasincirali.github.io/sandikapp/privacy/"}}
SAYFA = {"en": "About {ad}", "tr": "{ad} sayfası"}


def sayfa_yolu(u: dict, dil: str) -> str:
    return f"/{u['klasor']}/{'tr/' if dil == 'tr' else ''}" if u["klasor"] else ""


def ikon(u: dict, boyut: str) -> str:
    i = u["ikon"]
    return (f'<img src="/assets/apps/{i}-600.webp" srcset="/assets/apps/{i}-600.webp 600w, /assets/apps/{i}-800.webp 800w" sizes="{boyut}" '
            f'alt="" width="600" height="600" loading="lazy" decoding="async"')


def dugmeler(u: dict, dil: str) -> str:
    d = [f'<a class="btn{" ince" if n else ""}" href="{a}">{m}</a>' for n, (m, a) in enumerate(u["magaza"])]
    if u["klasor"]:
        d.append(f'<a class="btn ince" href="{sayfa_yolu(u, dil)}">{SAYFA[dil].format(ad=u[dil]["ad"])}</a>')
    return "".join(d)


def karo_enleri(n: int):
    """Karo genişlikleri: masaüstünde 6 sütun (geniş ve dar satırlar dönüşümlü), dar ekranda ikişerli. Satır yarım kalmaz."""
    masa, kalip = [], [[4, 2], [2, 2, 2], [2, 4], [2, 2, 2]]
    s = 0
    while len(masa) < n:
        k, kalan = kalip[s % 4], n - len(masa)
        masa += k if kalan >= len(k) else ([6] if kalan == 1 else [3, 3])
        s += 1
    dar, i = [], 0
    while i < n:
        if masa[i] >= 4 or i + 1 == n or masa[i + 1] >= 4:
            dar.append(6); i += 1
        else:
            dar += [3, 3]; i += 2
    return list(zip(masa, dar))


def ana_sayfa() -> None:
    sablon = (ROOT / "_ana.tmpl").read_text(encoding="utf-8")
    for dil, cikti in (("en", ROOT / "index.html"), ("tr", ROOT / "tr" / "index.html")):
        s = sablon
        if dil == "tr":
            for en, tr in TR:
                if en not in s:
                    raise SystemExit(f"tr/index.html: _ana.tmpl içinde bulunamadı, çeviri çiftini güncelle: {en[:70]!r}")
                s = s.replace(en, tr)
        adlar = [u[dil]["ad"] for u in UYGULAMALAR]
        dusen = "".join(f'<a class="top ik" href="#{u["kimlik"]}" aria-label="{u[dil]["ad"]}" draggable="false"><img src="/assets/apps/{u["ikon"]}-600.webp" alt="" width="600" height="600" draggable="false"></a>' for u in UYGULAMALAR)
        sahne = []
        for u in [x for x in UYGULAMALAR if x["vitrin"]]:
            m = u[dil]
            tel = "".join(f'<img class="tel{" acik" if n == 0 else ""}" src="{a}" alt="{b}" width="520" height="1127" loading="lazy" decoding="async">' for n, (a, b) in enumerate(m["ekranlar"]))
            li = "".join(f'<li{" class=acik" if n == 0 else ""}><b>{a}</b> {b}</li>' for n, (a, b) in enumerate(m["yapar"]))
            chart = CHART if u["kimlik"] == "sandik" else ""
            sahne.append(f"""    <section class="sahne" id="{u['kimlik']}" data-c="{u['renk']}" data-oyun="{u['kimlik']}" style="--c:{u['renk']}" aria-labelledby="{u['kimlik']}-ad">
      <div class="ic">{dekor(u)}{chart}<p class="dev" aria-hidden="true">{m['ad']}</p>
        <div class="bilgi"><button class="tus" type="button" aria-label="{m['dokun']}">{ikon(u, "124px")} style="view-transition-name:ik-{u['kimlik']}"></button><span class="durum">{m['durum']}</span> <span class="sayac" aria-live="polite"></span>
          <h2 id="{u['kimlik']}-ad">{m['ad']}</h2><p>{m['tanim']}</p><div class="eylem">{dugmeler(u, dil)}</div></div>
        <div class="cihaz"><div class="govde">{tel}</div></div>
        <div class="adimlar"><ul>{li}</ul><div class="eylem">{dugmeler(u, dil)}</div></div>
      </div>
    </section>""")
        oteki = [x for x in UYGULAMALAR if not x["vitrin"]]
        karo = []
        for u, (en1, en2) in zip(oteki, karo_enleri(len(oteki))):
            m, yol = u[dil], sayfa_yolu(u, dil)
            ad = f'<a href="{yol}">{m["ad"]}</a>' if yol else m["ad"]
            tel = "".join(f'<img class="tel" src="{a}" alt="{b}" width="520" height="1127" loading="lazy" decoding="async">' for a, b in m["ekranlar"][:2])
            sinif = (" gen" if en1 >= 4 else "") + (" tek" if en2 == 6 else "") + (" alt" if u.get("kadraj") == "alt" else "")
            karo.append(f"""      <article class="karo{sinif}" id="{u['kimlik']}" data-tur="{u['tur']}" data-oyun="{u['kimlik']}" style="--c:{u['renk']};--en:{en1};--en2:{en2}">{dekor(u)}<div class="yz"><button class="tus" type="button" aria-label="{m['dokun']}">{ikon(u, "92px")} style="view-transition-name:ik-{u['kimlik']}"></button><span class="durum">{m['durum']}</span><h3>{ad}</h3><p>{m['tanim']}</p></div><span class="sayac" aria-live="polite"></span><div class="teller">{tel}</div></article>""")
        sz = {"en": ("Filter", "All", "Games", "Apps"), "tr": ("Süz", "Hepsi", "Oyunlar", "Uygulamalar")}[dil]
        suz = "" if len(UYGULAMALAR) <= 8 else (f'    <div class="suz" role="group" aria-label="{sz[0]}"><button type="button" aria-pressed="true" data-s="hep">{sz[1]}</button>'
               f'<button type="button" aria-pressed="false" data-s="oyun">{sz[2]}</button><button type="button" aria-pressed="false" data-s="uyg">{sz[3]}</button></div>')
        yasal = []
        for u in UYGULAMALAR:
            adr = YASAL_DIS.get(u["kimlik"], {}).get(dil) or (f"/{u['klasor']}/{'gizlilik' if dil == 'tr' else 'privacy'}/" if u["klasor"] else "")
            if adr:
                yasal.append(f'    <a href="{adr}">{u[dil]["ad"]} {"gizlilik" if dil == "tr" else "privacy"}</a>')
        adres = "".join(f'<i style="--i:{n}">{h}</i>' for n, h in enumerate("support@murphysoft.app"))
        for ad_, deger in (("adlar", ", ".join(adlar[:-1]) + (" ve " if dil == "tr" else " and ") + adlar[-1]), ("dusenler", dusen), ("sahneler", "\n".join(sahne)),
                           ("suzgec", suz), ("karolar", "\n".join(karo)), ("yasal", "\n".join(yasal)), ("adres", adres)):
            if "{{" + ad_ + "}}" not in s:
                raise SystemExit(f"_ana.tmpl: {{{{{ad_}}}}} yeri yok")
            s = s.replace("{{" + ad_ + "}}", deger)
        s = s.replace("<body>", "<body>\n<!-- _ana.tmpl ve _uygulamalar/ kaynağından _build.py ile üretildi; elle düzenleme. -->", 1)
        cikti.parent.mkdir(exist_ok=True)
        cikti.write_text(s, encoding="utf-8")
        print(f"_ana.tmpl -> {cikti.relative_to(ROOT)} ({len(UYGULAMALAR)} uygulama)")


# Sandık'ın sahnesinde kaydırdıkça çizilen portföy (düz) ve enflasyon (noktalı) çizgisi.
CHART = ('<svg class="chart" viewBox="0 0 1000 400" preserveAspectRatio="none" aria-hidden="true"><path d="M0 330 C90 320 130 250 220 262 S340 300 420 214 S560 150 640 176 S780 96 860 104 S960 52 1000 40" '
         'fill="none" stroke="#fff" stroke-width="5" vector-effect="non-scaling-stroke"/><path d="M0 350 C200 338 400 312 600 286 S900 236 1000 220" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 10" vector-effect="non-scaling-stroke"/></svg>')


def dekor(u: dict) -> str:
    dosya = ROOT / "_uygulamalar" / f"{u['kimlik']}.svg"
    return dosya.read_text(encoding="utf-8").strip() if dosya.exists() else ""


def urun_sayfalari() -> None:
    """/<uygulama>/ (İngilizce) ve /<uygulama>/tr/ (Türkçe): durum, tanıtım, üç ekran, ne yaptığı, destek ve gizlilik.
    Hepsi _uygulamalar/uygulamalar.json'dan okunur."""
    for u in [x for x in UYGULAMALAR if x["klasor"]]:
        uyg, kimlik, ik = u["klasor"], u["kimlik"], u["ikon"]
        for dil, yol in (("en", f"/{uyg}/"), ("tr", f"/{uyg}/tr/")):
            m, tr = u[dil], dil == "tr"
            ad, tanim, durum = m["ad"], m["tanim"], m["durum"]
            ekran = "\n".join(f'<img src="{a}" width="520" height="1127" loading="lazy" decoding="async" alt="{b}">' for a, b in m["ekranlar"])
            ekran_ad = f"{ad} ekranları" if tr else f"{ad} screens"
            eylem = '<p class="eylem">' + "".join(f'<a class="btn" href="{a}">{n}</a>' for n, a in u["magaza"]) + "</p>\n" if u["magaza"] else ""
            asil = [("destek", "Destek"), ("gizlilik", "Gizlilik Politikası")] if tr else [("support", "Support"), ("privacy", "Privacy Policy")]
            oteki = [("support", "en", "Support", "English"), ("privacy", "en", "Privacy Policy", "English")] if tr else \
                    [("destek", "tr", "Destek", "Türkçe"), ("gizlilik", "tr", "Gizlilik Politikası", "Türkçe")]
            satir = [f'<li><a href="/{uyg}/{k}/">{v}</a></li>' for k, v in asil]
            satir += [f'<li><a href="/{uyg}/{k}/" lang="{d}">{v}<span class="dil">{n}</span></a></li>' for k, d, v, n in oteki + EK_DILLER.get(uyg, [])]
            ek = f'<meta name="description" content="{ad}: {html.escape(tanim)}">\n'
            ek += '<meta name="robots" content="noindex">\n' if uyg in DUYURULMADI else ""
            ek += f'<meta name="apple-itunes-app" content="app-id={APP_STORE_ID[uyg]}">\n' if uyg in APP_STORE_ID else ""
            ek += (f'<meta property="og:title" content="{ad} · Murphysoft">\n<meta property="og:description" content="{html.escape(tanim)}">\n'
                   f'<meta property="og:type" content="website">\n<meta property="og:url" content="https://murphysoft.app{yol}">\n'
                   f'<meta property="og:image" content="https://murphysoft.app/assets/og.png">\n'
                   f'<link rel="alternate" hreflang="en" href="https://murphysoft.app/{uyg}/">\n<link rel="alternate" hreflang="tr" href="https://murphysoft.app/{uyg}/tr/">\n'
                   f'<link rel="alternate" hreflang="x-default" href="https://murphysoft.app/{uyg}/">\n')
            ana = "/tr/" if tr else "/"
            marka = MARKA.format(ev=ana, ad="Murphysoft ana sayfa" if tr else "Murphysoft home")
            dil_bag = f'<a href="/{uyg}/" lang="en" hreflang="en" aria-label="EN: English">EN</a>' if tr else f'<a href="/{uyg}/tr/" lang="tr" hreflang="tr" aria-label="TR: Türkçe">TR</a>'
            cikti = ROOT / uyg / ("tr/index.html" if tr else "index.html")
            cikti.parent.mkdir(parents=True, exist_ok=True)
            cikti.write_text(kafa(dil, yol, f"{ad} · Murphysoft", ek) + f"""<body>
<!-- _uygulamalar/uygulamalar.json kaynağından _build.py ile üretildi; elle düzenleme. -->
<header class="ust kap genis">{marka}<nav aria-label="Site"><a href="{ana}#apps">{"Uygulamalar" if tr else "Apps"}</a><a href="{ana}#contact">{"İletişim" if tr else "Contact"}</a>{dil_bag}</nav></header>
<main class="kap genis">
<div class="urun-bas"><img class="ikon" src="/assets/apps/{ik}-600.webp" alt="" width="600" height="600" style="view-transition-name:ik-{kimlik}"><div><p class="durum">{durum}</p><h1>{ad}</h1></div></div>
<p class="giris">{tanim}</p>
{eylem}<div class="ekranlar" tabindex="0" role="group" aria-label="{ekran_ad}">
{ekran}
</div>
<div class="iki">
<div>
<h2>{m["nasil"]}</h2>
<ul class="yapar">{"".join(f"<li><b>{a}</b> {b}</li>" for a, b in m["yapar"])}</ul>
</div>
<dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in m["tablo"])}</dl>
</div>
<ul class="satirlar">
{chr(10).join(satir)}
</ul>
</main>
<footer class="kap genis">© 2026 Murphysoft · <a href="mailto:support@murphysoft.app">support@murphysoft.app</a></footer>
</body>
</html>
""", encoding="utf-8")
            print(f"uygulamalar.json#{kimlik} -> {cikti.relative_to(ROOT)}")


def sitemap_yaz() -> None:
    """sitemap.xml her koşuda klasörlerden yeniden yazılır (2026-11-10): yeni uygulama ya da dil eklenince elle
    güncellemeyi unutmak mümkün olmasın. 404 ve eski yönlendirme sayfaları (noindex) girmez."""
    sayfalar = ["/"]
    for dosya in sorted(ROOT.glob("*/**/index.html")):
        rel = dosya.parent.relative_to(ROOT).as_posix()
        if rel.startswith(("assets", "legal", ".")) or 'name="robots" content="noindex' in dosya.read_text(encoding="utf-8"):
            continue
        sayfalar.append(f"/{rel}/")
    satirlar = "".join(f"  <url><loc>https://murphysoft.app{s}</loc></url>\n" for s in sayfalar)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + satirlar + "</urlset>\n", encoding="utf-8")
    print(f"sitemap.xml: {len(sayfalar)} adres")


if __name__ == "__main__":
    main()
