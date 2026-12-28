# murphysoft.app

Stüdyo sitesi (GitHub Pages, `main` kökü, özel alan `CNAME`).

- Yasal ve destek metinlerinin TEK kaynağı `legal/<uygulama>/*.md`. HTML elle düzenlenmez: `python3 _build.py`.
- Metin değişince md'deki "Sürüm/Version" artar; mağazadaki gizlilik etiketi de aynı değişiklikte gözden geçirilir.
- Dış kaynak (yazı tipi, betik, analitik) yok.
- Birdie Smash: `/birdie-smash/` · `/support/` · `/privacy/` · `/destek/` · `/gizlilik/`.
- Coverline (Rafım) ve My Pocket Money (Harçlıklarım), 2026-11-10: aynı düzen (`/coverline/`, `/pocket-money/`; Harçlıklarım'ın gizlilik metni 6 dilde). Metnin kaynağı artık burası; uygulama repolarındaki `legal/` kopyaları ve mağaza alanları bu adreslere çevrilmeli. İletişim her yerde support@murphysoft.app.
- Tennis Smash, 2026-12-27: aynı düzen (`/tennis-smash/`). 2026-12-29'da ana sayfaya girdi ve `noindex` kalktı. Reklam ya da satın alma açılırsa metin önce güncellenir.
- Padel Smash, 2026-12-29: `/padel-smash/`, metin oyunun kodundan yazıldı (çevrimiçi özellik, hesap, reklam, satın alma yok; kayıt yalnız cihazda). Bunlardan biri değişirse önce `legal/padel-smash/` güncellenir.
- Henüz duyurulmayan uygulama `_build.py` `DUYURULMADI` kümesine yazılır: sayfası açılır ama `noindex` taşır ve sitemap'e girmez.
- `sitemap.xml` `_build.py` her koştuğunda klasörlerden yeniden yazılır; `robots.txt` onu gösterir. Paylaşım görseli `assets/og.png` (1200×630), ana ekran ikonu `assets/apple-touch-icon.png`.
- Tasarım (2026-11-07): tek stil `assets/site.css` (yön A "Test kaydı"); `_build.py` el yazımı sayfaların (`index.html`, `404.html`, `birdie-smash/index.html`) `<style>` bloğunu da bu dosyadan yeniler. Stil değişince betiği koş.
- Uygulama ikonları `assets/apps/`: sahnedeki büyük ikon `<ad>-800.webp` (1024'lük asıldan; 380 pt kutuda retina ekranda
  keskin kalsın diye, yasin 2026-11-11: "websitesi bizim tezgâhımız"), küçük kullanımlar için `<ad>.png` 192 px. Telefon için bir de `<ad>-600.webp` vardır (`srcset`).
- Ana sayfanın önceki hâlleri (2026-11-10 "Swarm", 2026-11-11 "Renk sahnesi") git geçmişindedir; bugünkü hâli aşağıda "Yerçekimi".
- Dil (2026-11-10): varsayılan İngilizce `/`, Türkçe `/tr/`. İkisi de üretilir: sabit metinler `_build.py` `TR` çiftlerinden, uygulama metinleri `_uygulamalar/uygulamalar.json`'dan. Çift tutmazsa betik durur.
- Yazı tipi Bricolage Grotesque (OFL, @fontsource-variable 5.3.0, `assets/fonts/bricolage-*.woff2`) siteden sunulur; "dış kaynak yok" kuralı sürer.

## Ana sayfa: "Yerçekimi" (2026-12-29)

yasin 2026-12-29: "burada tasarımı da evirebiliriz yeni uygulamalar da gelecek", ardından "göz alıcı tasarım ve animasyonlar yapan bir web tasarımcı olarak tasarla".

Fikir Murphy kanunu: düşebilen düşer, önce biz deneriz. Uygulama ikonları yukarıdan düşüp dev "Murphysoft" yazısının harflerine oturur; tutup fırlatılır, "Salla" hepsini havalandırır, y'ye dokununca harf düzelir. İkonlar takla atmaz, yalnız yana yatar.

- **Kaynak:** `_ana.tmpl` (düzen, stil, betik) + `_uygulamalar/uygulamalar.json` (her uygulamanın adı, rengi, durumu, metni, ekranları, mağaza bağlantısı, iki dilde) + `_uygulamalar/<kimlik>.svg` (sahne dekoru). `index.html` ve `tr/index.html` elle düzenlenmez.
- **Yeni uygulama eklemek:** json'a bir kayıt, `assets/apps/<ikon>-600.webp` ve `-800.webp`, `assets/shots/` altında üç ekran, `legal/<klasor>/` metinleri, sonra `python3 _build.py`. İkon yığına, karo duvara, ürün sayfası ve gizlilik bağlantısı yerine kendiliğinden girer. Karo genişlikleri satır yarım kalmayacak biçimde hesaplanır; sekizi geçince Oyunlar / Uygulamalar süzgeci çıkar.
- **Yayına çıkan uygulama:** `"vitrin": true` olunca karodan kendi renginde, telefonu kaydırdıkça dönen üç ekranlık sahneye geçer. `magaza` ve `durum` da o anda güncellenir.
- **Fizik:** kütüphanesiz, sayfanın içinde. Harf tepeleri `TEPE` tablosunda Bricolage 800'ün gerçek sınırlarından gelir; yazı tipi değişirse tablo da değişir. Her şey durunca ya da bölüm görünmeyince döngü durur (pil).
- **Geçiş:** ana sayfadaki ikon ürün sayfasına geçerken yerine süzülür (`view-transition-name: ik-<kimlik>`, destekleyen tarayıcıda).
- **Hareketi azalt:** ikonlar yerine oturmuş gelir, sahneler düz akar, hiçbir şey oynamaz. Betik kapalıysa bütün içerik yine görünür.

## Marka: logo, zemin, geçişler (2026-11-11)

- **Logo (yasin: "Kayan y"):** ayrı simge yok; yazının içindeki y 13 derece kaymış durur. Sekme ikonu ve alt sayfalar
  için y harfi yola çevrildi (`assets/mark.svg`, `_build.py` `MARKA_SVG`). Açılışta harfler yükselir, y en son kayar.
- **Zemin:** kemik rengi (#f0eadc) ve mürekkep (#17150f); doku harita kontur çizgileri. yasin sarıyı beğenmedi (2026-11-11). Üst şerit altındaki bölüme göre renk değiştirir.

## Site ikonu (2026-11-11)

Kiremit zemin (`#b93a0a`) üstünde kemik rengi kayan y. Dosyalar: `favicon.ico` (16, 32, 48; kökte, çünkü tarayıcılar ve
arama motorları orada arar), `assets/mark.svg` (keskin sekme ikonu), `assets/apple-touch-icon.png` (180, köşesiz ve
saydamsız: iOS kendi yuvarlar), `assets/icon-192.png`, `icon-512.png`, `icon-maskable-512.png` ve `site.webmanifest`
(Android ana ekranı). 16 ve 32 pikselde harf biraz daha büyük çizilir ki okunur kalsın. Bağlantılar her sayfanın
başlığında; üretilen sayfalarda `_build.py` şablonundan gelir.

## Relay web uygulaması (2026-12-03)

`relay/` Relay'in Flutter web derlemesidir (kaynak `yasincirali/relay`, `app/`). Elle düzenlenmez; yenilemek için relay
reposunda `flutter build web --release --base-href /relay/` ve `build/web` içeriğini `canvaskit/` hariç buraya kopyala
(CanvasKit Google CDN'inden gelir, repo şişmez). Sayfa `noindex`: sitemap'e girmez, ana sayfaya bağlantı yok, mevcut
sayfalar ve `_build.py` etkilenmez. Uygulama statik; veri için ayrı barınan Relay sunucusuna bağlanır (giriş ekranında
adres girilir, sunucuda `Relay__Cors__Origins=https://murphysoft.app`).

## Yedi uygulama ve ürün sayfaları (2026-12-29)

yasin 2026-12-28: "tennis smash ve padeli murphysoft'a eklememiz lazım, revize edelim murphysoft sitemizi".

- **Sıra ve renk:** Sandık kiremit turuncusu, Birdie Smash mavi (App Store'daki yeni ikonuyla aynı), Tennis Smash toprak kort,
  Padel Smash cam yeşili-mavisi, Harçlıklarım mor, Rafım yeşil, Kepler gece. Beyaz yazı her zeminde en az 4,5:1.
- **Oyuncaklar:** Tennis'te dokununca servis atılır, sayı 15–0, 30–0, 40–0 diye ilerler; Padel'de top camdan döner.
- **Ürün sayfaları üretilir:** `/<klasor>/` İngilizce, `/<klasor>/tr/` Türkçe; `_build.py` `urun_sayfalari()` hepsini json'dan okur. Yayına çıkan
  uygulamanın kimliği `APP_STORE_ID`'ye yazılır (Safari'nin mağaza şeridi).
- **Alt sayfaların görünümü:** `assets/site.css` ana sayfanın kemik zemini, mürekkebi ve Bricolage'ıyla; koyu görünümü de var.
  Yukarıdaki "Test defteri" ve `MARKA_SVG` notları tarihseldir.
- **Akıcılık:** kaydırırken yerleşim ölçülmez (yerler boyut değişince bir kez ölçülür), yalnız dönüşüm ve saydamlık oynar.
- **Ekranların kaynağı:** Tennis ve Padel, repolarındaki `ekran-sonuc` dalından (28 Aralık 2026 birleştirmeleri); Birdie, mağaza
  görsellerinin içindeki gerçek ekran. Padel'in arayüzü yalnız Türkçe olduğundan iki dilde aynı ekranlar durur.
