import json
from pathlib import Path


def muat_basis_pengetahuan(aturan="basis_aturan.json"):
    lokasi = Path(__file__).parent / aturan
    with open(lokasi, "r", encoding="utf-8") as file:
        return json.load(file)


class SistemPakarLaptop:
    def __init__(self, data_pengetahuan):
        self.kondisi = data_pengetahuan["kondisi"]
        self.profil_teknis = data_pengetahuan["profil_teknis"]
        self.solusi = data_pengetahuan["solusi"]
        self.aturan = data_pengetahuan["aturan"]
        self.reset()

    def reset(self):
        """Mengosongkan memori kerja saat memulai sesi konsultasi baru."""
        self.fakta = {kode: False for kode in self.kondisi}
        self.bukti = {}
        self.jejak_aturan = []

    def nama_fakta(self, kode):
        if kode in self.kondisi:
            return f"{kode} ({self.kondisi[kode]})"
        if kode in self.profil_teknis:
            return f"{kode} ({self.profil_teknis[kode]})"
        if kode in self.solusi:
            return f"{kode} ({self.solusi[kode]['kelas']})"
        return kode

    def set_fakta(self, kode, nilai=True):
        self.fakta[kode] = nilai

    def forward_chaining(self):
        """Menelusuri aturan secara maju dari fakta awal menuju rekomendasi akhir."""
        berubah = True
        while berubah:
            berubah = False
            for r in self.aturan:
                target = r["maka"]
                if self.fakta.get(target) is True:
                    continue

                if all(self.fakta.get(k) is True for k in r["jika"]):
                    self.fakta[target] = True
                    self.bukti[target] = r
                    self.jejak_aturan.append(r)
                    berubah = True

        return [kode for kode in self.solusi if self.fakta.get(kode) is True]

    def jelaskan_mengapa(self, daftar_kode):
        """Menampilkan aturan yang terkait dengan kelompok pilihan menu saat pengguna mengetik 'm'."""
        aturan_terkait = [
            r for r in self.aturan
            if any(k in r["jika"] for k in daftar_kode)
        ]
        print("\n[Penjelasan Mengapa Pilihan Ini Ditanyakan]")
        print("Input ini menjadi syarat premis untuk mengevaluasi aturan berikut:")
        for r in aturan_terkait:
            premis = " DAN ".join(self.nama_fakta(k) for k in r["jika"])
            print(f"  - {r['id']}: JIKA {premis} MAKA {self.nama_fakta(r['maka'])}")
        print()

    def jelaskan_bagaimana(self, kode, indent="  "):
        """Menelusuri balik pohon aturan dari kesimpulan akhir hingga fakta input."""
        aturan_pembukti = self.bukti.get(kode)
        if aturan_pembukti is None:
            print(f"{indent}- {self.nama_fakta(kode)} -> Dipilih oleh pengguna")
            return

        print(f"{indent}- {self.nama_fakta(kode)} <- Dibuktikan oleh aturan {aturan_pembukti['id']}")
        for k in aturan_pembukti["jika"]:
            self.jelaskan_bagaimana(k, indent + "    ")


def input_pilihan(sistem, judul, daftar_opsi):
    kode_opsi = [kode for kode, _ in daftar_opsi]

    print(f"\n{judul}")
    for nomor, (_, label) in enumerate(daftar_opsi, start=1):
        print(f"  {nomor}. {label}")

    while True:
        pilih = input(
            f"\nMasukkan pilihan (1-{len(daftar_opsi)}) atau 'm' untuk penjelasan: "
        ).strip().lower()

        if pilih == "m":
            sistem.jelaskan_mengapa(kode_opsi)
            continue

        if pilih.isdigit() and 1 <= int(pilih) <= len(daftar_opsi):
            return daftar_opsi[int(pilih) - 1][0]

        print("Input tidak valid. Silakan masukkan nomor pilihan yang tersedia.")

def tanya_ulang_sesi():
    while True:
        jawab = input(
            "\nApakah Anda ingin kembali ke sesi awal untuk konsultasi lagi? (y/t): "
        ).strip().lower()
        if jawab in ("y", "t"):
            return jawab == "y"
        print("Ketik 'y' untuk kembali ke sesi awal atau 't' untuk keluar program.")


def konsultasi():
    data = muat_basis_pengetahuan()
    sistem = SistemPakarLaptop(data)

    opsi_kebutuhan = [
        ("K01", "Laptop Pelajar"),
        ("K02", "Laptop Pekerja Kantor"),
        ("K03", "Laptop Pekerja Lapangan"),
        ("K04", "Laptop Konten Kreator"),
        ("K05", "Laptop Editor"),
        ("K06", "Laptop Gaming"),
    ]

    opsi_budget = [
        ("K07", "Di bawah Rp 6.000.000"),
        ("K08", "Rp 6.000.000 - Rp 10.000.000"),
        ("K09", "Rp 10.000.000 - Rp 15.000.000"),
        ("K10", "Di atas Rp 15.000.000"),
    ]

    while True:
        sistem.reset()

        print("  SISTEM PAKAR REKOMENDASI SPESIFIKASI LAPTOP")
        print("  Ketik 'm' pada pilihan menu untuk melihat alasan (Mengapa?)")
    

        kode_kebutuhan = input_pilihan(
            sistem, "Pilih kebutuhan utama laptop Anda:", opsi_kebutuhan
        )
        sistem.set_fakta(kode_kebutuhan, True)

        kode_budget = input_pilihan(
            sistem, "Pilih rentang budget yang tersedia:", opsi_budget
        )
        sistem.set_fakta(kode_budget, True)

        hasil_rekomendasi = sistem.forward_chaining()

        print("  HASIL ANALISIS & REKOMENDASI SISTEM PAKAR")

        if not hasil_rekomendasi:
            print("Maaf, sistem tidak dapat menyimpulkan rekomendasi laptop yang sesuai.")
            print("Alasan: Kombinasi kebutuhan dan budget Anda tidak terpenuhi oleh aturan")
            print("yang tersedia (misalnya kebutuhan grafis/editing berat dengan budget terbatas).")
        else:
            for kode_solusi in hasil_rekomendasi:
                info = sistem.solusi[kode_solusi]
                print(f"Rekomendasi Kelas : {kode_solusi} - {info['kelas']}")
                print(f"Spesifikasi Min.  : {info['spesifikasi']}")
                print("Contoh Unit di Pasaran:")
                for unit in info["rekomendasi"]:
                    print(f"  * {unit}")
                print("\nPenjelasan (Bagaimana kesimpulan ini didapat?):")
                sistem.jelaskan_bagaimana(kode_solusi)

    
        if not tanya_ulang_sesi():
            print("\nTerima kasih telah menggunakan Sistem Pakar Rekomendasi Laptop.")
            break


if __name__ == "__main__":
    konsultasi()