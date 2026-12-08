import json
import os
import random
import tkinter as tk
import tkinter.font as tkfont


# Kategorilere göre (kelime, simge) çiftlerinden oluşan Türkçe kelime havuzu
KATEGORILER = {
    "Meyveler": [
        ("Elma", "🍎"), ("Armut", "🍐"), ("Çilek", "🍓"), ("Muz", "🍌"),
        ("Kiraz", "🍒"), ("Karpuz", "🍉"), ("Portakal", "🍊"), ("Şeftali", "🍑"),
        ("Üzüm", "🍇"), ("Kavun", "🍈"), ("Ananas", "🍍"), ("Limon", "🍋"),
        ("Kivi", "🥝"), ("Mango", "🥭"), ("Avokado", "🥑"),
    ],
    "Hayvanlar": [
        ("Kedi", "🐱"), ("Köpek", "🐶"), ("Aslan", "🦁"), ("Kartal", "🦅"),
        ("Zürafa", "🦒"), ("Penguen", "🐧"), ("Yunus", "🐬"), ("Tilki", "🦊"),
        ("Kaplan", "🐯"), ("Tavşan", "🐰"), ("Fil", "🐘"), ("Ayı", "🐻"),
        ("Kurt", "🐺"), ("Kurbağa", "🐸"), ("At", "🐴"),
    ],
    "Renkler": [
        ("Mavi", "🔵"), ("Kırmızı", "🔴"), ("Yeşil", "🟢"), ("Sarı", "🟡"),
        ("Mor", "🟣"), ("Turuncu", "🟠"), ("Beyaz", "⚪"), ("Siyah", "⚫"),
        ("Kahverengi", "🟤"), ("Pembe", "💗"), ("Lacivert", "🟦"), ("Altın", "🟨"),
    ],
    "Eşyalar": [
        ("Sandalye", "🪑"), ("Kalem", "✏️"), ("Defter", "📓"), ("Lamba", "💡"),
        ("Çanta", "🎒"), ("Saat", "⌚"), ("Bardak", "🥛"), ("Anahtar", "🔑"),
        ("Kitap", "📖"), ("Telefon", "📱"), ("Bilgisayar", "💻"), ("Makas", "✂️"),
        ("Şemsiye", "☂️"), ("Gözlük", "👓"), ("Kilit", "🔒"),
    ],
}

# Zorluk seviyelerine göre oyun parametreleri ve canlı kart renkleri
ZORLUK_SEVIYELERI = {
    "Kolay": {
        "oyun_suresi": 75,
        "kelime_uretim_ms": 1300,
        "kelime_omur_ms": 5000,
        "maks_ekran_kart": 6,
        "hiz_etiketi": "Yavaş (1.3 sn)",
        "kalma_etiketi": "5.0 sn ekranda",
        "renk": "#34D399",
        "acik_bg": "#064E3B",
    },
    "Orta": {
        "oyun_suresi": 60,
        "kelime_uretim_ms": 950,
        "kelime_omur_ms": 3800,
        "maks_ekran_kart": 8,
        "hiz_etiketi": "Orta (0.95 sn)",
        "kalma_etiketi": "3.8 sn ekranda",
        "renk": "#38BDF8",
        "acik_bg": "#0C4A6E",
    },
    "Zor": {
        "oyun_suresi": 45,
        "kelime_uretim_ms": 650,
        "kelime_omur_ms": 2600,
        "maks_ekran_kart": 11,
        "hiz_etiketi": "Hızlı (0.65 sn)",
        "kalma_etiketi": "2.6 sn ekranda",
        "renk": "#FB7185",
        "acik_bg": "#881337",
    },
}

# Sabit oyun ve dosya ayarları
PENCERE_GENISLIK = 1080
PENCERE_YUKSEKLIK = 740
VARSAYILAN_OYUNCU_ADI = "Canan"
BASLANGIC_CAN = 3
DOGRU_PUAN = 10
SERI_ADIMI = 3
SERI_BONUS_PUAN = 15
MAKS_REKOR_SAYISI = 10
REKOR_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rekorlar.json")

# Canlı oyun alanı tema renkleri
ZEMIN_LACIVERT = "#0F172A"
PANEL_LACIVERT = "#1E1B4B"
KART_ZEMIN_KOYU = "#1E293B"
KART_KENAR_KOYU = "#334155"

# Oyun içi kelime kartları için canlı pastel temalar (doğru/yanlış ipucu vermemek için ortak)
KART_TEMALARI = [
    ("#FFFFFF", "#38BDF8", "#E0F2FE"),
    ("#F0FDF4", "#34D399", "#D1FAE5"),
    ("#FFFBEB", "#FBBF24", "#FEF3C7"),
    ("#F5F3FF", "#A78BFA", "#EDE9FE"),
    ("#FDF2F8", "#F472B6", "#FCE7F3"),
]


class KelimeYakalamaOyunu:
    """Tkinter tabanlı modern ve canlı Kelime Yakalama Oyunu ana sınıfı."""

    # Sınıfı başlatır, yazı tipini seçer, pencereyi ortalar ve arayüzü kurar.
    def __init__(self, pencere: tk.Tk) -> None:
        self.pencere = pencere
        self.pencere.title("Kelime Yakalama Oyunu")
        self.pencere.resizable(False, False)
        self.pencere.configure(bg=ZEMIN_LACIVERT)
        self.yazi_tipi = self._yazi_tipi_sec()
        self._pencereyi_ortala()

        # Rekor dosyası ve oyun durumu değişkenleri
        self.rekor_dosyasi = REKOR_DOSYASI
        self.oyun_aktif = False
        self.secili_zorluk = "Orta"
        self.oyuncu_adi = VARSAYILAN_OYUNCU_ADI
        self.isim_var = tk.StringVar(value="")
        self.isim_var.trace_add("write", self._isim_degisti)

        self.skor = 0
        self.can = BASLANGIC_CAN
        self.kalan_sure = ZORLUK_SEVIYELERI[self.secili_zorluk]["oyun_suresi"]
        self.hedef_kategori = "Meyveler"
        self.seri = 0
        self.en_yuksek_seri = 0
        self.dogru_sayisi = 0
        self.yanlis_sayisi = 0

        # Aktif zorluk zamanlama ayarları
        self.kelime_uretim_ms = ZORLUK_SEVIYELERI[self.secili_zorluk]["kelime_uretim_ms"]
        self.kelime_omur_ms = ZORLUK_SEVIYELERI[self.secili_zorluk]["kelime_omur_ms"]
        self.maks_ekran_kart = ZORLUK_SEVIYELERI[self.secili_zorluk]["maks_ekran_kart"]

        # Ekrandaki aktif kartları, geçici widget'ları ve zamanlayıcıları takip eder
        self.aktif_kelimeler = {}
        self.kelime_sayaci = 0
        self.sure_zamanlayici = None
        self.uretim_zamanlayici = None
        self.ekran_bilesenleri = []
        self.zorluk_kartlari = {}
        self.aktif_oyuncu_etiketi = None

        self._arayuz_olustur()
        self._baslangic_ekranini_goster()

    # Sistemde yüklü Türkçe uyumlu, yumuşak ve oyun hissi veren yazı tipini seçer.
    def _yazi_tipi_sec(self) -> str:
        mevcut = set(tkfont.families(self.pencere))
        tercihler = [
            "Nunito",
            "Quicksand",
            "Trebuchet MS",
            "Calibri",
            "Segoe UI Variable Display",
            "Segoe UI",
        ]
        for ad in tercihler:
            if ad in mevcut:
                return ad
        return "TkDefaultFont"

    # Uygulama penceresini ekranın tam ortasına konumlandırır.
    def _pencereyi_ortala(self) -> None:
        self.pencere.update_idletasks()
        ekran_g = self.pencere.winfo_screenwidth()
        ekran_y = self.pencere.winfo_screenheight()
        konum_x = max((ekran_g - PENCERE_GENISLIK) // 2, 0)
        konum_y = max((ekran_y - PENCERE_YUKSEKLIK) // 2, 0)
        self.pencere.geometry(f"{PENCERE_GENISLIK}x{PENCERE_YUKSEKLIK}+{konum_x}+{konum_y}")

    # Üst bilgi çubuğundaki renkli rozet etiketlerini ve orta Canvas oyun alanını oluşturur.
    def _arayuz_olustur(self) -> None:
        self.ust_panel = tk.Frame(self.pencere, bg=PANEL_LACIVERT, height=74)
        self.ust_panel.pack(fill="x", side="top")
        self.ust_panel.pack_propagate(False)

        # Alt ayırıcı parlak şerit
        tk.Frame(self.pencere, bg="#4338CA", height=2).pack(fill="x", side="top")

        sol_grup = tk.Frame(self.ust_panel, bg=PANEL_LACIVERT)
        sol_grup.pack(side="left", padx=14, pady=15)

        self.oyuncu_etiketi = self._rozet_etiket_olustur(
            sol_grup, f"Oyuncu: {self.oyuncu_adi}", "#1E3A8A", "#E0F2FE"
        )
        self.skor_etiketi = self._rozet_etiket_olustur(
            sol_grup, "Skor: 0", "#065F46", "#A7F3D0"
        )
        self.can_etiketi = self._rozet_etiket_olustur(
            sol_grup, f"Can: {BASLANGIC_CAN}", "#9F1239", "#FFE4E6"
        )
        self.seri_etiketi = self._rozet_etiket_olustur(
            sol_grup, "Seri: 0", "#5B21B6", "#EDE9FE"
        )
        self.sure_etiketi = self._rozet_etiket_olustur(
            sol_grup, f"Kalan Süre: {self.kalan_sure} sn", "#92400E", "#FEF3C7"
        )

        self.kategori_etiketi = self._rozet_etiket_olustur(
            self.ust_panel,
            f"Hedef Kategori: {self.hedef_kategori}",
            "#0F766E",
            "#CCFBF1",
            side="right",
            padx=16,
            pady=15,
        )

        # Ortadaki koyu lacivert Canvas oyun alanı
        self.canvas = tk.Canvas(
            self.pencere,
            bg=ZEMIN_LACIVERT,
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        # Sol fare tıklaması ve pencere boyut olaylarını dinle
        self.canvas.bind("<Button-1>", self.kelimeye_tikla)
        self.canvas.bind("<Configure>", self._canvas_ortala)

    # Üst panelde renkli ve ferah bir gösterge rozeti oluşturur.
    def _rozet_etiket_olustur(
        self,
        ebeveyn: tk.Frame,
        metin: str,
        bg: str,
        fg: str,
        side: str = "left",
        padx: int = 5,
        pady: int = 0,
    ) -> tk.Label:
        etiket = tk.Label(
            ebeveyn,
            text=metin,
            bg=bg,
            fg=fg,
            font=(self.yazi_tipi, 11, "bold"),
            padx=12,
            pady=6,
        )
        etiket.pack(side=side, padx=padx, pady=pady)
        return etiket

    # Canvas boyutu güncellendiğinde ortalanmış ekran penceresini ve arka planı hizalar.
    def _canvas_ortala(self, event: tk.Event) -> None:
        if self.canvas.find_withtag("merkez_ekran"):
            self.canvas.coords("merkez_ekran", event.width // 2, event.height // 2)

    # Koyu lacivert Canvas zeminine oyun kartlarıyla çakışmayan hafif dekoratif desenler çizer.
    def _arka_plan_susle(self) -> None:
        self.canvas.delete("arka_plan")
        genislik = self.canvas.winfo_width() or PENCERE_GENISLIK
        yukseklik = self.canvas.winfo_height() or (PENCERE_YUKSEKLIK - 76)

        # Köşelerde yumuşak vurgulu daireler
        dekorlar = [
            (-60, -60, 220, 220, "#172554"),
            (genislik - 180, -70, genislik + 70, 180, "#1E1B4B"),
            (-70, yukseklik - 170, 170, yukseklik + 70, "#172554"),
            (genislik - 200, yukseklik - 190, genislik + 60, yukseklik + 70, "#1E1B4B"),
        ]
        for x1, y1, x2, y2, renk in dekorlar:
            self.canvas.create_oval(
                x1, y1, x2, y2, fill=renk, outline="", tags="arka_plan"
            )

        # İnce oyun alanı çerçevesi
        self.canvas.create_rectangle(
            14,
            14,
            genislik - 14,
            yukseklik - 14,
            outline="#1E293B",
            width=2,
            tags="arka_plan",
        )
        self.canvas.tag_lower("arka_plan")

    # Canvas üzerine yumuşak yuvarlatılmış köşeli bir dikdörtgen çizer.
    def _yuvarlak_dikdortgen(
        self, x1: int, y1: int, x2: int, y2: int, yaricap: int = 16, **kwargs
    ) -> int:
        noktalar = [
            x1 + yaricap, y1,
            x2 - yaricap, y1,
            x2, y1,
            x2, y1 + yaricap,
            x2, y2 - yaricap,
            x2, y2,
            x2 - yaricap, y2,
            x1 + yaricap, y2,
            x1, y2,
            x1, y2 - yaricap,
            x1, y1 + yaricap,
            x1, y1,
        ]
        return self.canvas.create_polygon(noktalar, smooth=True, **kwargs)

    # İsim kutusu değiştikçe aktif oyuncu adını (boşsa "Canan") günceller.
    def _isim_degisti(self, *_args) -> None:
        girilen = self.isim_var.get().strip()
        self.oyuncu_adi = girilen or VARSAYILAN_OYUNCU_ADI

        if hasattr(self, "oyuncu_etiketi"):
            self.gostergeleri_guncelle()

        if self.aktif_oyuncu_etiketi is not None:
            try:
                self.aktif_oyuncu_etiketi.config(text=f"Aktif Oyuncu: {self.oyuncu_adi}")
            except tk.TclError:
                pass

    # Yerel JSON dosyasından rekor listesini okur ve puana göre sıralı döndürür.
    def _rekorlari_yukle(self) -> list:
        if not os.path.exists(self.rekor_dosyasi):
            return []
        try:
            with open(self.rekor_dosyasi, "r", encoding="utf-8") as dosya:
                veri = json.load(dosya)
            if not isinstance(veri, list):
                return []
        except (OSError, json.JSONDecodeError):
            return []

        temiz = []
        for kayit in veri:
            if isinstance(kayit, dict) and "oyuncu" in kayit and "skor" in kayit:
                temiz.append(
                    {
                        "oyuncu": str(kayit.get("oyuncu", VARSAYILAN_OYUNCU_ADI)),
                        "skor": int(kayit.get("skor", 0)),
                        "zorluk": str(kayit.get("zorluk", "Orta")),
                        "seri": int(kayit.get("seri", 0)),
                    }
                )

        temiz.sort(key=lambda r: (r["skor"], r["seri"]), reverse=True)
        return temiz[:MAKS_REKOR_SAYISI]

    # Oyun sonunda oyuncunun skorunu yerel rekor dosyasına ekler ve ilk 10'u saklar.
    def _rekor_kaydet(self) -> list:
        rekorlar = self._rekorlari_yukle()
        rekorlar.append(
            {
                "oyuncu": self.oyuncu_adi,
                "skor": self.skor,
                "zorluk": self.secili_zorluk,
                "seri": self.en_yuksek_seri,
            }
        )
        rekorlar.sort(key=lambda r: (r["skor"], r["seri"]), reverse=True)
        rekorlar = rekorlar[:MAKS_REKOR_SAYISI]

        try:
            with open(self.rekor_dosyasi, "w", encoding="utf-8") as dosya:
                json.dump(rekorlar, dosya, ensure_ascii=False, indent=2)
        except OSError:
            pass

        return rekorlar

    # Verilen ebeveyn içine 1., 2., 3. şeklinde sıralanmış şık rekor tablosu kartı çizer.
    def _rekor_paneli_olustur(
        self, ebeveyn: tk.Frame, gosterim_sayisi: int = 6
    ) -> tk.Frame:
        rekor_karti = tk.Frame(
            ebeveyn,
            bg=KART_ZEMIN_KOYU,
            highlightbackground="#F59E0B",
            highlightthickness=2,
            padx=18,
            pady=16,
            width=295,
        )
        self.ekran_bilesenleri.append(rekor_karti)

        tk.Label(
            rekor_karti,
            text="🏆 Rekor Sıralaması",
            font=(self.yazi_tipi, 15, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg="#FDE68A",
        ).pack(pady=(0, 12))

        rekorlar = self._rekorlari_yukle()[:gosterim_sayisi]
        if not rekorlar:
            tk.Label(
                rekor_karti,
                text="Henüz kayıtlı rekor yok.\nİlk rekoru sen kır!",
                font=(self.yazi_tipi, 11),
                bg=KART_ZEMIN_KOYU,
                fg="#94A3B8",
                justify="center",
                pady=24,
            ).pack(fill="both", expand=True)
            return rekor_karti

        madalyalar = {1: "🥇", 2: "🥈", 3: "🥉"}
        sira_renkleri = {1: "#FBBF24", 2: "#E2E8F0", 3: "#FDBA74"}

        for sira, kayit in enumerate(rekorlar, start=1):
            satir_bg = "#263349" if sira <= 3 else "#162032"
            satir = tk.Frame(rekor_karti, bg=satir_bg, padx=10, pady=7)
            satir.pack(fill="x", pady=3)

            sira_ikon = madalyalar.get(sira, f"{sira}.")
            renk = sira_renkleri.get(sira, "#CBD5E1")

            tk.Label(
                satir,
                text=f"{sira_ikon} {sira}." if sira <= 3 else f"{sira}.",
                font=(self.yazi_tipi, 10, "bold"),
                bg=satir_bg,
                fg=renk,
                width=5,
                anchor="w",
            ).pack(side="left")

            tk.Label(
                satir,
                text=f"{kayit['oyuncu']} ({kayit['zorluk']})",
                font=(self.yazi_tipi, 10, "bold"),
                bg=satir_bg,
                fg="#F8FAFC",
                anchor="w",
            ).pack(side="left", fill="x", expand=True)

            tk.Label(
                satir,
                text=f"{kayit['skor']} p",
                font=(self.yazi_tipi, 10, "bold"),
                bg=satir_bg,
                fg="#34D399",
                anchor="e",
            ).pack(side="right")

        return rekor_karti

    # Tüm öğeleri tam merkeze hizalanmış renkli başlangıç ekranını oluşturur.
    def _baslangic_ekranini_goster(self) -> None:
        self._zamanlayicilari_iptal_et()
        self._ekran_bilesenlerini_kaldir()
        self.oyun_aktif = False
        self.skor = 0
        self.can = BASLANGIC_CAN
        self.seri = 0
        self.kalan_sure = ZORLUK_SEVIYELERI[self.secili_zorluk]["oyun_suresi"]
        self.oyuncu_adi = self.isim_var.get().strip() or VARSAYILAN_OYUNCU_ADI
        self.gostergeleri_guncelle()

        self.canvas.delete("all")
        self.pencere.update_idletasks()
        self._arka_plan_susle()

        merkez_x = self.canvas.winfo_width() // 2
        merkez_y = self.canvas.winfo_height() // 2

        ana_cerceve = tk.Frame(self.canvas, bg=ZEMIN_LACIVERT)
        self.ekran_bilesenleri.append(ana_cerceve)

        # Sol ana oyun kurulum sütunu
        sol_sutun = tk.Frame(ana_cerceve, bg=ZEMIN_LACIVERT)
        sol_sutun.pack(side="left", padx=(0, 22))

        tk.Label(
            sol_sutun,
            text="✨ Kelime Yakalama Oyunu",
            font=(self.yazi_tipi, 28, "bold"),
            bg=ZEMIN_LACIVERT,
            fg="#F8FAFC",
        ).pack(pady=(0, 6))

        tk.Label(
            sol_sutun,
            text=(
                "Hedef kategoriye ait doğru kartları yakala, seri yap ve bonus puan kazan!\n"
                "Yanlış kart seçersen can kaybedersin ve serin sıfırlanır."
            ),
            font=(self.yazi_tipi, 11),
            bg=ZEMIN_LACIVERT,
            fg="#CBD5E1",
            justify="center",
        ).pack(pady=(0, 16))

        # Oyuncu adı giriş kartı
        isim_karti = tk.Frame(
            sol_sutun,
            bg=KART_ZEMIN_KOYU,
            highlightbackground="#38BDF8",
            highlightthickness=2,
            padx=20,
            pady=12,
        )
        isim_karti.pack(pady=(0, 16))
        self.ekran_bilesenleri.append(isim_karti)

        isim_satir = tk.Frame(isim_karti, bg=KART_ZEMIN_KOYU)
        isim_satir.pack()

        tk.Label(
            isim_satir,
            text="Oyuncu Adı:",
            font=(self.yazi_tipi, 11, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg="#E2E8F0",
        ).pack(side="left", padx=(0, 10))

        isim_giris = tk.Entry(
            isim_satir,
            textvariable=self.isim_var,
            font=(self.yazi_tipi, 12, "bold"),
            width=20,
            justify="center",
            bg="#0F172A",
            fg="#F8FAFC",
            insertbackground="#38BDF8",
            relief="flat",
            highlightbackground="#475569",
            highlightthickness=1,
        )
        isim_giris.pack(side="left", ipady=4)

        self.aktif_oyuncu_etiketi = tk.Label(
            isim_karti,
            text=f"Aktif Oyuncu: {self.oyuncu_adi}",
            font=(self.yazi_tipi, 10, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg="#38BDF8",
        )
        self.aktif_oyuncu_etiketi.pack(pady=(8, 0))

        tk.Label(
            isim_karti,
            text=f"(Boş bırakılırsa varsayılan olarak {VARSAYILAN_OYUNCU_ADI} kullanılır)",
            font=(self.yazi_tipi, 9),
            bg=KART_ZEMIN_KOYU,
            fg="#94A3B8",
        ).pack(pady=(2, 0))

        # Zorluk seviyesi kartları bölümü
        tk.Label(
            sol_sutun,
            text="Zorluk Seviyesi Seçin",
            font=(self.yazi_tipi, 13, "bold"),
            bg=ZEMIN_LACIVERT,
            fg="#F8FAFC",
        ).pack(pady=(0, 10))

        kartlar_satiri = tk.Frame(sol_sutun, bg=ZEMIN_LACIVERT)
        kartlar_satiri.pack(pady=(0, 20))
        self.ekran_bilesenleri.append(kartlar_satiri)

        self.zorluk_kartlari = {}
        for seviye in ("Kolay", "Orta", "Zor"):
            self._zorluk_karti_olustur(kartlar_satiri, seviye)

        self._zorluk_gorunumunu_guncelle()

        # Canlı başlat butonu
        baslat_butonu = self._buton_olustur(
            "Oyunu Başlat ▶",
            self.oyunu_baslat,
            14,
            38,
            12,
            "#10B981",
            "#059669",
            sol_sutun,
        )
        baslat_butonu.pack()

        # Sağ rekor sıralaması sütunu
        sag_sutun = tk.Frame(ana_cerceve, bg=ZEMIN_LACIVERT)
        sag_sutun.pack(side="right", fill="y", anchor="n", pady=(44, 0))
        rekor_paneli = self._rekor_paneli_olustur(sag_sutun, gosterim_sayisi=6)
        rekor_paneli.pack(fill="both", expand=True)

        self.canvas.create_window(
            merkez_x,
            merkez_y,
            window=ana_cerceve,
            anchor="center",
            tags="merkez_ekran",
        )

    # Başlangıç ekranı için tıklanabilir ve renkli bir zorluk seviyesi kartı oluşturur.
    def _zorluk_karti_olustur(self, ebeveyn: tk.Frame, seviye: str) -> None:
        ayar = ZORLUK_SEVIYELERI[seviye]

        kart = tk.Frame(
            ebeveyn,
            width=214,
            height=168,
            bg=KART_ZEMIN_KOYU,
            highlightbackground=KART_KENAR_KOYU,
            highlightthickness=2,
            padx=12,
            pady=12,
            cursor="hand2",
        )
        kart.pack(side="left", padx=8)
        kart.pack_propagate(False)
        self.ekran_bilesenleri.append(kart)

        durum_etiketi = tk.Label(
            kart,
            text="",
            font=(self.yazi_tipi, 9, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg=ayar["renk"],
            cursor="hand2",
        )
        durum_etiketi.pack(anchor="e")

        baslik_etiketi = tk.Label(
            kart,
            text=seviye,
            font=(self.yazi_tipi, 16, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg=ayar["renk"],
            cursor="hand2",
        )
        baslik_etiketi.pack(pady=(2, 10))

        bilgi_metni = (
            f"Süre: {ayar['oyun_suresi']} sn\n"
            f"Hız: {ayar['hiz_etiketi']}\n"
            f"Kart: Maks {ayar['maks_ekran_kart']} ({ayar['kalma_etiketi']})"
        )
        detay_etiketi = tk.Label(
            kart,
            text=bilgi_metni,
            font=(self.yazi_tipi, 10),
            bg=KART_ZEMIN_KOYU,
            fg="#CBD5E1",
            justify="center",
            cursor="hand2",
        )
        detay_etiketi.pack()

        for oge in (kart, durum_etiketi, baslik_etiketi, detay_etiketi):
            oge.bind("<Button-1>", lambda _e, s=seviye: self.zorluk_sec(s))

        self.zorluk_kartlari[seviye] = {
            "kart": kart,
            "durum": durum_etiketi,
            "baslik": baslik_etiketi,
            "detay": detay_etiketi,
        }

    # Seçilen zorluk seviyesini günceller ve kartların görsel vurgusunu yeniler.
    def zorluk_sec(self, seviye: str) -> None:
        self.secili_zorluk = seviye
        self.kalan_sure = ZORLUK_SEVIYELERI[seviye]["oyun_suresi"]
        self.gostergeleri_guncelle()
        self._zorluk_gorunumunu_guncelle()

    # Seçili zorluk kartını canlı renkle vurgular, diğerlerini düzenli koyu tonda bırakır.
    def _zorluk_gorunumunu_guncelle(self) -> None:
        for seviye, bilesenler in self.zorluk_kartlari.items():
            ayar = ZORLUK_SEVIYELERI[seviye]
            secili_mi = seviye == self.secili_zorluk

            if secili_mi:
                arka_plan = ayar["acik_bg"]
                kenar_rengi = ayar["renk"]
                kalinlik = 3
                durum_metni = "✓ SEÇİLİ"
                durum_rengi = ayar["renk"]
                detay_rengi = "#F8FAFC"
            else:
                arka_plan = KART_ZEMIN_KOYU
                kenar_rengi = KART_KENAR_KOYU
                kalinlik = 2
                durum_metni = "Seçmek için tıkla"
                durum_rengi = "#94A3B8"
                detay_rengi = "#CBD5E1"

            bilesenler["kart"].config(
                bg=arka_plan,
                highlightbackground=kenar_rengi,
                highlightthickness=kalinlik,
            )
            bilesenler["durum"].config(text=durum_metni, bg=arka_plan, fg=durum_rengi)
            bilesenler["baslik"].config(bg=arka_plan, fg=ayar["renk"])
            bilesenler["detay"].config(bg=arka_plan, fg=detay_rengi)

    # Üst paneldeki Oyuncu, Skor, Can, Seri, Kalan Süre ve Hedef Kategori rozetlerini günceller.
    def gostergeleri_guncelle(self) -> None:
        self.oyuncu_etiketi.config(text=f"Oyuncu: {self.oyuncu_adi}")
        self.skor_etiketi.config(text=f"Skor: {self.skor}")
        self.can_etiketi.config(text=f"Can: {self.can}")
        self.seri_etiketi.config(text=f"Seri: {self.seri}")
        self.sure_etiketi.config(text=f"Kalan Süre: {self.kalan_sure} sn")
        self.kategori_etiketi.config(text=f"Hedef Kategori: {self.hedef_kategori}")

    # Seçili zorluk ve oyuncu adıyla oyunu sıfırlar, zamanlayıcı döngülerini başlatır.
    def oyunu_baslat(self) -> None:
        self._zamanlayicilari_iptal_et()
        self._ekran_bilesenlerini_kaldir()
        self.canvas.delete("all")
        self._arka_plan_susle()
        self.aktif_kelimeler.clear()
        self.kelime_sayaci = 0

        self.oyuncu_adi = self.isim_var.get().strip() or VARSAYILAN_OYUNCU_ADI
        ayar = ZORLUK_SEVIYELERI[self.secili_zorluk]
        self.kelime_uretim_ms = ayar["kelime_uretim_ms"]
        self.kelime_omur_ms = ayar["kelime_omur_ms"]
        self.maks_ekran_kart = ayar["maks_ekran_kart"]

        self.skor = 0
        self.can = BASLANGIC_CAN
        self.kalan_sure = ayar["oyun_suresi"]
        self.seri = 0
        self.en_yuksek_seri = 0
        self.dogru_sayisi = 0
        self.yanlis_sayisi = 0
        self.hedef_kategori = random.choice(list(KATEGORILER.keys()))
        self.oyun_aktif = True

        self.gostergeleri_guncelle()
        self.kelime_olustur()
        self.uretim_zamanlayici = self.pencere.after(
            self.kelime_uretim_ms, self.kelime_uretim_dongusu
        )
        self.sure_zamanlayici = self.pencere.after(1000, self.sure_guncelle)

    # Her saniye kalan süreyi 1 azaltır ve süre sıfırlandığında oyunu bitirir.
    def sure_guncelle(self) -> None:
        if not self.oyun_aktif:
            return

        self.kalan_sure -= 1
        self.gostergeleri_guncelle()

        if self.kalan_sure <= 0:
            self.oyunu_bitir("Süre doldu!")
            return

        self.sure_zamanlayici = self.pencere.after(1000, self.sure_guncelle)

    # Oyun aktifken belirlenen aralıkla maksimum kart sınırına kadar yeni kart üretir.
    def kelime_uretim_dongusu(self) -> None:
        if not self.oyun_aktif:
            return

        if len(self.aktif_kelimeler) < self.maks_ekran_kart:
            self.kelime_olustur()

        self.uretim_zamanlayici = self.pencere.after(
            self.kelime_uretim_ms, self.kelime_uretim_dongusu
        )

    # Hedef veya tuzak kategoriden kelime seçip üstte simge, altta kelime olacak yuvarlak kart çizer.
    def kelime_olustur(self) -> None:
        if not self.oyun_aktif:
            return

        # %55 olasılıkla hedef kategoriden doğru kelime, %45 olasılıkla tuzak kelime seç
        dogru_mu = random.random() < 0.55
        if dogru_mu:
            havuz = KATEGORILER[self.hedef_kategori]
        else:
            diger_kategoriler = [k for k in KATEGORILER if k != self.hedef_kategori]
            tuzak_kategori = random.choice(diger_kategoriler)
            havuz = KATEGORILER[tuzak_kategori]

        aktif_metinler = {bilgi["metin"] for bilgi in self.aktif_kelimeler.values()}
        uygunlar = [oge for oge in havuz if oge[0] not in aktif_metinler]
        metin, simge = random.choice(uygunlar or havuz)

        konum = self._rastgele_konum_bul()
        if konum is None:
            return
        x, y = konum

        self.kelime_sayaci += 1
        kelime_etiketi = f"kelime_{self.kelime_sayaci}"
        kart_bg, kart_kenar, ust_bant = random.choice(KART_TEMALARI)

        # Üstte büyük simge, altta Türkçe uyumlu kalın kelime metni oluştur
        simge_id = self.canvas.create_text(
            x,
            y - 14,
            text=simge,
            font=("Segoe UI Emoji", 23),
            fill="#0F172A",
            tags=(kelime_etiketi, "kelime"),
        )
        yazi_id = self.canvas.create_text(
            x,
            y + 21,
            text=metin,
            font=(self.yazi_tipi, 12, "bold"),
            fill="#0F172A",
            tags=(kelime_etiketi, "kelime"),
        )

        yx1, _, yx2, _ = self.canvas.bbox(yazi_id)
        yari_genislik = max((yx2 - yx1) // 2 + 20, 62)
        kart_x1, kart_y1 = x - yari_genislik, y - 44
        kart_x2, kart_y2 = x + yari_genislik, y + 40

        # Derinlik gölgesi, yuvarlak kart gövdesi ve üst renk vurgusu çiz
        golge_id = self._yuvarlak_dikdortgen(
            kart_x1 + 4,
            kart_y1 + 5,
            kart_x2 + 4,
            kart_y2 + 5,
            yaricap=18,
            fill="#020617",
            outline="",
            tags=(kelime_etiketi, "kelime"),
        )
        kart_id = self._yuvarlak_dikdortgen(
            kart_x1,
            kart_y1,
            kart_x2,
            kart_y2,
            yaricap=18,
            fill=kart_bg,
            outline=kart_kenar,
            width=3,
            tags=(kelime_etiketi, "kelime"),
        )
        bant_id = self._yuvarlak_dikdortgen(
            kart_x1 + 6,
            kart_y1 + 4,
            kart_x2 - 6,
            kart_y1 + 14,
            yaricap=8,
            fill=ust_bant,
            outline="",
            tags=(kelime_etiketi, "kelime"),
        )

        # Katman sırasını ayarla: gölge -> kart -> üst bant -> simge & metin
        self.canvas.tag_lower(bant_id, simge_id)
        self.canvas.tag_lower(kart_id, bant_id)
        self.canvas.tag_lower(golge_id, kart_id)

        silme_zamanlayici = self.pencere.after(
            self.kelime_omur_ms,
            lambda tag=kelime_etiketi: self.kelime_kaldir(tag),
        )
        self.aktif_kelimeler[kelime_etiketi] = {
            "dogru_mu": dogru_mu,
            "metin": metin,
            "zamanlayici": silme_zamanlayici,
        }

    # Arka plan desenlerini yok sayarak mevcut kartlarla çakışmayan rastgele konum bulur.
    def _rastgele_konum_bul(self):
        genislik = self.canvas.winfo_width() or PENCERE_GENISLIK
        yukseklik = self.canvas.winfo_height() or (PENCERE_YUKSEKLIK - 76)
        kenar_x = 105
        kenar_y = 65

        if genislik <= kenar_x * 2 or yukseklik <= kenar_y * 2:
            return (genislik // 2, yukseklik // 2)

        for _ in range(30):
            x = random.randint(kenar_x, genislik - kenar_x)
            y = random.randint(kenar_y, yukseklik - kenar_y)
            cakisanlar = [
                oge_id
                for oge_id in self.canvas.find_overlapping(x - 92, y - 52, x + 92, y + 52)
                if "arka_plan" not in self.canvas.gettags(oge_id)
            ]
            if not cakisanlar:
                return (x, y)

        return None

    # Sol tıklanan kartı kontrol eder; puan, seri, bonus, can ve istatistikleri günceller.
    def kelimeye_tikla(self, event: tk.Event) -> None:
        if not self.oyun_aktif:
            return

        tiklanan_ogeler = self.canvas.find_overlapping(
            event.x - 1, event.y - 1, event.x + 1, event.y + 1
        )
        if not tiklanan_ogeler:
            return

        # En üstteki öğeden başlayarak aktif bir karta ait olup olmadığını bul
        secilen_etiket = None
        for oge_id in reversed(tiklanan_ogeler):
            for etiket in self.canvas.gettags(oge_id):
                if etiket in self.aktif_kelimeler:
                    secilen_etiket = etiket
                    break
            if secilen_etiket:
                break

        if not secilen_etiket:
            return

        kelime_bilgisi = self.aktif_kelimeler[secilen_etiket]
        if kelime_bilgisi["dogru_mu"]:
            self.dogru_sayisi += 1
            self.seri += 1
            if self.seri > self.en_yuksek_seri:
                self.en_yuksek_seri = self.seri

            kazanilan = DOGRU_PUAN
            mesaj = f"+{DOGRU_PUAN}"
            renk = "#4ADE80"

            # Her 3 üst üste doğru seçimde ekstra seri bonusu ekle
            if self.seri % SERI_ADIMI == 0:
                kazanilan += SERI_BONUS_PUAN
                mesaj = f"+{DOGRU_PUAN} (+{SERI_BONUS_PUAN} Seri Bonusu!)"
                renk = "#38BDF8"

            self.skor += kazanilan
            self._geri_bildirim_goster(event.x, event.y, mesaj, renk)
            self.kelime_kaldir(secilen_etiket)
        else:
            self.yanlis_sayisi += 1
            self.seri = 0
            self.can -= 1
            self._geri_bildirim_goster(event.x, event.y, "-1 Can", "#FB7185")
            self.kelime_kaldir(secilen_etiket)

        self.gostergeleri_guncelle()

        if self.can <= 0:
            self.oyunu_bitir("Canınız kalmadı!")

    # Tıklama noktasında kısa süreli parlak puan, bonus veya can geri bildirim metni gösterir.
    def _geri_bildirim_goster(self, x: int, y: int, mesaj: str, renk: str) -> None:
        bildirim_id = self.canvas.create_text(
            x,
            y - 12,
            text=mesaj,
            font=(self.yazi_tipi, 12, "bold"),
            fill=renk,
        )
        self.pencere.after(650, lambda oid=bildirim_id: self.canvas.delete(oid))

    # Verilen etikete sahip kartı Canvas üzerinden ve aktif kelime sözlüğünden siler.
    def kelime_kaldir(self, kelime_etiketi: str) -> None:
        bilgi = self.aktif_kelimeler.pop(kelime_etiketi, None)
        if bilgi:
            self._tek_zamanlayici_iptal(bilgi["zamanlayici"])
        self.canvas.delete(kelime_etiketi)

    # Tek bir Tkinter after zamanlayıcısını güvenli şekilde iptal eder.
    def _tek_zamanlayici_iptal(self, zamanlayici_id) -> None:
        if zamanlayici_id is not None:
            try:
                self.pencere.after_cancel(zamanlayici_id)
            except tk.TclError:
                pass

    # Canvas üzerine yerleştirilen geçici buton ve çerçeve widget'larını temizler.
    def _ekran_bilesenlerini_kaldir(self) -> None:
        self.aktif_oyuncu_etiketi = None
        for bilesen in self.ekran_bilesenleri:
            try:
                bilesen.destroy()
            except tk.TclError:
                pass
        self.ekran_bilesenleri.clear()
        self.zorluk_kartlari.clear()

    # Hover efektli, canlı renklere sahip modern bir Tkinter butonu oluşturur.
    def _buton_olustur(
        self,
        metin: str,
        komut,
        font_boyut: int,
        padx: int,
        pady: int,
        bg: str,
        active_bg: str,
        ebeveyn=None,
    ) -> tk.Button:
        buton = tk.Button(
            ebeveyn or self.canvas,
            text=metin,
            command=komut,
            font=(self.yazi_tipi, font_boyut, "bold"),
            bg=bg,
            fg="#FFFFFF",
            activebackground=active_bg,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        buton.bind("<Enter>", lambda _e, b=buton, c=active_bg: b.config(bg=c))
        buton.bind("<Leave>", lambda _e, b=buton, c=bg: b.config(bg=c))
        self.ekran_bilesenleri.append(buton)
        return buton

    # Aktif tüm zamanlayıcıları güvenli şekilde iptal eder.
    def _zamanlayicilari_iptal_et(self) -> None:
        self._tek_zamanlayici_iptal(self.sure_zamanlayici)
        self._tek_zamanlayici_iptal(self.uretim_zamanlayici)
        self.sure_zamanlayici = None
        self.uretim_zamanlayici = None

        for bilgi in list(self.aktif_kelimeler.values()):
            self._tek_zamanlayici_iptal(bilgi["zamanlayici"])

    # Oyunu durdurur, skoru kaydeder; istatistik özetini ve güncel rekor sıralamasını gösterir.
    def oyunu_bitir(self, sebep: str) -> None:
        self.oyun_aktif = False
        self._zamanlayicilari_iptal_et()
        self._ekran_bilesenlerini_kaldir()
        self.aktif_kelimeler.clear()
        self.canvas.delete("all")
        self._arka_plan_susle()
        self._rekor_kaydet()

        merkez_x = self.canvas.winfo_width() // 2
        merkez_y = self.canvas.winfo_height() // 2

        bitis_kapsayici = tk.Frame(self.canvas, bg=ZEMIN_LACIVERT)
        self.ekran_bilesenleri.append(bitis_kapsayici)

        # Sol istatistik özet kartı
        ozet_kart = tk.Frame(
            bitis_kapsayici,
            bg=KART_ZEMIN_KOYU,
            highlightbackground="#38BDF8",
            highlightthickness=2,
            padx=36,
            pady=26,
        )
        ozet_kart.pack(side="left", padx=(0, 20), fill="y")
        self.ekran_bilesenleri.append(ozet_kart)

        tk.Label(
            ozet_kart,
            text="Oyun Bitti",
            font=(self.yazi_tipi, 26, "bold"),
            bg=KART_ZEMIN_KOYU,
            fg="#FB7185",
        ).pack(pady=(0, 4))

        tk.Label(
            ozet_kart,
            text=f"{self.oyuncu_adi} • {sebep} ({self.secili_zorluk} Seviye)",
            font=(self.yazi_tipi, 11),
            bg=KART_ZEMIN_KOYU,
            fg="#CBD5E1",
        ).pack(pady=(0, 18))

        istatistik_kutusu = tk.Frame(ozet_kart, bg="#162032", padx=22, pady=14)
        istatistik_kutusu.pack(fill="x", pady=(0, 20))

        satir_verileri = [
            ("Toplam Skor", str(self.skor), "#34D399"),
            ("En Yüksek Seri", str(self.en_yuksek_seri), "#38BDF8"),
            ("Doğru Sayısı", str(self.dogru_sayisi), "#A7F3D0"),
            ("Yanlış Sayısı", str(self.yanlis_sayisi), "#FDA4AF"),
        ]
        for baslik, deger, renk in satir_verileri:
            satir = tk.Frame(istatistik_kutusu, bg="#162032")
            satir.pack(fill="x", pady=4)
            tk.Label(
                satir,
                text=baslik,
                font=(self.yazi_tipi, 12, "bold"),
                bg="#162032",
                fg="#E2E8F0",
            ).pack(side="left", padx=(0, 28))
            tk.Label(
                satir,
                text=deger,
                font=(self.yazi_tipi, 13, "bold"),
                bg="#162032",
                fg=renk,
            ).pack(side="right")

        buton_cerceve = tk.Frame(ozet_kart, bg=KART_ZEMIN_KOYU)
        buton_cerceve.pack()

        tekrar_butonu = self._buton_olustur(
            "Tekrar Oyna ↻",
            self.oyunu_baslat,
            12,
            24,
            10,
            "#10B981",
            "#059669",
            buton_cerceve,
        )
        tekrar_butonu.pack(side="left", padx=6)

        menu_butonu = self._buton_olustur(
            "Zorluk Değiştir",
            self._baslangic_ekranini_goster,
            12,
            18,
            10,
            "#6366F1",
            "#4F46E5",
            buton_cerceve,
        )
        menu_butonu.pack(side="left", padx=6)

        # Sağ güncel rekor sıralaması kartı
        rekor_paneli = self._rekor_paneli_olustur(bitis_kapsayici, gosterim_sayisi=6)
        rekor_paneli.pack(side="right", fill="y")

        self.canvas.create_window(
            merkez_x,
            merkez_y,
            window=bitis_kapsayici,
            anchor="center",
            tags="merkez_ekran",
        )


# Ana pencereyi başlatır ve Tkinter olay döngüsünü çalıştırır.
def main() -> None:
    pencere = tk.Tk()
    KelimeYakalamaOyunu(pencere)
    pencere.mainloop()


if __name__ == "__main__":
    main()
