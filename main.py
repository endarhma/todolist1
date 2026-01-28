import json
import os
from datetime import datetime

TASKS_FILE = "tasks.json"

def load_tasks():
    """Memuat data tugas dari file JSON"""
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    """Menyimpan data tugas ke file JSON"""
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

def hitung_waktu_tersisa(deadline_str):
    """Menghitung waktu tersisa sampai deadline"""
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
        sekarang = datetime.now()
        
        if deadline < sekarang:
            return "OVERDUE", None, 0
        
        selisih = deadline - sekarang
        hari = selisih.days
        jam = selisih.seconds // 3600
        menit = (selisih.seconds % 3600) // 60
        
        waktu_str = ""
        if hari > 0:
            waktu_str = f"{hari}h {jam}j {menit}m"
        else:
            waktu_str = f"{jam}j {menit}m"
        
        return waktu_str, selisih.total_seconds(), hari
    except:
        return "Invalid", None, 0

def print_border(width=100):
    """Mencetak garis pemisah"""
    print("=" * width)

def print_table_header():
    """Mencetak header tabel"""
    header = f"{'No':<4} | {'Nama Tugas':<20} | {'Mata Pelajaran':<18} | {'Pemberi Tugas':<15} | {'Deadline':<16} | {'Sisa Waktu':<15} | {'Status':<10}"
    print(header)
    print("-" * 115)

def print_table_row(no, nama, mapel, pemberi, deadline, sisa_waktu, status):
    """Mencetak satu baris tabel"""
    row = f"{no:<4} | {nama[:19]:<20} | {mapel[:17]:<18} | {pemberi[:14]:<15} | {deadline:<16} | {sisa_waktu:<15} | {status:<10}"
    print(row)

def check_alerts(tasks):
    """Menampilkan peringatan untuk tugas yang mendekati deadline"""
    print("\n")
    print_border()
    print("🔔 PERINGATAN DEADLINE YANG MENDEKATI")
    print_border()
    
    alerts = []
    for i, task in enumerate(tasks, 1):
        status, sisa_detik, hari = hitung_waktu_tersisa(task['deadline'])
        
        if status == "OVERDUE":
            alerts.append(f"⚠️  [{i}] '{task['nama_tugas'].upper()}' - DEADLINE SUDAH TERLEWAT! ({task['deadline']})")
        elif sisa_detik is not None and sisa_detik <= 86400 and sisa_detik > 0:  # Kurang dari 24 jam
            alerts.append(f"⏰ [{i}] '{task['nama_tugas'].upper()}' deadline {status}!")
    
    if alerts:
        for alert in alerts:
            print(alert)
    else:
        print("✓ Semua tugas masih tepat waktu!")
    
    print_border()
    print()

def tampilkan_tugas(tasks):
    """Menampilkan semua tugas dalam format tabel"""
    if not tasks:
        print("\n❌ Tidak ada tugas!\n")
        return
    
    print("\n")
    print_border()
    print("📋 DAFTAR SEMUA TUGAS")
    print_border()
    print_table_header()
    
    for i, task in enumerate(tasks, 1):
        status_waktu, _, _ = hitung_waktu_tersisa(task['deadline'])
        
        if status_waktu == "OVERDUE":
            status = "🔴 OVERDUE"
        elif "INVALID" in status_waktu.upper():
            status = "⚪ INVALID"
        else:
            # Cek apakah mendekati deadline
            try:
                deadline = datetime.strptime(task['deadline'], "%Y-%m-%d %H:%M")
                sisa = (deadline - datetime.now()).total_seconds()
                if sisa <= 86400 and sisa > 0:
                    status = "🟡 URGENT"
                elif sisa > 86400:
                    status = "🟢 OK"
                else:
                    status = "🔴 OVER"
            except:
                status = "❓ ERROR"
        
        print_table_row(i, task['nama_tugas'], task['mata_pelajaran'], 
                       task['pemberi_tugas'], task['deadline'], status_waktu, status)
    
    print_border()
    print()

def tambah_tugas(tasks):
    """Menambah tugas baru"""
    print("\n")
    print("-" * 50)
    print("📝 TAMBAH TUGAS BARU")
    print("-" * 50)
    
    nama_tugas = input("Nama Tugas: ").strip()
    if not nama_tugas:
        print("❌ Nama tugas tidak boleh kosong!")
        return tasks
    
    mata_pelajaran = input("Mata Pelajaran: ").strip()
    if not mata_pelajaran:
        print("❌ Mata pelajaran tidak boleh kosong!")
        return tasks
    
    pemberi_tugas = input("Pemberi Tugas: ").strip()
    if not pemberi_tugas:
        print("❌ Pemberi tugas tidak boleh kosong!")
        return tasks
    
    while True:
        deadline = input("Deadline (YYYY-MM-DD HH:MM): ").strip()
        try:
            datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            break
        except ValueError:
            print("❌ Format salah! Gunakan format: YYYY-MM-DD HH:MM (contoh: 2026-01-28 15:30)")
    
    task_baru = {
        "nama_tugas": nama_tugas,
        "mata_pelajaran": mata_pelajaran,
        "pemberi_tugas": pemberi_tugas,
        "deadline": deadline
    }
    
    tasks.append(task_baru)
    save_tasks(tasks)
    print(f"✓ Tugas '{nama_tugas}' berhasil ditambahkan!\n")
    return tasks

def hapus_tugas(tasks):
    """Menghapus tugas"""
    if not tasks:
        print("\n❌ Tidak ada tugas untuk dihapus!\n")
        return tasks
    
    tampilkan_tugas(tasks)
    
    try:
        nomor = int(input("Masukkan nomor tugas yang ingin dihapus: "))
        if 1 <= nomor <= len(tasks):
            tugas_dihapus = tasks.pop(nomor - 1)
            save_tasks(tasks)
            print(f"✓ Tugas '{tugas_dihapus['nama_tugas']}' berhasil dihapus!\n")
        else:
            print(f"❌ Nomor tugas tidak valid! (1-{len(tasks)})\n")
    except ValueError:
        print("❌ Input tidak valid! Masukkan nomor.\n")
    
    return tasks

def edit_tugas(tasks):
    """Mengedit tugas"""
    if not tasks:
        print("\n❌ Tidak ada tugas untuk diedit!\n")
        return tasks
    
    tampilkan_tugas(tasks)
    
    try:
        nomor = int(input("Masukkan nomor tugas yang ingin diedit: "))
        if 1 <= nomor <= len(tasks):
            task = tasks[nomor - 1]
            print(f"\n📋 Mengedit: {task['nama_tugas']}")
            print("-" * 50)
            print("(Tekan Enter jika tidak ingin mengubah)")
            print("-" * 50)
            
            nama_baru = input(f"Nama Tugas [{task['nama_tugas']}]: ").strip()
            if nama_baru:
                task['nama_tugas'] = nama_baru
            
            mapel_baru = input(f"Mata Pelajaran [{task['mata_pelajaran']}]: ").strip()
            if mapel_baru:
                task['mata_pelajaran'] = mapel_baru
            
            pemberi_baru = input(f"Pemberi Tugas [{task['pemberi_tugas']}]: ").strip()
            if pemberi_baru:
                task['pemberi_tugas'] = pemberi_baru
            
            deadline_baru = input(f"Deadline [{task['deadline']}]: ").strip()
            if deadline_baru:
                try:
                    datetime.strptime(deadline_baru, "%Y-%m-%d %H:%M")
                    task['deadline'] = deadline_baru
                except ValueError:
                    print("❌ Format deadline salah, tidak diubah!")
            
            save_tasks(tasks)
            print(f"✓ Tugas berhasil diedit!\n")
        else:
            print(f"❌ Nomor tugas tidak valid! (1-{len(tasks)})\n")
    except ValueError:
        print("❌ Input tidak valid! Masukkan nomor.\n")
    
    return tasks

def urutkan_tugas(tasks):
    """Mengurutkan tugas berdasarkan deadline"""
    if not tasks:
        print("\n❌ Tidak ada tugas untuk diurutkan!\n")
        return tasks
    
    tasks_sorted = sorted(tasks, key=lambda x: datetime.strptime(x['deadline'], "%Y-%m-%d %H:%M"))
    save_tasks(tasks_sorted)
    print("\n✓ Tugas berhasil diurutkan berdasarkan deadline!\n")
    return tasks_sorted

def lihat_ringkasan(tasks):
    """Menampilkan ringkasan tugas"""
    if not tasks:
        print("\n❌ Tidak ada tugas!\n")
        return
    
    print("\n")
    print_border()
    print("📊 RINGKASAN TUGAS")
    print_border()
    
    total = len(tasks)
    overdue = 0
    urgent = 0
    ok = 0
    
    for task in tasks:
        status, sisa_detik, _ = hitung_waktu_tersisa(task['deadline'])
        if status == "OVERDUE":
            overdue += 1
        elif sisa_detik is not None and sisa_detik <= 86400:
            urgent += 1
        else:
            ok += 1
    
    print(f"Total Tugas       : {total}")
    print(f"🔴 Overdue        : {overdue}")
    print(f"🟡 Urgent (<24j)  : {urgent}")
    print(f"🟢 OK (>24j)      : {ok}")
    print_border()
    print()

def menu_utama():
    """Menu utama aplikasi"""
    tasks = load_tasks()
    
    while True:
        print("\n")
        print_border()
        print("📚 APLIKASI DAFTAR TUGAS (TODO LIST)")
        print_border()
        print("1. 📋 Lihat Semua Tugas")
        print("2. ➕ Tambah Tugas Baru")
        print("3. ❌ Hapus Tugas")
        print("4. ✏️  Edit Tugas")
        print("5. 🔄 Urutkan Tugas (Berdasarkan Deadline)")
        print("6. 🔔 Lihat Peringatan Deadline")
        print("7. 📊 Lihat Ringkasan")
        print("8. 🚪 Keluar")
        print_border()
        
        pilihan = input("Pilih menu (1-8): ").strip()
        
        if pilihan == '1':
            check_alerts(tasks)
            tampilkan_tugas(tasks)
        elif pilihan == '2':
            tasks = tambah_tugas(tasks)
        elif pilihan == '3':
            tasks = hapus_tugas(tasks)
        elif pilihan == '4':
            tasks = edit_tugas(tasks)
        elif pilihan == '5':
            tasks = urutkan_tugas(tasks)
        elif pilihan == '6':
            check_alerts(tasks)
        elif pilihan == '7':
            lihat_ringkasan(tasks)
        elif pilihan == '8':
            print("\n👋 Terima kasih telah menggunakan Aplikasi TODO LIST!\n")
            break
        else:
            print("\n❌ Pilihan tidak valid! Pilih menu 1-8.\n")

if __name__ == "__main__":
    menu_utama()
