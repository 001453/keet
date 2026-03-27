# KEET TETHER BOT — Kurulum Rehberi

Tether'e ait tüm yayın organlarını otomatik takip edip
Keet.io grubuna gönderen bot.

---

## macOS ile çalıştırma (özet)

1. **Python 3** kurulu olsun (`python3 --version`). İstersen: `brew install python`.
2. **Erişilebilirlik izni:** **Sistem Ayarları → Gizlilik ve Güvenlik → Erişilebilirlik**  
   Terminal.app’i (veya iTerm’i) ve kullanıyorsan **Python**’u listeye ekleyip aç.  
   Aksi halde PyAutoGUI fareyi hareket ettiremez / tıklamaz.
3. Bağımlılıklar (proje klasöründe):
   ```
   pip3 install pyautogui requests beautifulsoup4 schedule pillow lxml
   ```
4. Kalibrasyon ve test:
   ```
   python3 calibrate.py
   python3 test_send.py
   ```
5. Sürekli çalıştırma (Enter sormadan):
   ```
   chmod +x start_bot.sh
   ./start_bot.sh
   ```
   Aralığı değiştirmek için: `./start_bot.sh --interval 30`

Köprü ajanı (sunucu + yerel Keet): ortam değişkenlerini ayarla, sonra `./start_local_agent.sh`.

---

## ⚡ 10 Dakikada Kur

### 1. Python İndir (yoksa)
→ https://python.org → "Download Python 3.x" → Kur
> Windows'ta kurulum sırasında **"Add Python to PATH"** kutusunu işaretle!

---

### 2. Kütüphaneleri Kur
Terminali aç (bu klasörün içinde), şunu çalıştır:

**Windows:**
```
pip install pyautogui requests beautifulsoup4 schedule pillow lxml pygetwindow
```

**macOS:**
```
pip3 install pyautogui requests beautifulsoup4 schedule pillow lxml
```

**Linux:**
```
pip3 install pyautogui requests beautifulsoup4 schedule pillow lxml
sudo apt install wmctrl xclip   # Pencere yönetimi için
```

---

### 3. Kalibrasyon (Mesaj Kutusu Konumu)
```
python calibrate.py
```
macOS’ta `python3 calibrate.py` kullan.

→ Keet aç → grubuna gir → calibrate çalıştır → fareyi mesaj kutusuna götür
→ Çıkan `msg_box_y_ratio` değerini `keet_bot.py` ve `test_send.py` içinde güncelle

---

### 4. Test Gönderimi
```
python test_send.py
```
→ Keet açık ve grupta olsun → test mesajı gönderilsin → çalıştığını doğrula

---

### 5. Botu Başlat
```
python keet_bot.py
```
→ Keet açık ve grupta olsun → ENTER'a bas → bot çalışmaya başlar

**Windows (onaysız):** `start_bot.bat` veya `python keet_bot.py --yes`  
**macOS / Linux:** `./start_bot.sh` veya `python3 keet_bot.py --yes`

---

## ⚙️ Ayarlar (keet_bot.py içinde)

```python
CONFIG = {
    "keet_group_name":    "Tether",   # Keet'teki grup adın
    "interval_minutes":   60,          # Kaç dakikada bir (örn: 30, 60, 120)
    "max_per_cycle":      3,           # Her çalışmada kaç mesaj
    "delay_between_msgs": 5,           # Mesajlar arası bekleme (saniye)
    "msg_box_y_ratio":    0.90,        # calibrate.py'den alınan değer
}
```

---

## 📡 Kaynaklar (otomatik takip edilen)

### RSS Feed'ler
| Kaynak | Filtre |
|--------|--------|
| Tether Blog (tether.to) | Tüm içerikler |
| Tether News | Tüm içerikler |
| CoinDesk | "tether" kelimesi |
| CoinTelegraph | "tether" kelimesi |
| Decrypt | "tether" kelimesi |
| The Block | "tether" kelimesi |
| CryptoSlate | "tether" kelimesi |
| Bitcoin Magazine | "tether" kelimesi |
| Protos | "tether" kelimesi |

### Twitter/X (Nitter RSS — API'siz)
| Hesap | Açıklama |
|-------|----------|
| @Tether_to | Tether resmi |
| @paoloardoino | CEO Paolo Ardoino |
| @Bitfinex | Kardeş şirket |

---

## 🛡️ Güvenlik

- **Fare sol-üst köşeye giderse bot anında durur** (PyAutoGUI Failsafe)
- Gönderilen URL'ler `sent_urls.json`'a kaydedilir, aynı haber tekrar gönderilmez
- Keet'i kapatırsan bot uyarı verir, Keet'i tekrar açınca devam eder

---

## ❓ Sorun Giderme

**Mesaj yanlış yere yazılıyor:**
→ `calibrate.py` çalıştır, yeni `msg_box_y_ratio` değerini güncelle

**"pip" bulunamıyor:**
→ `pip3` dene, ya da Python'u yeniden kur (PATH ekle seçeneğiyle)

**Nitter sunucusu çalışmıyor:**
→ `keet_bot.py` içinde `NITTER_INSTANCES` listesine yeni sunucu ekle
→ Çalışan listeler: https://github.com/zedeus/nitter/wiki/Instances

**Keet penceresi bulunamıyor (Windows):**
→ `pip install pygetwindow` çalıştır

**RSS hatası:**
→ İnternet bağlantısını kontrol et, VPN varsa kapat/aç

---

## 📁 Dosyalar

```
keet-tether-bot/
├── keet_bot.py           ← Ana bot
├── calibrate.py          ← Mesaj kutusu konumu
├── test_send.py          ← Test gönderimi
├── start_bot.sh          ← macOS/Linux hızlı başlat (--yes)
├── start_bot.bat         ← Windows hızlı başlat
├── cloud_live.py         ← Discord/Telegram (sunucu)
├── keet_bridge_server.py / keet_local_agent.py  ← Kuyruk + yerel Keet
├── sent_urls.json        ← Gönderilen URL'ler (yerelde oluşur, Git'e girmez)
└── README.md
```

---

## GitHub’a yükleme / başka Mac’te açma

Bu depoda **`.gitignore`** ile `sent_urls.json` ve sanal ortam klasörleri commit edilmez.

Yerel bilgisayarda (ilk kez):

```bash
cd keet-tether-bot   # proje klasörü
git init
git add .
git commit -m "Keet Tether bot"
```

GitHub’da yeni bir **boş repo** oluştur, sonra:

```bash
git remote add origin https://github.com/KULLANICI/REPO_ADI.git
git branch -M main
git push -u origin main
```

Başka Mac’te:

```bash
git clone https://github.com/KULLANICI/REPO_ADI.git
cd REPO_ADI
pip3 install pyautogui requests beautifulsoup4 schedule pillow lxml
# Erişilebilirlik iznini ver → calibrate → ./start_bot.sh
```

`KULLANICI` ve `REPO_ADI` kendi GitHub kullanıcı adın ve repo adın ile değiştir.
