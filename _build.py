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

# Ürün sayfaları: klasör -> ana sayfadaki sahne kimliği ve ikon adı. Metin, ekranlar ve durum ana sayfadan okunur
# (urun_sayfalari); ana sayfa değişince ürün sayfası da değişir, iki yerde ayrı metin tutulmaz.
URUNLER = {"birdie-smash": ("birdie", "birdie-smash"), "tennis-smash": ("tennis", "tennis-smash"),
           "padel-smash": ("padel", "padel-smash"), "pocket-money": ("harclik", "harcliklarim"),
           "coverline": ("rafim", "coverline")}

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

    ana_sayfa_tr()
    urun_sayfalari()
    sitemap_yaz()

    for yol in EL_SAYFALARI:
        dosya = ROOT / yol
        metin = dosya.read_text(encoding="utf-8")
        yeni = re.sub(r"<style>.*?</style>", lambda _: f"<style>\n{CSS}\n</style>", metin, count=1, flags=re.S)
        if yeni != metin:
            dosya.write_text(yeni, encoding="utf-8")
        print(f"{yol}: stil yenilendi")


# Ana sayfanın Türkçesi (yasin 2026-11-10: "dil seçeneği olsun, default en"). Kaynak index.html'dir; /tr/index.html
# aşağıdaki çiftlerle ondan üretilir, elle düzenlenmez. Her çift kaynakta bulunmak ZORUNDA: İngilizce metin
# değişip çevirisi unutulursa betik burada durur, yarı çevrilmiş sayfa yayına çıkmaz. Sıra önemli (uzun önce).
TR = [
    ('<html lang="en"', '<html lang="tr"'),
    ('content="Murphysoft is an independent studio making small games and apps: Sandık, Birdie Smash, Tennis Smash, Padel Smash, My Pocket Money, Coverline and Kepler Drift."',
     'content="Murphysoft küçük oyunlar ve uygulamalar yapan bağımsız bir stüdyodur: Sandık, Birdie Smash, Tennis Smash, Padel Smash, Harçlıklarım, Rafım ve Kepler Drift."'),
    ('content="Whatever can go wrong, we test first. Small games and apps that respect your time and your privacy."',
     'content="Ters gidebilecek ne varsa önce biz deneriz. Zamanına ve gizliliğine saygılı küçük oyunlar ve uygulamalar."'),
    ('<meta property="og:url" content="https://murphysoft.app/">', '<meta property="og:url" content="https://murphysoft.app/tr/">'),
    ('content="Murphysoft wordmark with the icons of its seven apps"', 'content="Murphysoft yazısı ve yedi uygulamasının ikonları"'),
    ('<link rel="canonical" href="https://murphysoft.app/">', '<link rel="canonical" href="https://murphysoft.app/tr/">'),
    ('<a class="skip" href="#sandik">Skip to the apps</a>',
     '<a class="skip" href="#sandik">Uygulamalara geç</a>'),
    ('<a class="lang" href="/tr/" lang="tr" hreflang="tr" aria-label="TR: Türkçe">TR</a>',
     '<a class="lang" href="/" lang="en" hreflang="en" aria-label="EN: English">EN</a>'),
    ('<h1>Whatever can go wrong, we test first.</h1>',
     '<h1>Ters gidebilecek ne varsa önce biz deneriz.</h1>'),
    ('An independent studio making small games and apps that respect your time and your privacy.',
     'Zamanına ve gizliliğine saygılı küçük oyunlar ve uygulamalar yapan bağımsız bir stüdyo.'),
    ('The y has slipped. Tap it to fix it.',
     'y harfi yerinden oynamış. Dokun, düzelt.'),
    ('>See the apps</a>',
     '>Uygulamaları gör</a>'),
    ('type="button">Break something</button>',
     'type="button">Bir şeyi boz</button>'),
    ('aria-label="Sandık icon"',
     'aria-label="Sandık ikonu"'),
    ('Live · iPhone and Android',
     'Yayında · iPhone ve Android'),
    ('Your whole portfolio on one screen. Stocks, funds, gold and currencies in Türkiye, measured against inflation.',
     'Bütün portföyün tek ekranda. Hisse, fon, altın ve döviz; enflasyona karşı ölçülür.'),
    ('As you scroll, the solid line is the portfolio, <b>the dotted line is inflation</b>.',
     'Kaydırdıkça çizilen düz çizgi portföy, <b>noktalı çizgi enflasyon</b>.'),
    ('aria-label="Birdie Smash icon: tap to hit the shuttle"',
     'aria-label="Birdie Smash ikonu: dokun, topa vur"'),
    ('Live · iPhone and iPad',
     'Yayında · iPhone ve iPad'),
    ('Coming soon · iPhone and iPad',
     'Yakında · iPhone ve iPad'),
    ('In development · iPhone and iPad',
     'Geliştiriliyor · iPhone ve iPad'),
    ('Arcade badminton. Swipe to hit, time your smash and climb the career. No account needed.',
     'Arcade badminton. Kaydırarak vur, smacı zamanla, kariyerde yüksel. Hesap gerekmez.'),
    ('Tap the icon to hit the shuttle.',
     'İkona dokun, topa vur.'),
    ('href="/birdie-smash/">About Birdie Smash</a>',
     'href="/birdie-smash/tr/">Birdie Smash sayfası</a>'),
    ('<title>Murphysoft · Small games and apps, tested first</title>',
     '<title>Murphysoft · Önce denenmiş küçük oyunlar ve uygulamalar</title>'),
    ('<link rel="preload" href="/assets/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>',
     '<link rel="preload" href="/assets/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/bricolage-latin-ext.woff2" as="font" type="font/woff2" crossorigin>'),
    ('aria-label="Fix the letter y"',
     'aria-label="y harfini düzelt"'),
    # Tennis Smash ve Padel Smash (yasin 2026-12-28: "tennis smash ve padeli murphysoft'a eklememiz lazım").
    ('aria-label="Tennis Smash icon: tap to serve"',
     'aria-label="Tennis Smash ikonu: dokun, servis at"'),
    ('Arcade tennis with one thumb. Your swipe picks the direction, its speed picks the shot. A career match takes a few minutes.',
     'Tek parmakla arcade tenis. Kaydırdığın yön topun yerini, hızın vuruşu seçer. Bir kariyer maçı birkaç dakika sürer.'),
    ('Tap the icon to serve.',
     'İkona dokun, servis at.'),
    ('href="/tennis-smash/">About Tennis Smash</a>',
     'href="/tennis-smash/tr/">Tennis Smash sayfası</a>'),
    ('How Tennis Smash plays',
     'Tennis Smash nasıl oynanır'),
    ('Tennis Smash screens',
     'Tennis Smash ekranları'),
    ('/assets/shots/tennis-en-',
     '/assets/shots/tennis-tr-'),
    ('Tennis Smash match on clay, seen from above the court',
     'Toprak kortta Tennis Smash maçı, kortun üstünden'),
    ('Tennis Smash world tour with trophies and tournaments',
     'Tennis Smash dünya turu: kupalar ve turnuvalar'),
    ('Tennis Smash player screen: choosing a shirt',
     'Tennis Smash oyuncu ekranı: forma seçimi'),
    ('<b>Every shot is yours.</b> Topspin, flat, slice, drop shot, lob, volley and smash. No luck is added to where your ball goes.',
     '<b>Her vuruş senin.</b> Topspin, düz, slice, kısa top, lob, vole ve smaç. Topunun gittiği yere şans karışmaz.'),
    ('<b>A world tour to climb.</b> Seven tournaments on clay, hard court and grass, with 21 named rivals.',
     '<b>Tırmanılacak bir dünya turu.</b> Toprak, sert ve çim kortta yedi turnuva, adıyla tanıdığın 21 rakip.'),
    ('<b>Live matches with friends.</b> Invite a friend through Game Center or share a room code.',
     '<b>Arkadaşınla canlı maç.</b> Game Center’dan davet et ya da oda kodunu paylaş.'),
    ('<dt>Ads</dt><dd>None, and no in-app purchases</dd>',
     '<dt>Reklam</dt><dd>Yok. Uygulama içi satın alma da yok.</dd>'),
    ('aria-label="Padel Smash icon: tap to play the ball off the glass"',
     'aria-label="Padel Smash ikonu: dokun, topu camdan oyna"'),
    ('Doubles padel with one finger. Your partner covers the other side, and a ball off the glass is still in play.',
     'Tek parmakla çiftler padeli. Kortun öbür yanı eşinde, camdan dönen top hâlâ oyunda.'),
    ('Tap the icon to play it off the glass.',
     'İkona dokun, topu camdan oyna.'),
    ('href="/padel-smash/">About Padel Smash</a>',
     'href="/padel-smash/tr/">Padel Smash sayfası</a>'),
    ('How Padel Smash plays',
     'Padel Smash nasıl oynanır'),
    ('Padel Smash screens',
     'Padel Smash ekranları'),
    ('Padel Smash match: four players on a blue court between glass walls',
     'Padel Smash maçı: cam duvarlı mavi kortta dört oyuncu'),
    ('Padel Smash career with its seven steps',
     'Padel Smash kariyeri, yedi basamağıyla'),
    ('Padel Smash character screen: choosing a shirt',
     'Padel Smash karakter ekranı: forma seçimi'),
    ('<b>Six gestures, one finger.</b> Tap, swipe, flick, slow swipe, pull back or draw an arc. Where you stand turns it into a lob, a bandeja or a smash.',
     '<b>Tek parmak, altı hareket.</b> Dokun, kaydır, hızlı fiske at, yavaş kaydır, aşağı çek ya da yay çiz. Bulunduğun yer onu lob, bandeja ya da smaç yapar.'),
    ('<b>As much help as you want.</b> Three levels, from Assisted to Pro. On Assisted the timing ring is wide and there are no bad hits.',
     '<b>İstediğin kadar yardım.</b> Yardımlı’dan Pro’ya üç düzey. Yardımlı’da zamanlama halkası geniştir, kötü vuruş olmaz.'),
    ('<b>Seven steps to the final.</b> From the neighbourhood court to the Grand Final, on five courts and against 21 rival pairs.',
     '<b>Finale yedi basamak.</b> Mahalle kortundan Büyük final’e; beş kort ve 21 rakip çift.'),
    ('<dd>Turkish for now</dd>',
     '<dd>Türkçe</dd>'),
    ('You lose your signal',
     'Telefonun çekmez'),
    ('Tennis Smash keeps going. Only live matches need the internet.',
     'Tennis Smash sürer. İnternet yalnız canlı maçta gerekir.'),
    ('The same pair beats you twice in a row',
     'Aynı çifte üst üste iki kez yenilirsin'),
    ('In Padel Smash they ease off a little, and the screen tells you so.',
     'Padel Smash’te rakip biraz daha sakin oynar, ekranda da bunu yazar.'),
    ('<a href="/tennis-smash/privacy/">Tennis Smash privacy</a>',
     '<a href="/tennis-smash/gizlilik/">Tennis Smash gizlilik</a>'),
    ('<a href="/padel-smash/privacy/">Padel Smash privacy</a>',
     '<a href="/padel-smash/gizlilik/">Padel Smash gizlilik</a>'),
    ("pts = ['15–0', '30–0', '40–0', 'Game!']",
     "pts = ['15–0', '30–0', '40–0', 'Oyun!']"),
    ("out.textContent = 'Off the glass: ' + n;",
     "out.textContent = 'Camdan dönen: ' + n;"),
    ('aria-label="My Pocket Money icon: tap to drop a coin in"',
     'aria-label="Harçlıklarım ikonu: dokun, kumbaraya para at"'),
    ('In development · iPhone',
     'Geliştiriliyor · iPhone'),
    ('<h2>My Pocket Money</h2>',
     '<h2>Harçlıklarım</h2>'),
    ('A piggy bank for kids aged 7 to 15. Four characters grow with their savings. No ads, no tracking.',
     '7–15 yaş çocuklar için kumbara. Dört karakter birikimle birlikte büyür. Reklam yok, takip yok.'),
    ('Tap the jar to drop a coin in.',
     'Kumbaraya dokun, para at.'),
    ('href="/pocket-money/">About My Pocket Money</a>',
     'href="/pocket-money/tr/">Harçlıklarım sayfası</a>'),
    ('<div><span>COVERLINE</span><span>RECEIPT</span></div>',
     '<div><span>RAFIM</span><span>FİŞ</span></div>'),
    ('<span>Data collected</span>',
     '<span>Toplanan veri</span>'),
    ('<span>Ads</span>',
     '<span>Reklam</span>'),
    ('<span>Tracking</span>',
     '<span>Takip</span>'),
    ('<span>Account</span><span>none</span>',
     '<span>Hesap</span><span>yok</span>'),
    ('<span>Server</span><span>none</span>',
     '<span>Sunucu</span><span>yok</span>'),
    ('<span>TOTAL</span><span>0.00</span>',
     '<span>TOPLAM</span><span>0,00</span>'),
    ('aria-label="Coverline icon"',
     'aria-label="Rafım ikonu"'),
    ('<h2>Coverline</h2>',
     '<h2>Rafım</h2>'),
    ('Receipts and warranties in one place. See which of your rights still apply today.',
     'Fişler ve garantiler tek yerde. Hangi hakkının bugün hâlâ geçerli olduğunu gör.'),
    ('The receipt prints as you scroll. <b>Everything we take from you adds up to zero.</b>',
     'Kaydırdıkça fiş uzar. <b>Bizden aldığın her şey sıfır.</b>'),
    ('href="/coverline/">About Coverline</a>',
     'href="/coverline/tr/">Rafım sayfası</a>'),
    ('aria-label="Kepler Drift icon: hold to orbit, release to launch"',
     'aria-label="Kepler Drift ikonu: basılı tut, yörüngede dön; bırak, fırlat"'),
    ('One-finger orbit arcade. Hold to circle a planet, let go to launch, land softly.',
     'Tek parmakla yörünge oyunu. Basılı tut, gezegenin çevresinde dön; bırak, fırla; yumuşak in.'),
    ('Hold the planet, then let go.',
     'Gezegene basılı tut, sonra bırak.'),
    ('<h2>What happens when it goes wrong</h2>',
     '<h2>İşler ters gidince ne olur</h2>'),
    ('A price source stops responding',
     'Fiyat kaynağı yanıt vermez'),
    ('Sandık leaves that point off the chart. No number is ever made up.',
     'Sandık o noktayı grafiğe koymaz. Hiçbir sayı uydurulmaz.'),
    ('Someone signs in on another phone',
     'Biri başka telefondan giriş yapar'),
    ('Sandık sends a code to your email and the old session closes.',
     'Sandık e-postana bir kod yollar, eski oturum kapanır.'),
    ('You don’t want another account',
     'Bir hesap daha açmak istemezsin'),
    ('Birdie Smash needs no account. Your progress stays with you.',
     'Birdie Smash hesap istemez. İlerlemen sende kalır.'),
    ('A child is holding the phone',
     'Telefon bir çocuğun elinde'),
    ('My Pocket Money shows no ads and tracks nothing.',
     'Harçlıklarım reklam göstermez, hiçbir şeyi takip etmez.'),
    ('<h2>Write to us</h2>',
     '<h2>Bize yaz</h2>'),
    ('Questions, bug reports or ideas for any of our apps. We read every message and usually reply within two days.',
     'Uygulamalarımızla ilgili soru, hata bildirimi ya da fikir. Her mesajı okuruz, genellikle iki gün içinde yanıtlarız.'),
    ('type="button">Copy the address</button>',
     'type="button">Adresi kopyala</button>'),
    ('<nav aria-label="Legal">',
     '<nav aria-label="Yasal">'),
    ('<a href="https://yasincirali.github.io/sandikapp/privacy-en/">Sandık privacy</a>',
     '<a href="https://yasincirali.github.io/sandikapp/privacy/">Sandık gizlilik</a>'),
    ('<a href="/birdie-smash/privacy/">Birdie Smash privacy</a>',
     '<a href="/birdie-smash/gizlilik/">Birdie Smash gizlilik</a>'),
    ('<a href="/pocket-money/privacy/">My Pocket Money privacy</a>',
     '<a href="/pocket-money/gizlilik/">Harçlıklarım gizlilik</a>'),
    ('<a href="/coverline/privacy/">Coverline privacy</a>',
     '<a href="/coverline/gizlilik/">Rafım gizlilik</a>'),
    ("out.textContent = 'Rally ' + n;",
     "out.textContent = 'Ralli ' + n;"),
    ("out.textContent = 'Coins in the jar: ' + sum;",
     "out.textContent = 'Kumbaradaki para: ' + sum;"),
    ("out.textContent = laps + (laps === 1 ? ' orbit' : ' orbits');",
     "out.textContent = laps + ' tur';"),
    ("out.textContent = laps ? laps + (laps === 1 ? ' orbit, launched' : ' orbits, launched') : 'Launched';",
     "out.textContent = laps ? laps + ' tur, fırlatıldı' : 'Fırlatıldı';"),
    ("hint.textContent = 'Fixed. We had tested that first.';",
     "hint.textContent = 'Düzeldi. Önce biz denemiştik.';"),
    ("hint.textContent = 'Reduce Motion is on, so nothing fell. We tested that too.';",
     "hint.textContent = 'Hareketi azalt açık: hiçbir şey düşmedi. Bunu da denedik.';"),
    ("hint.textContent = 'Everything is falling.';",
     "hint.textContent = 'Her şey düşüyor.';"),
    ("hint.textContent = 'Putting it back.';",
     "hint.textContent = 'Toplanıyor.';"),
    ("hint.textContent = 'Tested. It works.';",
     "hint.textContent = 'Denedik. Çalışıyor.';"),
    ("brk.textContent = 'Break it again';",
     "brk.textContent = 'Bir daha boz';"),
    ("copy.textContent = 'Copied';",
     "copy.textContent = 'Kopyalandı';"),
    ("copy.textContent = 'Copy the address';",
     "copy.textContent = 'Adresi kopyala';"),
    ("copy.textContent = 'Selected, now copy';",
     "copy.textContent = 'Seçildi, şimdi kopyala';"),
    ('<nav class="spine" aria-label="Apps">', '<nav class="spine" aria-label="Uygulamalar">'),
    ('<b>My Pocket Money</b>', '<b>Harçlıklarım</b>'),
    ('<b>Coverline</b>', '<b>Rafım</b>'),
    # Uygulamanın içi (.look, 2026-11-11): ekranlar, ne yapar, durum. Görsel yolu da çift: TR ekranı olan uygulamada tr- dosyası.
    ('What Sandık does',
     'Sandık ne yapar'),
    ('Sandık screens',
     'Sandık ekranları'),
    ('Sandık portfolio screen with the distribution ring',
     'Sandık portföy ekranı ve dağılım halkası'),
    ('Sandık performance screen with a one-year return chart',
     'Sandık performans ekranı ve bir yıllık getiri grafiği'),
    ('Sandık candlestick chart for a stock',
     'Sandık’ta bir hissenin mum grafiği'),
    ('<b>One total for everything.</b> Stocks, funds, gold, currencies and crypto add up to a single number, updated with live prices.',
     '<b>Her şey tek toplamda.</b> Hisse, fon, altın, döviz ve kripto canlı fiyatlarla tek bir sayıda toplanır.'),
    ('<b>Return you can trust.</b> See what your money earned over any period, next to inflation.',
     '<b>Güvenebileceğin getiri.</b> Paranın istediğin dönemde ne kazandırdığını enflasyonun yanında görürsün.'),
    ('<b>Charts, alarms, a watchlist.</b> Candlestick charts, price alarms and a list for what you don’t own yet.',
     '<b>Grafik, alarm, takip listesi.</b> Mum grafikler, fiyat alarmları ve henüz almadıkların için bir liste.'),
    ('Live on the <a href="https://apps.apple.com/tr/app/id6786837699">App Store</a> and <a href="https://play.google.com/store/apps/details?id=com.sandik.app">Google Play</a>',
     '<a href="https://apps.apple.com/tr/app/id6786837699">App Store</a> ve <a href="https://play.google.com/store/apps/details?id=com.sandik.app">Google Play</a>’de yayında'),
    ('Free. Premium is optional.',
     'Ücretsiz. Premium isteğe bağlı.'),
    ('Turkish and English',
     'Türkçe ve İngilizce'),
    ('/assets/shots/birdie-en-',
     '/assets/shots/birdie-tr-'),
    ('/assets/shots/pocket-en-',
     '/assets/shots/pocket-tr-'),
    ('/assets/shots/coverline-en-',
     '/assets/shots/coverline-tr-'),
    ('How Birdie Smash plays',
     'Birdie Smash nasıl oynanır'),
    ('Birdie Smash screens',
     'Birdie Smash ekranları'),
    ('Birdie Smash match: a long rally in a full hall',
     'Birdie Smash maçı: dolu salonda uzun ralli'),
    ('Birdie Smash career: the Tokyo stop of the Asia Tour',
     'Birdie Smash kariyeri: Asya Turu, Tokyo durağı'),
    ('Birdie Smash workshop: racket weight, balance and tension',
     'Birdie Smash atölyesi: raketin ağırlığı, dengesi ve gerginliği'),
    ('<b>Swipe to hit.</b> Jump, time the smash and win the point. The racket sounds different with every shot.',
     '<b>Kaydır ve vur.</b> Zıpla, smacı zamanla, sayıyı al. Raketin sesi her vuruşta değişir.'),
    ('<b>A career to climb.</b> Eight tours and 48 matches, and you can play all of them offline.',
     '<b>Tırmanılacak bir kariyer.</b> Sekiz tur ve 48 maç, hepsi internetsiz de oynanır.'),
    ('<b>Your racket, your rivals.</b> Tune the racket and strings, then meet a friend online with a room code.',
     '<b>Senin raketin, senin rakibin.</b> Raketi ve telleri ayarla, sonra arkadaşınla oda koduyla çevrimiçi karşılaş.'),
    ('In testing on TestFlight. The App Store release is next.',
     'TestFlight’ta test ediliyor. Sırada App Store yayını var.'),
    ('Live on the <a href="https://apps.apple.com/tr/app/birdie-smash/id6824684283">App Store</a>',
     '<a href="https://apps.apple.com/tr/app/birdie-smash/id6824684283">App Store</a>’da yayında'),
    ('Free. Purchases are optional, and no ad interrupts a match.',
     'Ücretsiz. Satın alma isteğe bağlı, maç ortasında reklam çıkmaz.'),
    ('None. Only online matches need the internet.',
     'Yok. İnternet yalnız çevrimiçi maçta gerekir.'),
    ('What My Pocket Money does',
     'Harçlıklarım ne yapar'),
    ('My Pocket Money screens',
     'Harçlıklarım ekranları'),
    ('My Pocket Money camp screen with three characters around a fire',
     'Harçlıklarım kamp ekranı: ateşin çevresinde üç karakter'),
    ('My Pocket Money character screen for Tortu, who keeps gold',
     'Harçlıklarım karakter ekranı: altını tutan Tortu'),
    ('My Pocket Money lesson with one question about saving',
     'Harçlıklarım dersi: birikim üzerine tek soru'),
    ('<b>Savings with a face.</b> Each character keeps one kind of saving: gold, euros, cash. Feed one to save.',
     '<b>Yüzü olan birikim.</b> Her karakter bir birikim türünü tutar: altın, euro, nakit. Biriktirmek için karakteri beslersin.'),
    ('<b>Two numbers, no charts.</b> A child sees the total and how much it changed. Nothing else.',
     '<b>İki sayı, grafik yok.</b> Çocuk toplamı ve ne kadar değiştiğini görür. Başka bir şey yok.'),
    ('<b>Short lessons.</b> Small ideas about saving, each with a single question.',
     '<b>Kısa dersler.</b> Birikim üzerine küçük fikirler, her birinde tek soru.'),
    ('In development, in testing on TestFlight',
     'Geliştiriliyor, TestFlight’ta test ediliyor'),
    ('<dd>7 to 15</dd>',
     '<dd>7–15</dd>'),
    ('No ads, no tracking. Data stays on the device.',
     'Reklam yok, takip yok. Veri cihazda kalır.'),
    ('What Coverline does',
     'Rafım ne yapar'),
    ('Coverline screens',
     'Rafım ekranları'),
    ('Coverline shelf screen with products and days left',
     'Rafım raf ekranı: ürünler ve kalan günler'),
    ('Coverline rights screen for a pair of headphones',
     'Rafım haklar ekranı: bir kulaklık için'),
    ('Coverline problem screen with a recommended next step',
     'Rafım sorun ekranı: önerilen sıradaki adım'),
    ('<b>A shelf for your things.</b> Add a product with its receipt and photo. It sits on a shelf you can browse.',
     '<b>Eşyaların için bir raf.</b> Ürünü fişi ve fotoğrafıyla ekle. Gezebildiğin bir rafta durur.'),
    ('<b>Rights that still apply.</b> Return window, legal right and warranty, counted from the purchase date and country.',
     '<b>Hâlâ geçerli haklar.</b> İade süresi, yasal hak ve garanti; alış tarihine ve ülkeye göre hesaplanır.'),
    ('<b>A next step when it breaks.</b> Say what went wrong and get one suggested way forward. It is not legal advice.',
     '<b>Bozulunca sıradaki adım.</b> Ne olduğunu söyle, tek bir yol önerisi al. Hukuki tavsiye değildir.'),
    ('None. Everything stays on the device.',
     'Yok. Her şey cihazda kalır.'),
    ('<dt>Name in Türkiye</dt><dd>Rafım</dd>',
     '<dt>Yurt dışındaki adı</dt><dd>Coverline</dd>'),
    ('How Kepler Drift plays',
     'Kepler Drift nasıl oynanır'),
    ('Kepler Drift screens',
     'Kepler Drift ekranları'),
    ('Kepler Drift prototype: the probe near Earth on the way to Mars',
     'Kepler Drift prototipi: Mars yolunda, Dünya’nın yanında sonda'),
    ('Kepler Drift prototype: the probe orbiting Earth and braking',
     'Kepler Drift prototipi: sonda Dünya yörüngesinde fren yapıyor'),
    ('Kepler Drift prototype: the probe leaving orbit',
     'Kepler Drift prototipi: sonda yörüngeden ayrılıyor'),
    ('<b>Hold to orbit.</b> The probe locks onto the nearest planet and circles it. Let go and it leaves on a straight line.',
     '<b>Basılı tut, yörüngeye gir.</b> Sonda en yakın gezegene kilitlenip çevresinde döner. Bırakınca düz bir çizgide ayrılır.'),
    ('<b>Tap to burn.</b> A little fuel corrects the course in flight.',
     '<b>Dokun, yakıt yak.</b> Biraz yakıt uçuş sırasında rotayı düzeltir.'),
    ('<b>Arrive slowly.</b> Reach the target under the speed limit. Extra orbits are your brakes.',
     '<b>Yavaş var.</b> Hedefe hız sınırının altında ulaş. Fazladan turlar frenindir.'),
    ('Early build. These screens come from the playable prototype.',
     'Erken sürüm. Bu ekranlar oynanabilir prototipten.'),
    ('Each solar system is a chapter of 12 missions.',
     'Her güneş sistemi 12 görevlik bir bölümdür.'),
    ('iPhone first',
     'Önce iPhone'),
    ('<dt>Status</dt>',
     '<dt>Durum</dt>'),
    ('<dt>Price</dt>',
     '<dt>Fiyat</dt>'),
    ('<dt>Language</dt>',
     '<dt>Dil</dt>'),
    ('<dt>Account</dt>',
     '<dt>Hesap</dt>'),
    ('<dt>Ages</dt>',
     '<dt>Yaş</dt>'),
    ('<dt>Privacy</dt>',
     '<dt>Gizlilik</dt>'),
    ('<dt>Missions</dt>',
     '<dt>Görevler</dt>'),
]


def ana_sayfa_tr() -> None:
    kaynak = (ROOT / "index.html").read_text(encoding="utf-8")
    for en, tr in TR:
        if en not in kaynak:
            raise SystemExit(f"tr/index.html: kaynakta bulunamadı, çeviri çiftini güncelle: {en[:70]!r}")
        kaynak = kaynak.replace(en, tr)
    cikti = ROOT / "tr" / "index.html"
    cikti.parent.mkdir(exist_ok=True)
    cikti.write_text(kaynak.replace("<body>", "<body>\n<!-- index.html kaynağından _build.py ile üretildi; elle düzenleme. -->", 1), encoding="utf-8")
    print("index.html -> tr/index.html")


def urun_sayfalari() -> None:
    """/<uygulama>/ (İngilizce) ve /<uygulama>/tr/ (Türkçe): durum, tanıtım, üç ekran, ne yaptığı, destek ve gizlilik.
    Hepsi index.html ve tr/index.html'deki sahneden okunur; sahne bulunamazsa betik durur."""
    def al(desen: str, metin: str, ne: str) -> str:
        m = re.search(desen, metin, flags=re.S)
        if not m:
            raise SystemExit(f"ürün sayfası: ana sayfada bulunamadı: {ne}")
        return m.group(1)

    for uyg, (kimlik, ikon) in URUNLER.items():
        for dil, dosya, yol in (("en", "index.html", f"/{uyg}/"), ("tr", "tr/index.html", f"/{uyg}/tr/")):
            ev = (ROOT / dosya).read_text(encoding="utf-8")
            sahne = al(rf'(<section class="app" id="{kimlik}".*?</section>)', ev, kimlik)
            ic = al(rf'(<section class="look"[^>]*aria-labelledby="{kimlik}-look".*?</section>)', ev, f"{kimlik}-look")
            tr = dil == "tr"
            ad = (UYGULAMA_ADI_TR if tr else UYGULAMA_ADI)[uyg]
            tanim = al(r'<p class="desc">(.*?)</p>', sahne, "desc")
            durum = al(r'<span class="st">(.*?)</span>', sahne, "st")
            ekran = al(r'<div class="shots"[^>]*>(.*?)</div>', ic, "shots").replace("><img", ">\n<img")
            ekran_ad = al(r'<div class="shots"[^>]*aria-label="([^"]*)"', ic, "shots adı")
            magaza = re.search(r'<a class="btn" (href="https://apps\.apple\.com/[^"]+")>', sahne)
            eylem = f'<p class="eylem"><a class="btn" {magaza.group(1)}>App Store</a></p>\n' if magaza else ""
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
<!-- Ana sayfadaki {kimlik} sahnesinden _build.py ile üretildi; elle düzenleme. -->
<header class="ust kap genis">{marka}<nav aria-label="Site"><a href="{ana}#apps">{"Uygulamalar" if tr else "Apps"}</a><a href="{ana}#contact">{"İletişim" if tr else "Contact"}</a>{dil_bag}</nav></header>
<main class="kap genis">
<div class="urun-bas"><img class="ikon" src="/assets/apps/{ikon}-600.webp" alt="" width="600" height="600"><div><p class="durum">{durum}</p><h1>{ad}</h1></div></div>
<p class="giris">{tanim}</p>
{eylem}<div class="ekranlar" tabindex="0" role="group" aria-label="{ekran_ad}">
{ekran}
</div>
<div class="iki">
<div>
<h2>{al(r"<h3[^>]*>(.*?)</h3>", ic, "h3")}</h2>
<ul class="yapar">{al(r'<ul class="does">(.*?)</ul>', ic, "does")}</ul>
</div>
<dl>{al(r"<dl>(.*?)</dl>", ic, "dl")}</dl>
</div>
<ul class="satirlar">
{chr(10).join(satir)}
</ul>
</main>
<footer class="kap genis">© 2026 Murphysoft · <a href="mailto:support@murphysoft.app">support@murphysoft.app</a></footer>
</body>
</html>
""", encoding="utf-8")
            print(f"{dosya}#{kimlik} -> {cikti.relative_to(ROOT)}")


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
