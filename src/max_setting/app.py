import os
import subprocess
import asyncio
import toga
from toga.style import Pack
from toga.style.pack import COLUMN, CENTER

class apk(toga.App):
    def startup(self):
        ana_kutu = toga.Box(style=Pack(direction=COLUMN, padding=20, alignment=CENTER))

        baslik = toga.Label(
            "REDMI 8 ROOT KONTROL",
            style=Pack(padding=(10, 0), font_size=18, font_weight="bold")
        )

        self.durum_etiketi = toga.Label(
            "Durum: Hazır",
            style=Pack(padding=(5, 0), font_size=14)
        )

        self.sicaklik_etiketi = toga.Label(
            "CPU Sıcaklığı: Ölçülüyor...",
            style=Pack(padding=(5, 0, 20, 0), font_size=14)
        )

        btn_buz = toga.Button(
            "❄️ BUZ MODU (Soğutma & Pil)",
            on_press=self.buz_modu,
            style=Pack(padding=10, width=280, height=55)
        )

        btn_dengeli = toga.Button(
            "⚖️ DENGELİ MOD (Günlük)",
            on_press=self.dengeli_mod,
            style=Pack(padding=10, width=280, height=55)
        )

        btn_oyun = toga.Button(
            "🔥 OYUN MODU (Maks. Güç)",
            on_press=self.oyun_modu,
            style=Pack(padding=10, width=280, height=55)
        )

        ana_kutu.add(baslik)
        ana_kutu.add(self.durum_etiketi)
        ana_kutu.add(self.sicaklik_etiketi)
        ana_kutu.add(btn_buz)
        ana_kutu.add(btn_dengeli)
        ana_kutu.add(btn_oyun)

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = ana_kutu
        self.main_window.show()

        # Arka planda her 2 saniyede bir sıcaklık güncellemesi başlat
        self.add_background_task(self.sicaklik_dongusu)

    def root_komut(self, komut):
        try:
            sonuc = subprocess.check_output(["su", "-c", komut], stderr=subprocess.STDOUT)
            return sonuc.decode("utf-8").strip()
        except Exception as e:
            return f"Hata: {e}"

    async def sicaklik_dongusu(self, widget, **kwargs):
        while True:
            ham_veri = self.root_komut("cat /sys/class/thermal/thermal_zone0/temp")
            try:
                derece = int(ham_veri) / 1000.0
                self.sicaklik_etiketi.text = f"CPU Sıcaklığı: {derece:.1f} °C"
            except Exception:
                self.sicaklik_etiketi.text = "CPU Sıcaklığı: Root İzni Bekleniyor"
            await asyncio.sleep(2)

    def buz_modu(self, widget):
        komutlar = [
            "echo powersave > /sys/devices/system/cpu/cpu4/cpufreq/scaling_governor",
            "echo 1209600 > /sys/devices/system/cpu/cpu4/cpufreq/scaling_max_freq",
            "echo 320000000 > /sys/class/kgsl/kgsl-3d0/max_gpuclk"
        ]
        for cmd in komutlar:
            self.root_komut(cmd)
        self.durum_etiketi.text = "Durum: ❄️ Buz Modu Aktif"

    def dengeli_mod(self, widget):
        komutlar = [
            "echo schedutil > /sys/devices/system/cpu/cpu4/cpufreq/scaling_governor",
            "echo 1958400 > /sys/devices/system/cpu/cpu4/cpufreq/scaling_max_freq",
            "echo 500000000 > /sys/class/kgsl/kgsl-3d0/max_gpuclk"
        ]
        for cmd in komutlar:
            self.root_komut(cmd)
        self.durum_etiketi.text = "Durum: ⚖️ Dengeli Mod Aktif"

    def oyun_modu(self, widget):
        komutlar = [
            "echo performance > /sys/devices/system/cpu/cpu4/cpufreq/scaling_governor",
            "echo 1958400 > /sys/devices/system/cpu/cpu4/cpufreq/scaling_max_freq",
            "echo 650000000 > /sys/class/kgsl/kgsl-3d0/max_gpuclk"
        ]
        for cmd in komutlar:
            self.root_komut(cmd)
        self.durum_etiketi.text = "Durum: 🔥 Oyun Modu Aktif"

def main():
    return apk()
