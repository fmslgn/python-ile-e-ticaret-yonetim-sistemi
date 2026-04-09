from abc import ABC, abstractmethod
import datetime

# ==========================================
# 1. SOYUTLAMA VE KALITIM (Abstraction & Inheritance)
# ==========================================

class Urun(ABC):
    """
    Abstract Base Class (Soyut Temel Sınıf).
    Bu sınıftan doğrudan nesne türetilemez, alt sınıflar bunu kullanmak zorundadır.
    """
    def __init__(self, urun_id, ad, fiyat, stok):
        self._urun_id = urun_id
        self._ad = ad
        self._fiyat = fiyat
        self._stok = stok

    # Kapsülleme (Encapsulation): Property dekoratörleri
    @property
    def ad(self):
        return self._ad

    @property
    def fiyat(self):
        return self._fiyat

    @property
    def stok(self):
        return self._stok

    def stok_dus(self, adet):
        if self._stok >= adet:
            self._stok -= adet
            return True
        else:
            print(f"HATA: {self._ad} ürününden stokta yeterli yok!")
            return False

    @abstractmethod
    def detay_goster(self):
        """Alt sınıfların doldurmak ZORUNDA olduğu soyut metot"""
        pass


class Elektronik(Urun):
    def __init__(self, urun_id, ad, fiyat, stok, marka, garanti_suresi):
        super().__init__(urun_id, ad, fiyat, stok)
        self._marka = marka
        self._garanti_suresi = garanti_suresi

    def detay_goster(self):
        return f"[ELEKTRONİK] {self._ad} ({self._marka}) - {self._fiyat} TL | Stok: {self._stok} | Garanti: {self._garanti_suresi} Yıl"


class Giyim(Urun):
    def __init__(self, urun_id, ad, fiyat, stok, beden, kumas_tipi):
        super().__init__(urun_id, ad, fiyat, stok)
        self._beden = beden
        self._kumas_tipi = kumas_tipi

    def detay_goster(self):
        return f"[GİYİM] {self._ad} (Beden: {self._beden}) - {self._fiyat} TL | Stok: {self._stok} | Kumaş: {self._kumas_tipi}"


# ==========================================
# 2. KOMPOZİSYON VE İLİŞKİLER (Composition & Association)
# ==========================================

class Sepet:
    """
    Müşterinin sepetini temsil eder.
    Composition: Sepet, Ürünleri içinde barındırır.
    """
    def __init__(self):
        self._sepet_urunleri = [] # (Urun, Adet) tuple'ı tutacak

    def urun_ekle(self, urun, adet):
        if urun.stok >= adet:
            self._sepet_urunleri.append({"urun": urun, "adet": adet})
            print(f"SEPET: {urun.ad} ({adet} adet) sepete eklendi.")
        else:
            print(f"UYARI: {urun.ad} için yeterli stok yok!")

    def sepet_toplami(self):
        toplam = 0
        for item in self._sepet_urunleri:
            toplam += item["urun"].fiyat * item["adet"]
        return toplam

    def sepeti_bosalt(self):
        self._sepet_urunleri = []

    def get_icerik(self):
        return self._sepet_urunleri


class Siparis:
    """
    Sipariş tamamlandığında oluşan kayıt nesnesi.
    """
    def __init__(self, siparis_no, musteri, sepet_icerigi, toplam_tutar):
        self.siparis_no = siparis_no
        self.musteri = musteri
        self.urunler = sepet_icerigi # Sepetteki ürünlerin kopyası
        self.tarih = datetime.datetime.now()
        self.toplam_tutar = toplam_tutar

    def fatura_yazdir(self):
        print(f"\n--- SİPARİŞ FİŞİ (No: {self.siparis_no}) ---")
        print(f"Müşteri: {self.musteri.kullanici_adi}")
        print(f"Tarih: {self.tarih.strftime('%Y-%m-%d %H:%M')}")
        print("-" * 30)
        for item in self.urunler:
            u = item["urun"]
            a = item["adet"]
            print(f"* {u.ad} x {a} Adet = {u.fiyat * a} TL")
        print("-" * 30)
        print(f"GENEL TOPLAM: {self.toplam_tutar} TL\n")


# ==========================================
# 3. KULLANICI YÖNETİMİ VE MİRAS (User Management)
# ==========================================

class Kullanici:
    def __init__(self, k_adi, email):
        self.kullanici_adi = k_adi
        self.email = email

class Musteri(Kullanici):
    def __init__(self, k_adi, email, bakiye):
        super().__init__(k_adi, email)
        self.bakiye = bakiye
        self.sepet = Sepet() # Her müşterinin bir sepeti vardır (Composition)
        self.gecmis_siparisler = []

    def satin_al(self):
        toplam = self.sepet.sepet_toplami()
        if toplam == 0:
            print("Sepetiniz boş!")
            return

        if self.bakiye >= toplam:
            # 1. Stokları düş
            for item in self.sepet.get_icerik():
                urun = item["urun"]
                adet = item["adet"]
                urun.stok_dus(adet)
            
            # 2. Bakiyeyi düş
            self.bakiye -= toplam
            
            # 3. Sipariş nesnesi oluştur
            yeni_siparis = Siparis(
                len(self.gecmis_siparisler) + 100, 
                self, 
                self.sepet.get_icerik(), 
                toplam
            )
            self.gecmis_siparisler.append(yeni_siparis)
            
            # 4. Fatura kes ve sepeti temizle
            print("\n*** ÖDEME BAŞARILI ***")
            yeni_siparis.fatura_yazdir()
            self.sepet.sepeti_bosalt()
            print(f"Kalan Bakiye: {self.bakiye} TL")
        else:
            print("HATA: Bakiye yetersiz!")

class Admin(Kullanici):
    def stok_guncelle(self, urun, yeni_stok):
        urun._stok = yeni_stok # Admin protected veriye erişebilir (teorik olarak)
        print(f"ADMIN: {urun.ad} stoğu {yeni_stok} olarak güncellendi.")

# ==========================================
# 4. SİSTEM TESTİ (MAIN SCENARIO)
# ==========================================

if __name__ == "__main__":
    # SENARYO BAŞLIYOR
    print("=== E-TİCARET SİSTEMİ ===\n")
    
    # Ürünleri kullanıcıdan al
    urunler = []
    
    print("--- ELEKTRONİK ÜRÜN GİRİŞİ ---")
    elektronik_ad = input("Elektronik ürün adı: ")
    elektronik_fiyat = float(input("Fiyat (TL): "))
    elektronik_stok = int(input("Stok adedi: "))
    elektronik_marka = input("Marka: ")
    elektronik_garanti = int(input("Garanti süresi (yıl): "))
    
    laptop = Elektronik(1, elektronik_ad, elektronik_fiyat, elektronik_stok, elektronik_marka, elektronik_garanti)
    urunler.append(laptop)
    
    print("\n--- GİYİM ÜRÜNÜ GİRİŞİ ---")
    giyim_ad = input("Giyim ürünü adı: ")
    giyim_fiyat = float(input("Fiyat (TL): "))
    giyim_stok = int(input("Stok adedi: "))
    giyim_beden = input("Beden: ")
    giyim_kumas = input("Kumaş tipi: ")
    
    gomlek = Giyim(2, giyim_ad, giyim_fiyat, giyim_stok, giyim_beden, giyim_kumas)
    urunler.append(gomlek)
    
    print("\n--- BAŞKA BİR ELEKTRONİK ÜRÜN GİRİŞİ ---")
    elektronik2_ad = input("Elektronik ürün adı: ")
    elektronik2_fiyat = float(input("Fiyat (TL): "))
    elektronik2_stok = int(input("Stok adedi: "))
    elektronik2_marka = input("Marka: ")
    elektronik2_garanti = int(input("Garanti süresi (yıl): "))
    
    telefon = Elektronik(3, elektronik2_ad, elektronik2_fiyat, elektronik2_stok, elektronik2_marka, elektronik2_garanti)
    urunler.append(telefon)

    # Kullanıcıları Oluştur
    print("\n--- MÜŞTERİ BİLGİLERİ ---")
    musteri_ad = input("Müşteri adı: ")
    musteri_email = input("E-posta: ")
    musteri_bakiye = float(input("Bakiye (TL): "))
    
    musteri1 = Musteri(musteri_ad, musteri_email, musteri_bakiye)
    admin1 = Admin("SistemAdmin", "admin@sirket.com")

    # 1. Ürünleri Listele
    print("\n--- ÜRÜN LİSTESİ ---")
    for urun in urunler:
        print(urun.detay_goster())
    print("-" * 40)

    # 2. Müşteri Sepete Ekleme Yapıyor
    print("\n--- SEPETE EKLEME ---")
    sepete_ekle_1 = input(f"{laptop.ad} kaç adet eklemek istersiniz? ")
    musteri1.sepet.urun_ekle(laptop, int(sepete_ekle_1))
    
    sepete_ekle_2 = input(f"{gomlek.ad} kaç adet eklemek istersiniz? ")
    musteri1.sepet.urun_ekle(gomlek, int(sepete_ekle_2))
    
    # 3. Stoktan fazla eklemeye çalışalım (Hata testi)
    sepete_ekle_3 = input(f"{telefon.ad} kaç adet eklemek istersiniz? ")
    musteri1.sepet.urun_ekle(telefon, int(sepete_ekle_3))

    # 4. Satın Alma İşlemi
    print("\n--- SATIN ALMA İŞLEMİ ---")
    onay = input("Sepeti onaylayıp satın almak istiyor musunuz? (e/h): ")
    if onay.lower() == 'e':
        musteri1.satin_al()

    # 5. Ürünlerin Son Stok Durumunu Kontrol Et
    print("\n--- SON STOK DURUMU ---")
    for urun in urunler:
        print(urun.detay_goster())
    
    # 6. Admin Stok Güncelliyor
    print("\n--- ADMIN İŞLEMİ ---")
    admin_islem = input("Admin stok güncellemesi yapmak istiyor musunuz? (e/h): ")
    if admin_islem.lower() == 'e':
        yeni_stok = int(input(f"{laptop.ad} için yeni stok miktarı: "))
        admin1.stok_guncelle(laptop, yeni_stok)
        print(laptop.detay_goster())