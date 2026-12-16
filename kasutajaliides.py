# Projekt: Õpiralli
# Autorid: Kristho Kaldmaa ja Rasmus Zirel
# Fail: Graafiline kasutajaliides
# Abivahendid: Tehisaru kasutatud Tkinteri edetabeli
# ja edenemisriba loomisel ning täiustamisel.
# Täpsem kirjeldus Moodle'i esituses.

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from andmed import laadi_andmed, salvesta_andmed
from game_logic import (
    loo_kasutaja as loo_kasutaja_loogika,
    lisa_oppimine,
    uuenda_energiakadu,
    kasutaja_info,
    edetabel,
)


# Kasutajate andmed laetakse ühe korra programmi avamisel.
andmed = laadi_andmed()
kasutajad = andmed["kasutajad"]
aktuaalne_kasutaja = None


def uuenda_energia_ja_salvesta():
    """Uuendab õppimispausist tuleneva energiakao ja salvestab."""
    uuenda_energiakadu(andmed)
    salvesta_andmed(andmed)


# Kui programm oli pikalt suletud, arvestatakse energiakadu avamisel.
uuenda_energia_ja_salvesta()


def jargmise_tiitli_piir(energia):
    """Leiab järgmise tiitli punktipiiri progressiriba jaoks."""
    for piir in (1000, 2000, 3500, 5000, 7000, 10000):
        if energia < piir:
            return piir
    return 10000


def uuenda_rippmenuud():
    """Uuendab kasutajate nimekirja valikus."""
    nimed = list(kasutajad.keys())
    valik_combo["values"] = nimed
    if nimed:
        valik_combo.current(len(nimed) - 1)
    else:
        valik_combo.set("")


def loo_kasutaja():
    """Loob kasutaja, salvestab andmed ja uuendab valikut."""
    nimi = sisend_uus_kasutaja.get().strip()
    try:
        loo_kasutaja_loogika(andmed, nimi)
    except ValueError as viga:
        messagebox.showwarning("Hoiatus", str(viga))
        return

    salvesta_andmed(andmed)
    sisend_uus_kasutaja.delete(0, tk.END)
    uuenda_rippmenuud()
    valik_combo.set(nimi)
    messagebox.showinfo("Kasutaja loodud", f"Kasutaja '{nimi}' loodi! Nüüd saad mängu siseneda.")


def uuenda_profiili_silti():
    """Kuvab hetkel valitud kasutaja energia, tiitli ja õppimisaja."""
    if aktuaalne_kasutaja is None:
        return

    info = kasutaja_info(andmed, aktuaalne_kasutaja)
    ep = info["energia"]
    siht = jargmise_tiitli_piir(ep)
    punkte = f"{ep} / {siht} EP" if ep < 10000 else f"{ep} EP (maksimaalne tiitel)"

    silt_profiil.config(text=f"{info['nimi']}  •  {info['tiitel']}  ({punkte})")
    progress_riba["maximum"] = siht
    progress_riba["value"] = min(ep, siht)
    silt_tana_opitud.config(text=f"Täna õpitud: {info['tana_minutid']} min")


def uuenda_sessioonide_nimekirja():
    """Laeb valitud kasutaja tänased sessioonid salvestatud andmetest."""
    nimekiri_box.delete(0, tk.END)
    if aktuaalne_kasutaja is None:
        return

    tana = datetime.now().date().isoformat()
    paev = kasutajad[aktuaalne_kasutaja]["paevad"].get(tana, {})
    for sessioon in paev.get("sessioonid", []):
        nimekiri_box.insert(tk.END, f"• {sessioon['aine']}: {sessioon['minutid']} min")


def sisene_mangu():
    """Avab valitud kasutaja mänguvaate."""
    global aktuaalne_kasutaja
    valitud = valik_combo.get().strip()
    if valitud not in kasutajad:
        messagebox.showwarning("Hoiatus", "Vali rippmenüüst kasutaja või loo uus!")
        return

    aktuaalne_kasutaja = valitud
    uuenda_energia_ja_salvesta()
    uuenda_profiili_silti()
    uuenda_sessioonide_nimekirja()
    raam_kasutaja.pack_forget()
    raam_mang.pack(fill="both", expand=True)


def vaheta_kasutajat():
    """Naaseb kasutaja valimise vaatesse."""
    raam_mang.pack_forget()
    uuenda_rippmenuud()
    raam_kasutaja.pack(fill="both", expand=True)


def lisa_sessioon():
    """Lisab õppimise, arvutab kohe punktid ja salvestab."""
    aine = sisend_aine.get().strip()
    minutid_tekst = sisend_minutid.get().strip()
    if not aine or not minutid_tekst:
        messagebox.showwarning("Hoiatus", "Palun täida mõlemad väljad!")
        return

    try:
        minutid = int(minutid_tekst)
        punktid = lisa_oppimine(andmed, aktuaalne_kasutaja, aine, minutid)
    except ValueError as viga:
        messagebox.showerror("Viga", str(viga))
        return

    salvesta_andmed(andmed)
    uuenda_profiili_silti()
    uuenda_sessioonide_nimekirja()
    sisend_aine.delete(0, tk.END)
    sisend_minutid.delete(0, tk.END)
    messagebox.showinfo("Õppimine lisatud", f"Lisandus {punktid} EP!")


def ava_statistika():
    """Näitab valitud kasutaja õpitud aega ja energiat."""
    uuenda_energia_ja_salvesta()
    uuenda_profiili_silti()
    info = kasutaja_info(andmed, aktuaalne_kasutaja)

    aken_stat = tk.Toplevel(aken)
    aken_stat.title("Kasutaja statistika")
    aken_stat.geometry("340x250")
    aken_stat.configure(bg="#f1f5f9")

    tk.Label(
        aken_stat,
        text="Kasutaja statistika",
        font=("Times New Roman", 15, "bold"),
        bg="#f1f5f9",
        fg="#0f172a",
    ).pack(pady=(15, 10))

    raam_info = tk.Frame(aken_stat, bg="#e2e8f0", padx=15, pady=12, relief="groove", bd=1)
    raam_info.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    read = [
        f"Nimi: {info['nimi']}",
        f"Energia: {info['energia']} EP",
        f"Tiitel: {info['tiitel']}",
        f"Täna õpitud: {info['tana_minutid']} min",
        f"Kokku õpitud: {info['kogu_minutid']} min",
    ]
    for rida in read:
        tk.Label(
            raam_info, text=rida, font=("Times New Roman", 11, "bold"),
            bg="#e2e8f0", fg="#1e293b", anchor="w"
        ).pack(fill="x", pady=3)


def ava_edetabel():
    """Näitab kasutajaid energiapunktide järgi järjestatuna."""
    uuenda_energia_ja_salvesta()
    if aktuaalne_kasutaja is not None:
        uuenda_profiili_silti()

    aken_edetabel = tk.Toplevel(aken)
    aken_edetabel.title("Edetabel")
    aken_edetabel.geometry("420x320")
    aken_edetabel.configure(bg="#f1f5f9")

    tk.Label(
        aken_edetabel, text="Mängijate edetabel",
        font=("Times New Roman", 15, "bold"),
        bg="#f1f5f9", fg="#0f172a"
    ).pack(pady=10)

    veerud = ("koht", "nimi", "energia", "tiitel")
    tabel = ttk.Treeview(aken_edetabel, columns=veerud, show="headings", height=8)
    tabel.heading("koht", text="Koht")
    tabel.heading("nimi", text="Kasutaja")
    tabel.heading("energia", text="Energia")
    tabel.heading("tiitel", text="Tiitel")
    tabel.column("koht", width=45, anchor="center")
    tabel.column("nimi", width=110)
    tabel.column("energia", width=85, anchor="center")
    tabel.column("tiitel", width=145)
    tabel.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    for koht, mangija in enumerate(edetabel(andmed), start=1):
        tabel.insert("", tk.END, values=(
            f"{koht}.", mangija["nimi"], f"{mangija['energia']} EP", mangija["tiitel"]
        ))


# pealeht
aken = tk.Tk()
aken.title("Õpiralli")
aken.geometry("420x540")
aken.configure(bg="#f1f5f9")


# esaab kasutaja valida voi uue teha
raam_kasutaja = tk.Frame(aken, bg="#f1f5f9")
raam_kasutaja.pack(fill="both", expand=True)

tk.Label(raam_kasutaja, text="Õpiralli", font=("Times New Roman", 18, "bold"), bg="#f1f5f9", fg="#0f172a").pack(pady=(35, 25))

raam_valik = tk.Frame(raam_kasutaja, bg="#f1f5f9")
raam_valik.pack(fill="x", padx=30)

tk.Label(raam_valik, text="Vali olemasolev kasutaja:", bg="#f1f5f9", font=("Times New Roman", 11, "bold")).pack(anchor="w")
valik_combo = ttk.Combobox(raam_valik, state="readonly", font=("Times New Roman", 11))
valik_combo.pack(fill="x", pady=(4, 10))

tk.Button(
    raam_valik,
    text="Sisene mängu",
    command=sisene_mangu,
    bg="#10b981",
    fg="white",
    font=("Times New Roman", 12, "bold"),
    pady=5,
    cursor="hand2"
).pack(fill="x", pady=(0, 25))

tk.Label(raam_valik, text="Või loo uus kasutaja:", bg="#f1f5f9", font=("Times New Roman", 11, "bold")).pack(anchor="w")
sisend_uus_kasutaja = tk.Entry(raam_valik, font=("Times New Roman", 11))
sisend_uus_kasutaja.pack(fill="x", pady=(4, 10))

tk.Button(
    raam_valik,
    text="Loo uus kasutaja",
    command=loo_kasutaja,
    bg="#2563eb",
    fg="white",
    font=("Times New Roman", 11, "bold"),
    pady=5,
    cursor="hand2"
).pack(fill="x")


# pohimangu osa
raam_mang = tk.Frame(aken, bg="#f1f5f9")

pealkiri = tk.Label(raam_mang, text="Õpiralli", font=("Times New Roman", 16, "bold"), bg="#f1f5f9", fg="#0f172a")
pealkiri.pack(pady=(10, 5))

raam_nupud = tk.Frame(raam_mang, bg="#f1f5f9")
raam_nupud.pack(fill="x", padx=15, pady=(0, 5))

tk.Button(
    raam_nupud,
    text="Edetabel",
    command=ava_edetabel,
    bg="#f59e0b",
    fg="white",
    font=("Times New Roman", 9, "bold"),
    cursor="hand2"
).pack(side="left", padx=(0, 5))

tk.Button(
    raam_nupud,
    text="Statistika",
    command=ava_statistika,
    bg="#6366f1",
    fg="white",
    font=("Times New Roman", 9, "bold"),
    cursor="hand2"
).pack(side="left")

tk.Button(
    raam_nupud,
    text="Vaheta kasutajat",
    command=vaheta_kasutajat,
    bg="#64748b",
    fg="white",
    font=("Times New Roman", 9, "bold"),
    cursor="hand2"
).pack(side="right")

raam_profiil = tk.Frame(raam_mang, bg="#e2e8f0", padx=15, pady=10, relief="groove", bd=1)
raam_profiil.pack(fill="x", padx=15, pady=5)

silt_profiil = tk.Label(
    raam_profiil, 
    text="", 
    font=("Times New Roman", 11, "bold"), 
    bg="#e2e8f0", 
    fg="#1e293b",
    anchor="w"
)
silt_profiil.pack(fill="x", pady=(0, 5))

progress_riba = ttk.Progressbar(raam_profiil, orient="horizontal", mode="determinate")
progress_riba.pack(fill="x")

silt_tana_opitud = tk.Label(
    raam_profiil,
    text="Täna õpitud: 0 min",
    font=("Times New Roman", 9, "bold"),
    bg="#e2e8f0",
    fg="#475569",
    anchor="w"
)
silt_tana_opitud.pack(fill="x", pady=(5, 0))

raam_sisend = tk.Frame(raam_mang, bg="#f1f5f9")
raam_sisend.pack(fill="x", padx=15, pady=10)

tk.Label(raam_sisend, text="Õppeaine nimetus:", bg="#f1f5f9", font=("Times New Roman", 10, "bold")).pack(anchor="w")
sisend_aine = tk.Entry(raam_sisend, font=("Times New Roman", 11))
sisend_aine.pack(fill="x", pady=(2, 6))

tk.Label(raam_sisend, text="Aeg minutites:", bg="#f1f5f9", font=("Times New Roman", 10, "bold")).pack(anchor="w")
sisend_minutid = tk.Entry(raam_sisend, font=("Times New Roman", 11))
sisend_minutid.pack(fill="x", pady=(2, 6))

nupp_lisa = tk.Button(
    raam_sisend, 
    text="Lisa õppesessioon", 
    command=lisa_sessioon, 
    bg="#2563eb", 
    fg="white", 
    font=("Times New Roman", 11, "bold"),
    cursor="hand2"
)
nupp_lisa.pack(fill="x", pady=4)

tk.Label(raam_mang, text="Tänased õppesessioonid:", bg="#f1f5f9", font=("Times New Roman", 10, "bold")).pack(anchor="w", padx=15, pady=(5, 0))
nimekiri_box = tk.Listbox(raam_mang, height=5, font=("Times New Roman", 10), bg="white")
nimekiri_box.pack(padx=15, fill="x", pady=(2, 10))

# taidame rippmenuu ja paneme akna toole
uuenda_rippmenuud()
aken.mainloop()
