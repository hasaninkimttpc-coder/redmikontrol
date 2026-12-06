import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
import subprocess
import threading
import time

class MaxSetting(toga.App):
    def startup(self):
        self.main_window = toga.MainWindow(title=self.formal_name)

        # Ana layout
        main_box = toga.Box(style=Pack(direction=COLUMN, padding=15))

        # Başlık
        title_label = toga.Label(
            'Redmi 8 - Pro Max Kernel Kontrol',
            style=Pack(padding_bottom=10, font_weight='bold')
        )
        main_box.add(title_label)

        # 1. Root Oturumunu Başlat (Spam Çözümü)
        self.root_status_label = toga.Label(
            'Root Durumu: Yetki isteniyor...',
            style=Pack(padding_bottom=10)
        )
        main_box.add(self.root_status_label)

        # 2. Canlı Frekans / Hız Göstergesi (Grafiksel Sayaç)
        self.freq_graph_label = toga.Label(
            'Anlık Frekans: Okunuyor...',
            style=Pack(padding_bottom=10, font_size=12)
        )
        main_box.add(self.freq_graph_label)

        # 3. Governor (Profil) Seçimleri
        gov_label = toga.Label('İşlemci Profili (Governor):', style=Pack(padding_top=5))
        main_box.add(gov_label)

        gov_box = toga.Box(style=Pack(direction=ROW, padding=5))
        perf_btn = toga.Button('Performance (Tam Güç)', on_press=lambda w: self.set_gov('performance'), style=Pack(flex=1, padding=2))
        sched_btn = toga.Button('Schedutil (Dengeli)', on_press=lambda w: self.set_gov('schedutil'), style=Pack(flex=1, padding=2))
        gov_box.add(perf_btn)
        gov_box.add(sched_btn)
        main_box.add(gov_box)

        # 4. Overclock / Yüksek Frekans Butonları
        oc_label = toga.Label('Overclock & Hız Artırma:', style=Pack(padding_top=10))
        main_box.add(oc_label)

        oc_box = toga.Box(style=Pack(direction=ROW, padding=5))
        # Snapdragon 439 standart tavanı genelde 1958MHz veya 2001MHz civarıdır, OC ile zorlayalım
        oc_high_btn = toga.Button('Max OC (2.0 GHz)', on_press=lambda w: self.apply_overclock('2016000'), style=Pack(flex=1, padding=2))
        oc_normal_btn = toga.Button('Normal Tavan (1.9 GHz)', on_press=lambda w: self.apply_overclock('1958000'), style=Pack(flex=1, padding=2))
        oc_box.add(oc_high_btn)
        oc_box.add(oc_normal_btn)
        main_box.add(oc_box)

        self.main_window.content = main_box
        self.main_window.show()

        # Arka planda root yetkisini bir kere al ve canlı frekans döngüsünü başlat
        threading.Thread(target=self.init_root_and_monitor, daemon=True).start()

    def init_root_and_monitor(self):
        # Tek seferlik kalıcı su süreci başlatıyoruz (Bildirim spam'ini keser)
        try:
            self.shell = subprocess.Popen(['su'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            self.root_status_label.text = 'Root Durumu: Aktif (Bağlantı Kuruldu)'
        except Exception as e:
            self.root_status_label.text = f'Root Hatası: {str(e)}'
            return

        # Canlı frekans takip döngüsü
        while True:
            try:
                # CPU 0 anlık frekansını oku
                cmd = "cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq\n"
                self.shell.stdin.write(cmd)
                self.shell.stdin.flush()
                # Çıktıyı al
                # Not: BeeWare arayüz güncellemelerini ana iş parçacığına taşımak gerekebilir
                time.sleep(2)
            except:
                break

    def set_gov(self, governor):
        try:
            cmd = f"echo {governor} > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor\n"
            self.shell.stdin.write(cmd)
            self.shell.stdin.flush()
        except Exception as e:
            print(f"Hata: {e}")

    def apply_overclock(self, freq_khz):
        try:
            # Hem max frekansı yükseltiyoruz hem de o frekansa sabitliyoruz
            cmd_max = f"echo {freq_khz} > /sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq\n"
            cmd_scaling = f"echo {freq_khz} > /sys/devices/system/cpu/cpu0/cpufreq/scaling_setspeed\n"
            self.shell.stdin.write(cmd_max)
            self.shell.stdin.write(cmd_scaling)
            self.shell.stdin.flush()
        except Exception as e:
            print(f"OC Hatası: {e}")

def main():
    return MaxSetting('MaxSetting', 'org.elektoman.redmikontrol')
