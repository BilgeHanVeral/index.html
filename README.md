# İnsan Kaynakları Test Yönetim Sistemi

Kurumsal ve bireysel kullanıcılar için geliştirilmiş kapsamlı yetkinlik değerlendirme platformu. İşe alım süreçlerinde adayların yetkinlik ve becerilerini ölçmek için kullanılabilir.

## 🚀 Özellikler

### 👥 Kullanıcı Yönetimi
- **Süper Admin**: Tüm sistem ayarlarını yönetme yetkisi
- **Kurumsal Admin**: Şirket testlerini ve kullanıcılarını yönetme
- **Bireysel Kullanıcı**: Genel test kütüphanesinden yararlanma
- **Çalışan**: Şirket testlerini çözme

### 📝 Test Oluşturma
- Çoktan seçmeli, boşluk doldurma, evet/hayır, vaka analizi soru türleri
- AI destekli soru üretimi (placeholder)
- Zorluk seviyeleri (Başlangıç, Orta, İleri, Uzman)
- Süre limiti ve geçerlilik tarihi ayarları
- Sektör, departman ve pozisyon bazlı kategorilendirme

### 🎯 Test Çözme
- Gerçek zamanlı süre takibi
- Otomatik cevap kaydetme
- İlerleme göstergesi
- Soru navigasyonu
- Otomatik test teslimi (süre bitince)

### 📊 Puanlama ve Raporlama
- 100 puan üzerinden değerlendirme
- Yetkinlik seviyeleri:
  - ≥90 → Çok Yetkin
  - 70–89 → Yetkin
  - 60–69 → Beklenen
  - 50–59 → Az Yetkin
  - <50 → Çok az Yetkin
- Detaylı performans analizi
- PDF rapor çıktısı desteği

### 🏢 Kurumsal Özellikler
- Şirket bazlı test yönetimi
- Çalışan performans takibi
- Toplu test atama
- Departman/pozisyon bazlı filtreleme
- İstatistiksel raporlama

## 🛠️ Teknoloji Stack

- **Backend**: Python Flask
- **Veritabanı**: SQLite (geliştirme), PostgreSQL (production önerisi)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Kimlik Doğrulama**: Flask-Login
- **ORM**: SQLAlchemy

## 📋 Gereksinimler

- Python 3.8+
- Flask ve bağımlılıkları (requirements.txt'de listelendi)

## 🚀 Kurulum

1. **Projeyi klonlayın:**
```bash
git clone <repository-url>
cd hr-assessment-system
```

2. **Virtual environment oluşturun:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. **Bağımlılıkları yükleyin:**
```bash
pip install -r requirements.txt
```

4. **Uygulamayı çalıştırın:**
```bash
python app.py
```

5. **Tarayıcıda açın:**
```
http://localhost:5000
```

## 👤 Varsayılan Giriş Bilgileri

**Süper Admin:**
- Kullanıcı Adı: `superadmin`
- Şifre: `admin123`
- E-posta: `admin@company.com`

## 📁 Proje Yapısı

```
hr-assessment-system/
├── app.py                 # Ana uygulama dosyası
├── requirements.txt       # Python bağımlılıkları
├── README.md             # Proje dokümantasyonu
├── templates/            # HTML şablonları
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin/
│   ├── corporate/
│   ├── user/
│   └── test/
├── static/              # CSS, JS, resim dosyaları
│   ├── css/
│   ├── js/
│   └── img/
└── hr_assessment.db    # SQLite veritabanı
```

## 🎮 Kullanım Kılavuzu

### Kurumsal Kullanıcı Kaydı
1. Ana sayfadan "Kayıt Ol" seçin
2. "Kurumsal Kayıt" seçeneğini işaretleyin
3. Şirket bilgilerini doldurun
4. Kayıt işlemini tamamlayın

### Test Oluşturma
1. Kurumsal admin olarak giriş yapın
2. "Test Yönetimi" > "Test Oluştur" menüsüne gidin
3. Test bilgilerini doldurun
4. Soruları ekleyin (manuel veya AI ile)
5. Testi kaydedin

### Test Çözme
1. Kullanıcı olarak giriş yapın
2. Dashboard'dan mevcut testleri görün
3. Test seçip "Teste Başla" butonuna tıklayın
4. Soruları cevaplayın
5. Testi teslim edin

## 🔧 Yapılandırma

### Veritabanı
Varsayılan olarak SQLite kullanılır. Production ortamında PostgreSQL önerilir:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/dbname'
```

### E-posta Ayarları
E-posta bildirimleri için SMTP ayarlarını yapılandırın:

```python
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your-email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your-password'
```

## 🧪 Test Verisi

Sistem ilk çalıştırıldığında otomatik olarak şunları oluşturur:
- Temel sektörler ve departmanlar
- Örnek pozisyonlar
- Süper admin kullanıcısı
- Örnek hazır testler

## 🔒 Güvenlik

- Şifre hashleme (bcrypt)
- Session yönetimi
- CSRF koruması
- SQL Injection koruması (SQLAlchemy ORM)
- XSS koruması

## 📈 Performans

- Veritabanı indexleme
- Lazy loading
- Session tabanlı cevap kaydetme
- AJAX ile asenkron işlemler

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Branch'i push edin (`git push origin feature/AmazingFeature`)
5. Pull Request oluşturun

## 📝 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için `LICENSE` dosyasına bakın.

## 📞 İletişim

Proje Sahibi: [İsim]
E-posta: [email@example.com]
Proje Linki: [https://github.com/username/hr-assessment-system]

## 🚧 Gelecek Özellikler

- [ ] AI destekli gelişmiş soru üretimi
- [ ] Video/ses tabanlı sorular
- [ ] Çoklu dil desteği
- [ ] Mobil uygulama
- [ ] API dokümantasyonu
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Advanced analytics dashboard
- [ ] Bulk user import/export
- [ ] SSO (Single Sign-On) entegrasyonu

## 🐛 Bilinen Sorunlar

- AI soru üretimi şu anda placeholder (mock) implementasyon
- PDF rapor çıktısı henüz implement edilmedi
- Gerçek zamanlı bildirimler eksik

## 📊 Sistem Gereksinimleri

**Minimum:**
- RAM: 512MB
- Disk: 100MB
- CPU: 1 core

**Önerilen:**
- RAM: 2GB
- Disk: 1GB
- CPU: 2 cores

## 🌍 Deployment

### Heroku
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### Docker
```bash
docker build -t hr-assessment .
docker run -p 5000:5000 hr-assessment
```

---

**Not:** Bu sistem eğitim ve demo amaçlı geliştirilmiştir. Production kullanımı öncesinde güvenlik testleri yapılmalıdır.