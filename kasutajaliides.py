import json
import tkinter as tk
from tkinter import ttk, messagebox


def laadi_andmed(failinimi="kasutajad.json"):
    # laeb kasutajate andmed json failist voi teeb tuhja sonastiku
    try:
        with open(failinimi, "r", encoding="utf-8") as fail:
            return json.load(fail)
    except FileNotFoundError:
        return {"kasutajad": {}}


def salvesta_andmed(andmed, failinimi="kasutajad.json"):
    # salvestab koik kasutajad ja punktid json faili
    with open(failinimi, "w", encoding="utf-8") as fail:
        json.dump(andmed, fail, ensure_ascii=False, indent=4)


def arvuta_energia(minutid, aine):
    # arvutab oppimise eest saadavad baaspunktid
    if minutid <= 0:
        raise ValueError("Õppimisaeg peab olema positiivne.")

    if aine.lower().strip() in ["programmeerimine", "matemaatika"]:
        return minutid * 9
    else:
        return minutid * 6

def leia_tiitel(energia):
    # vaatab kui palju punkte on ja annab vastava tiitli
    if energia >= 10000:
        return "Geenius 🧠"
    elif energia >= 7000:
        return "Sessihani 🐺"
    elif energia >= 5000:
        return "Üleväsinud tudeng 😴"
    elif energia >= 3500:
        return "Kofeiinisõltlane ☕"
    elif energia >= 2000:
        return "Raamatukoi 📚"
    elif energia >= 1000:
        return "Konspektikuningas 👑"
    else:
        return "Päevavaras 🦝"

def jargmise_tiitli_piir(energia):
    # leiab mitu punkti on jargmise tiitli jaoks vaja
    piirid = [1000, 2000, 3500, 5000, 7000, 10000]
    for piir in piirid:
        if energia < piir:
            return piir
    return 10000

def paeva_kordaja(minutid):
    # maarab kordaja selle jargi kui palju paevas opiti
    if minutid >= 180:
        return 1.0
    elif minutid >= 120:
        return 0.75
    else:
        return 0.5

def arvuta_paevased_punktid(oppimised):
    # liidab paeva minutid ja punktid kokku ning korrutab kordajaga
    kokku_minutid = 0
    baaspunktid = 0

    for minutid, aine in oppimised:
        kokku_minutid += minutid
        baaspunktid += arvuta_energia(minutid, aine)

    return int(baaspunktid * paeva_kordaja(kokku_minutid) + 0.5)


def kasutaja_info(andmed_kasutajad, nimi):
    # tagastab uhe kasutaja andmed sonastikuna
    info = andmed_kasutajad[nimi]
    return {
        "nimi": nimi,
        "energia": info["energia"],
        "tiitel": leia_tiitel(info["energia"]),
        "tana_minutid": info["tana_minutid"],
        "kogu_minutid": info["kogu_minutid"]
    }

def edetabel(andmed_kasutajad):
    # teeb listi koigist kasutajatest ja sordib punktide jargi
    tulemus = []
    for nimi, info in andmed_kasutajad.items():
        tulemus.append({
            "nimi": nimi,
            "energia": info["energia"],
            "tiitel": leia_tiitel(info["energia"])
        })
    return sorted(tulemus, key=lambda x: x["energia"], reverse=True)


# laeme andmed failist ja votame sealt kasutajate sonastiku
andmed = laadi_andmed()
kasutajad = andmed["kasutajad"]
aktuaalne_kasutaja = None
oppimised_nimekiri = []


# kasutaja valimise ja loomise funktsioonid
def uuenda_rippmenuud():
    # paneb kasutajanimed rippmenuusse
    nimed = list(kasutajad.keys())
    valik_combo['values'] = nimed
    if nimed:
        valik_combo.current(len(nimed) - 1)
    else:
        valik_combo.set("")

def loo_kasutaja():
    # teeb uue kasutaja paneb ta andmed nulli ja salvestab faili
    nimi = sisend_uus_kasutaja.get().strip()
    if not nimi:
        messagebox.showwarning("Hoiatus", "Palun sisesta kasutajanimi!")
        return
    if nimi in kasutajad:
        messagebox.showwarning("Hoiatus", "Selline kasutaja on juba olemas!")
        return

    kasutajad[nimi] = {
        "energia": 0,
        "tana_minutid": 0,
        "kogu_minutid": 0
    }
    salvesta_andmed(andmed)

    sisend_uus_kasutaja.delete(0, tk.END)
    uuenda_rippmenuud()
    messagebox.showinfo("Kasutaja loodud", f"Kasutaja '{nimi}' loodi! Nüüd saad mängu siseneda.")

def uuenda_profiili_silti():
    # uuendab uleval kastis oleva kasutaja info progressiriba ja tanase aja
    info = kasutaja_info(kasutajad, aktuaalne_kasutaja)
    ep = info["energia"]
    siht = jargmise_tiitli_piir(ep)

    silt_profiil.config(
        text=f"{info['nimi']}  •  {info['tiitel']}  ({ep} / {siht} EP)"
    )
    progress_riba["maximum"] = siht
    progress_riba["value"] = min(ep, siht)
    silt_tana_opitud.config(text=f"Täna õpitud: {info['tana_minutid']} min")

def sisene_mangu():
    # valib kasutaja ja vahetab vaate mangu peale
    global aktuaalne_kasutaja
    valitud = valik_combo.get().strip()
    if not valitud or valitud not in kasutajad:
        messagebox.showwarning("Hoiatus", "Vali rippmenüüst kasutaja või loo uus!")
        return

    aktuaalne_kasutaja = valitud
    oppimised_nimekiri.clear()
    nimekiri_box.delete(0, tk.END)

    uuenda_profiili_silti()

    raam_kasutaja.pack_forget()
    raam_mang.pack(fill="both", expand=True)

def vaheta_kasutajat():
    # viib tagasi kasutaja valimise ekraanile
    raam_mang.pack_forget()
    uuenda_rippmenuud()
    raam_kasutaja.pack(fill="both", expand=True)


# mangu statistika ja edetabeli funktsioonid
def lisa_sessioon():
    # votab kastidest aine ja minutid ning lisab listi
    aine = sisend_aine.get().strip()
    minutid_tekst = sisend_minutid.get().strip()

    if not aine or not minutid_tekst:
        messagebox.showwarning("Hoiatus", "Palun täida mõlemad väljad!")
        return

    try:
        minutid = int(minutid_tekst)
        if minutid <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Viga", "Sisesta korrektne minutite arv!")
        return

    baas = arvuta_energia(minutid, aine)
    oppimised_nimekiri.append((minutid, aine))
    
    nimekiri_box.insert(tk.END, f"• {aine}: {minutid} min (baas: {baas} EP)")

    sisend_aine.delete(0, tk.END)
    sisend_minutid.delete(0, tk.END)

def arvuta_paev():
    # arvutab paeva punktid kokku ja salvestab kasutaja alla ning json faili
    if not oppimised_nimekiri:
        messagebox.showwarning("Hoiatus", "Pole ühtegi õppesessiooni lisatud!")
        return

    paeva_ep = arvuta_paevased_punktid(oppimised_nimekiri)
    kokku_min = sum(m for m, a in oppimised_nimekiri)
    kordaja = paeva_kordaja(kokku_min)

    kasutajad[aktuaalne_kasutaja]["energia"] += paeva_ep
    kasutajad[aktuaalne_kasutaja]["tana_minutid"] += kokku_min
    kasutajad[aktuaalne_kasutaja]["kogu_minutid"] += kokku_min
    salvesta_andmed(andmed)

    info = kasutaja_info(kasutajad, aktuaalne_kasutaja)
    uuenda_profiili_silti()

    oppimised_nimekiri.clear()
    nimekiri_box.delete(0, tk.END)

    messagebox.showinfo(
        "Päev lõpetatud!", 
        f"Õppisid kokku: {kokku_min} min (Kordaja: {kordaja}x)\n"
        f"Teenisid täna: +{paeva_ep} EP!\n\n"
        f"Praegune tiitel: {info['tiitel']}"
    )

def ava_statistika():
    # uus aken avaneb ja kuvab kasutaja_info andmed
    info = kasutaja_info(kasutajad, aktuaalne_kasutaja)

    aken_stat = tk.Toplevel(aken)
    aken_stat.title("Kasutaja statistika")
    aken_stat.geometry("340x250")
    aken_stat.configure(bg="#f1f5f9")

    tk.Label(
        aken_stat,
        text="Kasutaja statistika",
        font=("Times New Roman", 15, "bold"),
        bg="#f1f5f9",
        fg="#0f172a"
    ).pack(pady=(15, 10))

    raam_info = tk.Frame(aken_stat, bg="#e2e8f0", padx=15, pady=12, relief="groove", bd=1)
    raam_info.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    read = [
        f"Nimi: {info['nimi']}",
        f"Energia: {info['energia']} EP",
        f"Tiitel: {info['tiitel']}",
        f"Täna õpitud: {info['tana_minutid']} min",
        f"Kokku õpitud: {info['kogu_minutid']} min"
    ]

    for rida in read:
        tk.Label(
            raam_info,
            text=rida,
            font=("Times New Roman", 11, "bold"),
            bg="#e2e8f0",
            fg="#1e293b",
            anchor="w"
        ).pack(fill="x", pady=3)

def ava_edetabel():
    # uus aken avaneb ja kuvab edetabeli
    aken_edetabel = tk.Toplevel(aken)
    aken_edetabel.title("Edetabel")
    aken_edetabel.geometry("420x320")
    aken_edetabel.configure(bg="#f1f5f9")

    tk.Label(
        aken_edetabel,
        text="Mängijate edetabel",
        font=("Times New Roman", 15, "bold"),
        bg="#f1f5f9",
        fg="#0f172a"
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

    tabeli_read = edetabel(kasutajad)
    for koht, mangija in enumerate(tabeli_read, start=1):
        tabel.insert(
            "",
            tk.END,
            values=(f"{koht}.", mangija["nimi"], f"{mangija['energia']} EP", mangija["tiitel"])
        )


# pealeht
aken = tk.Tk()
aken.title("Tudengi Õppimise Mäng")
aken.geometry("420x580")
aken.configure(bg="#f1f5f9")


# esaab kasutaja valida voi uue teha
raam_kasutaja = tk.Frame(aken, bg="#f1f5f9")
raam_kasutaja.pack(fill="both", expand=True)

tk.Label(raam_kasutaja, text="Õppesessioonide mäng", font=("Times New Roman", 18, "bold"), bg="#f1f5f9", fg="#0f172a").pack(pady=(35, 25))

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

pealkiri = tk.Label(raam_mang, text="Õppesessioonide mäng", font=("Times New Roman", 16, "bold"), bg="#f1f5f9", fg="#0f172a")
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

tk.Label(raam_mang, text="Tänased sisestatud sessioonid:", bg="#f1f5f9", font=("Times New Roman", 10, "bold")).pack(anchor="w", padx=15, pady=(5, 0))
nimekiri_box = tk.Listbox(raam_mang, height=5, font=("Times New Roman", 10), bg="white")
nimekiri_box.pack(padx=15, fill="x", pady=(2, 10))

nupp_arvuta = tk.Button(
    raam_mang, 
    text="Lõpeta päev ja arvuta punktid!", 
    command=arvuta_paev, 
    bg="#10b981", 
    fg="white", 
    font=("Times New Roman", 12, "bold"),
    pady=6,
    cursor="hand2"
)
nupp_arvuta.pack(padx=15, fill="x")

# taidame rippmenuu ja paneme akna toole
uuenda_rippmenuud()
aken.mainloop()
