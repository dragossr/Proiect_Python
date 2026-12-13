import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from administrator_utilizatori import AdminUtilizator
from autentificare import Autentificare
from economii import EconomiiBancare
from operatiuni_bancare import OperatiuniBancare
from rapoarte import RapoarteBancare


class AplicatieBancara:
    TIPURI_INTRARI = {
        "DEPUNERE",
        "TRANSFER_PRIMIT",
        "DOBANDA",
        "ECONOMII_RETRAGERE",
    }

    def __init__(self, root: tk.Tk, fisier_date: str = "date_bancare.json"):
        self.root = root
        self.fisier_date = fisier_date
        self.admin = AdminUtilizator(self.fisier_date)
        self.auth = Autentificare(self.fisier_date)
        self.operatiuni = OperatiuniBancare(self.fisier_date)
        self.economii = EconomiiBancare(self.fisier_date)
        self.rapoarte = RapoarteBancare(self.fisier_date)

        self.dark_mode = False
        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")

        self.root.title("Simulator de Tranzacții Bancare")
        self.root.geometry("1020x680")
        self.root.minsize(900, 600)

        self.container = ttk.Frame(self.root, padding=16)
        self.container.pack(fill="both", expand=True)

        self._aplica_tema()
        self.afiseaza_ecran_autentificare()

    def _culori_tema(self):
        if self.dark_mode:
            return {
                "bg": "#1e1e2e",
                "panel": "#2a2a3c",
                "fg": "#cdd6f4",
                "input_bg": "#313244",
                "btn_bg": "#45475a",
                "btn_active": "#585b70",
                "verde": "#4ade80",
                "rosu": "#f87171",
                "accent": "#89b4fa",
            }
        return {
            "bg": "#f4f6f9",
            "panel": "#ffffff",
            "fg": "#1f2937",
            "input_bg": "#ffffff",
            "btn_bg": "#e5e7eb",
            "btn_active": "#d1d5db",
            "verde": "#15803d",
            "rosu": "#b91c1c",
            "accent": "#2563eb",
        }

    def _aplica_tema(self) -> None:
        c = self._culori_tema()
        self.root.configure(bg=c["bg"])

        self.style.configure(".", background=c["bg"], foreground=c["fg"])
        self.style.configure("TFrame", background=c["bg"])
        self.style.configure("TLabel", background=c["bg"], foreground=c["fg"])
        self.style.configure(
            "TLabelframe", background=c["bg"], foreground=c["fg"]
        )
        self.style.configure(
            "TLabelframe.Label",
            background=c["bg"],
            foreground=c["fg"],
            font=("Segoe UI", 10, "bold"),
        )
        self.style.configure(
            "TButton",
            background=c["btn_bg"],
            foreground=c["fg"],
            padding=(10, 5),
        )
        self.style.map(
            "TButton",
            background=[("active", c["btn_active"])],
        )
        self.style.configure(
            "TEntry",
            fieldbackground=c["input_bg"],
            foreground=c["fg"],
            insertcolor=c["fg"],
        )
        self.style.configure(
            "TCombobox",
            fieldbackground=c["input_bg"],
            background=c["btn_bg"],
            foreground=c["fg"],
        )
        self.style.configure("TNotebook", background=c["bg"])
        self.style.configure(
            "TNotebook.Tab",
            background=c["btn_bg"],
            foreground=c["fg"],
            padding=(12, 6),
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", c["panel"])],
        )
        self.style.configure(
            "Treeview",
            background=c["panel"],
            fieldbackground=c["panel"],
            foreground=c["fg"],
            rowheight=26,
        )
        self.style.configure(
            "Treeview.Heading",
            background=c["btn_bg"],
            foreground=c["fg"],
            font=("Segoe UI", 9, "bold"),
        )

        if hasattr(self, "tabel_istoric") and self.tabel_istoric.winfo_exists():
            self.tabel_istoric.tag_configure("intrare", foreground=c["verde"])
            self.tabel_istoric.tag_configure("iesire", foreground=c["rosu"])

        if hasattr(self, "text_raport") and self.text_raport.winfo_exists():
            self.text_raport.configure(
                bg=c["panel"], fg=c["fg"], insertbackground=c["fg"]
            )

        if hasattr(self, "lista_beneficiari") and self.lista_beneficiari.winfo_exists():
            self.lista_beneficiari.configure(bg=c["panel"], fg=c["fg"])

        if hasattr(self, "canvas_grafic") and self.canvas_grafic.winfo_exists():
            self.canvas_grafic.configure(bg=c["panel"])
            self._deseneaza_grafic()

    def _comuta_tema(self) -> None:
        self.dark_mode = not self.dark_mode
        self._aplica_tema()
        if hasattr(self, "btn_tema") and self.btn_tema.winfo_exists():
            self.btn_tema.configure(
                text="Light Mode" if self.dark_mode else "Dark Mode"
            )

    def _curata_container(self) -> None:
        for widget in self.container.winfo_children():
            widget.destroy()

    def afiseaza_ecran_autentificare(self) -> None:
        self._curata_container()

        bara_sus = ttk.Frame(self.container)
        bara_sus.pack(fill="x")
        self.btn_tema = ttk.Button(
            bara_sus,
            text="Light Mode" if self.dark_mode else "Dark Mode",
            command=self._comuta_tema,
        )
        self.btn_tema.pack(side="right")

        cadru_central = ttk.Frame(self.container)
        cadru_central.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(
            cadru_central,
            text="Simulator de Tranzacții Bancare",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=(0, 16))

        notebook = ttk.Notebook(cadru_central)
        notebook.pack(fill="both", expand=True)

        tab_login = ttk.Frame(notebook, padding=20)
        tab_signup = ttk.Frame(notebook, padding=20)
        notebook.add(tab_login, text="Autentificare")
        notebook.add(tab_signup, text="Cont nou")

        ttk.Label(tab_login, text="Username:").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.entry_login_user = ttk.Entry(tab_login, width=32)
        self.entry_login_user.grid(row=0, column=1, pady=6, padx=(10, 0))

        ttk.Label(tab_login, text="Parolă:").grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.entry_login_pass = ttk.Entry(tab_login, width=32, show="*")
        self.entry_login_pass.grid(row=1, column=1, pady=6, padx=(10, 0))
        self.entry_login_pass.bind("<Return>", lambda _e: self._executa_login())

        ttk.Button(
            tab_login, text="Conectare", command=self._executa_login
        ).grid(row=2, column=0, columnspan=2, pady=(16, 0), sticky="ew")

        ttk.Label(tab_signup, text="Nume complet:").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.entry_signup_nume = ttk.Entry(tab_signup, width=32)
        self.entry_signup_nume.grid(row=0, column=1, pady=6, padx=(10, 0))

        ttk.Label(tab_signup, text="Username:").grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.entry_signup_user = ttk.Entry(tab_signup, width=32)
        self.entry_signup_user.grid(row=1, column=1, pady=6, padx=(10, 0))

        ttk.Label(tab_signup, text="Parolă (min. 4 caractere):").grid(
            row=2, column=0, sticky="w", pady=6
        )
        self.entry_signup_pass = ttk.Entry(tab_signup, width=32, show="*")
        self.entry_signup_pass.grid(row=2, column=1, pady=6, padx=(10, 0))

        ttk.Label(tab_signup, text="Sold inițial (RON):").grid(
            row=3, column=0, sticky="w", pady=6
        )
        self.entry_signup_sold = ttk.Entry(tab_signup, width=32)
        self.entry_signup_sold.insert(0, "0")
        self.entry_signup_sold.grid(row=3, column=1, pady=6, padx=(10, 0))

        ttk.Button(
            tab_signup, text="Creează cont", command=self._executa_signup
        ).grid(row=4, column=0, columnspan=2, pady=(16, 0), sticky="ew")

    def _executa_login(self) -> None:
        username = self.entry_login_user.get()
        parola = self.entry_login_pass.get()

        try:
            self.auth.login(username, parola)
            self.afiseaza_panou_principal()
        except ValueError as err:
            messagebox.showerror("Eroare autentificare", str(err))

    def _executa_signup(self) -> None:
        nume = self.entry_signup_nume.get()
        username = self.entry_signup_user.get()
        parola = self.entry_signup_pass.get()
        sold_text = self.entry_signup_sold.get().strip() or "0"

        try:
            sold_initial = float(sold_text)
        except ValueError:
            messagebox.showerror(
                "Eroare", "Soldul inițial trebuie să fie un număr valid."
            )
            return

        try:
            self.admin = AdminUtilizator(self.fisier_date)
            utilizator = self.admin.sign_up(nume, username, parola, sold_initial)
            messagebox.showinfo(
                "Cont creat",
                f"Contul a fost creat cu succes!\n\nUsername: {utilizator.username}\nIBAN: {utilizator.iban}",
            )
            self.entry_signup_nume.delete(0, tk.END)
            self.entry_signup_user.delete(0, tk.END)
            self.entry_signup_pass.delete(0, tk.END)
            self.entry_signup_sold.delete(0, tk.END)
            self.entry_signup_sold.insert(0, "0")
        except ValueError as err:
            messagebox.showerror("Eroare înregistrare", str(err))

    def afiseaza_panou_principal(self) -> None:
        self._curata_container()
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            self.afiseaza_ecran_autentificare()
            return

        header = ttk.Frame(self.container)
        header.pack(fill="x", pady=(0, 12))

        stanga = ttk.Frame(header)
        stanga.pack(side="left", fill="x", expand=True)

        self.label_nume = ttk.Label(
            stanga,
            text=f"Bun venit, {utilizator.nume_complet}",
            font=("Segoe UI", 15, "bold"),
        )
        self.label_nume.pack(anchor="w")

        rand_iban = ttk.Frame(stanga)
        rand_iban.pack(anchor="w", pady=(4, 0))

        self.label_iban = ttk.Label(
            rand_iban, text=f"IBAN: {utilizator.iban}", font=("Consolas", 10)
        )
        self.label_iban.pack(side="left")

        ttk.Button(
            rand_iban, text="Copiază IBAN", command=self._copiaza_iban
        ).pack(side="left", padx=(10, 0))

        dreapta = ttk.Frame(header)
        dreapta.pack(side="right")

        self.label_sold = ttk.Label(
            dreapta,
            text=f"Sold curent: {utilizator.sold:.2f} RON",
            font=("Segoe UI", 13, "bold"),
        )
        self.label_sold.pack(anchor="e")

        self.label_economii_header = ttk.Label(
            dreapta,
            text=f"Economii: {utilizator.sold_economii:.2f} RON",
            font=("Segoe UI", 10),
        )
        self.label_economii_header.pack(anchor="e")

        butoane_header = ttk.Frame(dreapta)
        butoane_header.pack(anchor="e", pady=(6, 0))

        self.btn_tema = ttk.Button(
            butoane_header,
            text="Light Mode" if self.dark_mode else "Dark Mode",
            command=self._comuta_tema,
        )
        self.btn_tema.pack(side="left", padx=(0, 6))

        ttk.Button(
            butoane_header, text="Deconectare", command=self._executa_logout
        ).pack(side="left")

        ttk.Separator(self.container, orient="horizontal").pack(
            fill="x", pady=(0, 12)
        )

        notebook = ttk.Notebook(self.container)
        notebook.pack(fill="both", expand=True)

        tab_operatiuni = ttk.Frame(notebook, padding=14)
        tab_economii = ttk.Frame(notebook, padding=14)
        tab_istoric = ttk.Frame(notebook, padding=14)
        tab_rapoarte = ttk.Frame(notebook, padding=14)
        tab_setari = ttk.Frame(notebook, padding=14)

        notebook.add(tab_operatiuni, text="Operațiuni")
        notebook.add(tab_economii, text="Economii")
        notebook.add(tab_istoric, text="Istoric Tranzacții")
        notebook.add(tab_rapoarte, text="Rapoarte & Grafic")
        notebook.add(tab_setari, text="Setări & Agendă")

        self._construieste_tab_operatiuni(tab_operatiuni)
        self._construieste_tab_economii(tab_economii)
        self._construieste_tab_istoric(tab_istoric)
        self._construieste_tab_rapoarte(tab_rapoarte)
        self._construieste_tab_setari(tab_setari)

        self._aplica_tema()
        self._actualizeaza_interfata()

    def _construieste_tab_operatiuni(self, parinte: ttk.Frame) -> None:
        parinte.columnconfigure(0, weight=1)
        parinte.columnconfigure(1, weight=1)

        cadru_depunere = ttk.LabelFrame(parinte, text="Depunere", padding=10)
        cadru_depunere.grid(
            row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10)
        )
        cadru_depunere.columnconfigure(1, weight=1)

        ttk.Label(cadru_depunere, text="Sumă (RON):").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.entry_dep_suma = ttk.Entry(cadru_depunere)
        self.entry_dep_suma.grid(row=0, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_depunere, text="Detalii:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_dep_detalii = ttk.Entry(cadru_depunere)
        self.entry_dep_detalii.grid(
            row=1, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Button(
            cadru_depunere,
            text="Efectuează depunere",
            command=self._executa_depunere,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        cadru_retragere = ttk.LabelFrame(parinte, text="Retragere", padding=10)
        cadru_retragere.grid(
            row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10)
        )
        cadru_retragere.columnconfigure(1, weight=1)

        ttk.Label(cadru_retragere, text="Sumă (RON):").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.entry_ret_suma = ttk.Entry(cadru_retragere)
        self.entry_ret_suma.grid(row=0, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_retragere, text="Detalii:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_ret_detalii = ttk.Entry(cadru_retragere)
        self.entry_ret_detalii.grid(
            row=1, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Button(
            cadru_retragere,
            text="Efectuează retragere",
            command=self._executa_retragere,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        cadru_transfer = ttk.LabelFrame(
            parinte, text="Transfer către alt cont", padding=10
        )
        cadru_transfer.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        cadru_transfer.columnconfigure(1, weight=1)

        ttk.Label(cadru_transfer, text="Destinatar:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.combo_destinatari = ttk.Combobox(cadru_transfer, state="readonly")
        self.combo_destinatari.grid(
            row=0, column=1, sticky="ew", pady=4, padx=(8, 0)
        )
        self.combo_destinatari.bind(
            "<<ComboboxSelected>>", self._selecteaza_destinatar
        )

        ttk.Label(cadru_transfer, text="IBAN destinatar:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_tr_iban = ttk.Entry(cadru_transfer)
        self.entry_tr_iban.grid(row=1, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_transfer, text="Sumă (RON):").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.entry_tr_suma = ttk.Entry(cadru_transfer)
        self.entry_tr_suma.grid(row=2, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_transfer, text="Detalii:").grid(
            row=3, column=0, sticky="w", pady=4
        )
        self.entry_tr_detalii = ttk.Entry(cadru_transfer)
        self.entry_tr_detalii.grid(
            row=3, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Button(
            cadru_transfer, text="Trimite transfer", command=self._executa_transfer
        ).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        cadru_facturi = ttk.LabelFrame(
            parinte, text="Plată rapidă facturi", padding=10
        )
        cadru_facturi.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        cadru_facturi.columnconfigure(1, weight=1)

        ttk.Label(cadru_facturi, text="Furnizor:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.combo_furnizor = ttk.Combobox(
            cadru_facturi,
            values=["Enel Energie", "Digi", "Engie Gaz", "Apă Nova", "Chirie"],
        )
        self.combo_furnizor.set("Enel Energie")
        self.combo_furnizor.grid(row=0, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_facturi, text="Cod client:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_fac_cod = ttk.Entry(cadru_facturi)
        self.entry_fac_cod.grid(row=1, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Label(cadru_facturi, text="Sumă (RON):").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.entry_fac_suma = ttk.Entry(cadru_facturi)
        self.entry_fac_suma.grid(row=2, column=1, sticky="ew", pady=4, padx=(8, 0))

        ttk.Button(
            cadru_facturi, text="Plătește factura", command=self._executa_factura
        ).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(34, 0))

    def _construieste_tab_economii(self, parinte: ttk.Frame) -> None:
        parinte.columnconfigure(0, weight=1)
        parinte.columnconfigure(1, weight=1)

        self.label_sold_economii = ttk.Label(
            parinte,
            text="Sold cont economii: 0.00 RON (Dobândă: 5.0%/an)",
            font=("Segoe UI", 13, "bold"),
        )
        self.label_sold_economii.grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 14)
        )

        cadru_dep = ttk.LabelFrame(
            parinte, text="Mută din cont curent în economii", padding=12
        )
        cadru_dep.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        cadru_dep.columnconfigure(1, weight=1)

        ttk.Label(cadru_dep, text="Sumă (RON):").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.entry_eco_dep = ttk.Entry(cadru_dep)
        self.entry_eco_dep.grid(row=0, column=1, sticky="ew", pady=6, padx=(8, 0))

        ttk.Button(
            cadru_dep, text="Depune în economii", command=self._executa_eco_dep
        ).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        cadru_ret = ttk.LabelFrame(
            parinte, text="Retrage din economii în cont curent", padding=12
        )
        cadru_ret.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 12))
        cadru_ret.columnconfigure(1, weight=1)

        ttk.Label(cadru_ret, text="Sumă (RON):").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.entry_eco_ret = ttk.Entry(cadru_ret)
        self.entry_eco_ret.grid(row=0, column=1, sticky="ew", pady=6, padx=(8, 0))

        ttk.Button(
            cadru_ret, text="Retrage din economii", command=self._executa_eco_ret
        ).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        cadru_sim = ttk.LabelFrame(
            parinte, text="Simulare dobândă lunară", padding=12
        )
        cadru_sim.grid(row=2, column=0, columnspan=2, sticky="ew")

        ttk.Button(
            cadru_sim,
            text="Simulează trecerea unei luni (+5%/an dobândă)",
            command=self._executa_dobanda,
        ).pack(fill="x")

    def _construieste_tab_istoric(self, parinte: ttk.Frame) -> None:
        bara_filtre = ttk.Frame(parinte)
        bara_filtre.pack(fill="x", pady=(0, 10))

        ttk.Label(bara_filtre, text="Tip:").pack(side="left")
        self.combo_filtru_tip = ttk.Combobox(
            bara_filtre,
            state="readonly",
            width=18,
            values=[
                "TOATE",
                "DEPUNERE",
                "RETRAGERE",
                "TRANSFER_TRIMIS",
                "TRANSFER_PRIMIT",
                "PLATA_FACTURA",
                "ECONOMII_DEPUNERE",
                "ECONOMII_RETRAGERE",
                "DOBANDA",
            ],
        )
        self.combo_filtru_tip.set("TOATE")
        self.combo_filtru_tip.pack(side="left", padx=(4, 10))

        ttk.Label(bara_filtre, text="Căutare:").pack(side="left")
        self.entry_cautare = ttk.Entry(bara_filtre, width=16)
        self.entry_cautare.pack(side="left", padx=(4, 10))
        self.entry_cautare.bind(
            "<KeyRelease>", lambda _e: self._aplica_filtre_istoric()
        )

        ttk.Label(bara_filtre, text="De la:").pack(side="left")
        self.entry_data_start = ttk.Entry(bara_filtre, width=11)
        self.entry_data_start.pack(side="left", padx=(4, 8))

        ttk.Label(bara_filtre, text="Până la:").pack(side="left")
        self.entry_data_sfarsit = ttk.Entry(bara_filtre, width=11)
        self.entry_data_sfarsit.pack(side="left", padx=(4, 10))

        ttk.Button(
            bara_filtre, text="Filtrează", command=self._aplica_filtre_istoric
        ).pack(side="left", padx=(0, 4))

        ttk.Button(
            bara_filtre, text="Resetează", command=self._reseteaza_filtre_istoric
        ).pack(side="left")

        cadru_tabel = ttk.Frame(parinte)
        cadru_tabel.pack(fill="both", expand=True)

        coloane = ("data", "tip", "suma", "detalii", "sold_dupa")
        self.tabel_istoric = ttk.Treeview(
            cadru_tabel, columns=coloane, show="headings"
        )
        self.tabel_istoric.heading("data", text="Data")
        self.tabel_istoric.heading("tip", text="Tip")
        self.tabel_istoric.heading("suma", text="Sumă (RON)")
        self.tabel_istoric.heading("detalii", text="Detalii")
        self.tabel_istoric.heading("sold_dupa", text="Sold după (RON)")

        self.tabel_istoric.column("data", width=140, anchor="center")
        self.tabel_istoric.column("tip", width=140, anchor="center")
        self.tabel_istoric.column("suma", width=100, anchor="e")
        self.tabel_istoric.column("detalii", width=340, anchor="w")
        self.tabel_istoric.column("sold_dupa", width=115, anchor="e")

        scrollbar = ttk.Scrollbar(
            cadru_tabel, orient="vertical", command=self.tabel_istoric.yview
        )
        self.tabel_istoric.configure(yscrollcommand=scrollbar.set)

        self.tabel_istoric.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _construieste_tab_rapoarte(self, parinte: ttk.Frame) -> None:
        bara_butoane = ttk.Frame(parinte)
        bara_butoane.pack(fill="x", pady=(0, 10))

        ttk.Button(
            bara_butoane,
            text="Actualizează raport",
            command=self._actualizeaza_raport,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            bara_butoane, text="Exportă extras CSV", command=self._exporta_csv
        ).pack(side="left")

        zona_continut = ttk.Frame(parinte)
        zona_continut.pack(fill="both", expand=True)
        zona_continut.columnconfigure(0, weight=1)
        zona_continut.columnconfigure(1, weight=1)
        zona_continut.rowconfigure(0, weight=1)

        self.text_raport = tk.Text(
            zona_continut,
            font=("Consolas", 10),
            state="disabled",
            wrap="word",
            padx=12,
            pady=12,
            relief="flat",
        )
        self.text_raport.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.canvas_grafic = tk.Canvas(
            zona_continut, highlightthickness=0
        )
        self.canvas_grafic.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.canvas_grafic.bind("<Configure>", lambda _e: self._deseneaza_grafic())

    def _construieste_tab_setari(self, parinte: ttk.Frame) -> None:
        parinte.columnconfigure(0, weight=1)
        parinte.columnconfigure(1, weight=1)

        cadru_limita = ttk.LabelFrame(
            parinte, text="Limită zilnică de cheltuieli", padding=12
        )
        cadru_limita.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        cadru_limita.columnconfigure(1, weight=1)

        self.label_limita_curenta = ttk.Label(
            cadru_limita, text="Limită actuală: 5000.00 RON"
        )
        self.label_limita_curenta.grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        ttk.Label(cadru_limita, text="Limită nouă (RON):").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_limita_noua = ttk.Entry(cadru_limita)
        self.entry_limita_noua.grid(
            row=1, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Button(
            cadru_limita, text="Salvează limita", command=self._executa_limita
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        cadru_parola = ttk.LabelFrame(
            parinte, text="Schimbare parolă", padding=12
        )
        cadru_parola.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 12))
        cadru_parola.columnconfigure(1, weight=1)

        ttk.Label(cadru_parola, text="Parolă veche:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.entry_parola_veche = ttk.Entry(cadru_parola, show="*")
        self.entry_parola_veche.grid(
            row=0, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Label(cadru_parola, text="Parolă nouă:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_parola_noua = ttk.Entry(cadru_parola, show="*")
        self.entry_parola_noua.grid(
            row=1, column=1, sticky="ew", pady=4, padx=(8, 0)
        )

        ttk.Button(
            cadru_parola,
            text="Actualizează parola",
            command=self._executa_schimbare_parola,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        cadru_agenda = ttk.LabelFrame(
            parinte, text="Agendă beneficiari favoriți", padding=12
        )
        cadru_agenda.grid(row=1, column=0, columnspan=2, sticky="nsew")
        cadru_agenda.columnconfigure(1, weight=1)
        cadru_agenda.columnconfigure(3, weight=2)

        ttk.Label(cadru_agenda, text="Alias / Nume:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.entry_ben_nume = ttk.Entry(cadru_agenda)
        self.entry_ben_nume.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 12))

        ttk.Label(cadru_agenda, text="IBAN:").grid(
            row=0, column=2, sticky="w", pady=4
        )
        self.entry_ben_iban = ttk.Entry(cadru_agenda)
        self.entry_ben_iban.grid(row=0, column=3, sticky="ew", pady=4, padx=(6, 8))

        ttk.Button(
            cadru_agenda, text="Adaugă", command=self._executa_adauga_beneficiar
        ).grid(row=0, column=4, pady=4)

        self.lista_beneficiari = tk.Listbox(cadru_agenda, height=6)
        self.lista_beneficiari.grid(
            row=1, column=0, columnspan=4, sticky="nsew", pady=(8, 0)
        )

        ttk.Button(
            cadru_agenda,
            text="Șterge selectat",
            command=self._executa_sterge_beneficiar,
        ).grid(row=1, column=4, sticky="n", padx=(8, 0), pady=(8, 0))

    def _copiaza_iban(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(utilizator.iban)
        messagebox.showinfo(
            "Copiat", f"IBAN-ul {utilizator.iban} a fost copiat în clipboard."
        )

    def _executa_logout(self) -> None:
        self.auth.logout()
        self.afiseaza_ecran_autentificare()

    def _selecteaza_destinatar(self, _event) -> None:
        selectie = self.combo_destinatari.get()
        if " | " in selectie:
            iban = selectie.split(" | ")[-1].strip()
            self.entry_tr_iban.delete(0, tk.END)
            self.entry_tr_iban.insert(0, iban)

    def _executa_depunere(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.depunere(
                utilizator.username,
                self.entry_dep_suma.get(),
                self.entry_dep_detalii.get() or "Depunere numerar",
            )
            self.entry_dep_suma.delete(0, tk.END)
            self.entry_dep_detalii.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Depunerea a fost efectuată cu succes.")
        except ValueError as err:
            messagebox.showerror("Eroare depunere", str(err))

    def _executa_retragere(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.retragere(
                utilizator.username,
                self.entry_ret_suma.get(),
                self.entry_ret_detalii.get() or "Retragere numerar",
            )
            self.entry_ret_suma.delete(0, tk.END)
            self.entry_ret_detalii.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Retragerea a fost efectuată cu succes.")
        except ValueError as err:
            messagebox.showerror("Eroare retragere", str(err))

    def _executa_transfer(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.transfer(
                utilizator.username,
                self.entry_tr_iban.get(),
                self.entry_tr_suma.get(),
                self.entry_tr_detalii.get() or "Transfer bancar",
            )
            self.entry_tr_suma.delete(0, tk.END)
            self.entry_tr_detalii.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Transferul a fost efectuat cu succes.")
        except ValueError as err:
            messagebox.showerror("Eroare transfer", str(err))

    def _executa_factura(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.plata_factura(
                utilizator.username,
                self.combo_furnizor.get(),
                self.entry_fac_suma.get(),
                self.entry_fac_cod.get(),
            )
            self.entry_fac_suma.delete(0, tk.END)
            self.entry_fac_cod.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Factura a fost plătită cu succes.")
        except ValueError as err:
            messagebox.showerror("Eroare plată factură", str(err))

    def _executa_eco_dep(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.economii.depune_in_economii(
                utilizator.username, self.entry_eco_dep.get()
            )
            self.entry_eco_dep.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Suma a fost mutată în economii.")
        except ValueError as err:
            messagebox.showerror("Eroare economii", str(err))

    def _executa_eco_ret(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.economii.retrage_din_economii(
                utilizator.username, self.entry_eco_ret.get()
            )
            self.entry_eco_ret.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo(
                "Succes", "Suma a fost transferată în contul curent."
            )
        except ValueError as err:
            messagebox.showerror("Eroare economii", str(err))

    def _executa_dobanda(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            dobanda = self.economii.simuleaza_dobanda_lunara(utilizator.username)
            self._actualizeaza_interfata()
            messagebox.showinfo(
                "Dobândă creditată",
                f"Ai primit o dobândă de {dobanda:.2f} RON în contul de economii.",
            )
        except ValueError as err:
            messagebox.showerror("Eroare dobândă", str(err))

    def _executa_limita(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.seteaza_limita_zilnica(
                utilizator.username, self.entry_limita_noua.get()
            )
            self.entry_limita_noua.delete(0, tk.END)
            self._actualizeaza_interfata()
            messagebox.showinfo("Succes", "Limita zilnică a fost actualizată.")
        except ValueError as err:
            messagebox.showerror("Eroare limită", str(err))

    def _executa_schimbare_parola(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.auth.schimba_parola(
                utilizator.username,
                self.entry_parola_veche.get(),
                self.entry_parola_noua.get(),
            )
            self.entry_parola_veche.delete(0, tk.END)
            self.entry_parola_noua.delete(0, tk.END)
            messagebox.showinfo("Succes", "Parola a fost schimbată cu succes.")
        except ValueError as err:
            messagebox.showerror("Eroare parolă", str(err))

    def _executa_adauga_beneficiar(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.admin.adauga_beneficiar(
                utilizator.username,
                self.entry_ben_nume.get(),
                self.entry_ben_iban.get(),
            )
            self.entry_ben_nume.delete(0, tk.END)
            self.entry_ben_iban.delete(0, tk.END)
            self._actualizeaza_interfata()
        except ValueError as err:
            messagebox.showerror("Eroare agendă", str(err))

    def _executa_sterge_beneficiar(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        selectie = self.lista_beneficiari.curselection()
        if not selectie:
            return
        text_rand = self.lista_beneficiari.get(selectie[0])
        nume_ben = text_rand.split(" | ")[0].strip()
        try:
            self.admin.sterge_beneficiar(utilizator.username, nume_ben)
            self._actualizeaza_interfata()
        except ValueError as err:
            messagebox.showerror("Eroare agendă", str(err))

    def _populeaza_tabel_istoric(self, tranzactii) -> None:
        for rand in self.tabel_istoric.get_children():
            self.tabel_istoric.delete(rand)

        for tr in reversed(tranzactii):
            tip = tr.get("tip", "")
            tag = "intrare" if tip in self.TIPURI_INTRARI else "iesire"
            semn = "+" if tag == "intrare" else "-"
            self.tabel_istoric.insert(
                "",
                "end",
                tags=(tag,),
                values=(
                    tr.get("data", ""),
                    tip,
                    f"{semn}{float(tr.get('suma', 0.0)):.2f}",
                    tr.get("detalii", ""),
                    f"{float(tr.get('sold_dupa', 0.0)):.2f}",
                ),
            )

    def _aplica_filtre_istoric(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return

        tip = self.combo_filtru_tip.get()
        tip_param = None if tip == "TOATE" else tip
        data_start = self.entry_data_start.get().strip() or None
        data_sfarsit = self.entry_data_sfarsit.get().strip() or None
        cautare = self.entry_cautare.get().strip() or None

        try:
            rezultate = self.rapoarte.filtreaza_tranzactii(
                utilizator.username,
                tip=tip_param,
                data_start=data_start,
                data_sfarsit=data_sfarsit,
                cautare=cautare,
            )
            self._populeaza_tabel_istoric(rezultate)
        except ValueError as err:
            messagebox.showerror("Eroare filtrare", str(err))

    def _reseteaza_filtre_istoric(self) -> None:
        self.combo_filtru_tip.set("TOATE")
        self.entry_cautare.delete(0, tk.END)
        self.entry_data_start.delete(0, tk.END)
        self.entry_data_sfarsit.delete(0, tk.END)
        self._aplica_filtre_istoric()

    def _deseneaza_grafic(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None or not hasattr(self, "canvas_grafic"):
            return
        if not self.canvas_grafic.winfo_exists():
            return

        c = self._culori_tema()
        self.canvas_grafic.delete("all")
        latime = max(self.canvas_grafic.winfo_width(), 320)
        inaltime = max(self.canvas_grafic.winfo_height(), 260)

        sumar = self.rapoarte.sumar_cont(utilizator.username)
        date_bare = [
            ("Depuneri", sumar["total_depuneri"], c["verde"]),
            ("Retrageri", sumar["total_retrageri"], c["rosu"]),
            ("Tr. Primite", sumar["total_transferuri_primite"], c["accent"]),
            ("Tr. Trimise", sumar["total_transferuri_trimise"], c["rosu"]),
            ("Facturi", sumar["total_facturi"], "#f59e0b"),
        ]

        self.canvas_grafic.create_text(
            latime / 2,
            22,
            text="Distribuție operațiuni (RON)",
            fill=c["fg"],
            font=("Segoe UI", 11, "bold"),
        )

        maxim = max((val for _, val, _ in date_bare), default=0.0)
        if maxim <= 0:
            self.canvas_grafic.create_text(
                latime / 2,
                inaltime / 2,
                text="Nu există tranzacții pentru grafic.",
                fill=c["fg"],
                font=("Segoe UI", 10),
            )
            return

        margine_jos = 50
        margine_sus = 50
        zona_h = max(inaltime - margine_jos - margine_sus, 40)
        latime_slot = (latime - 40) / len(date_bare)

        for idx, (eticheta, valoare, culoare) in enumerate(date_bare):
            x_centru = 20 + latime_slot * idx + latime_slot / 2
            latime_bara = min(latime_slot * 0.55, 56)
            h_bara = (valoare / maxim) * zona_h
            y_jos = inaltime - margine_jos
            y_sus = y_jos - h_bara

            self.canvas_grafic.create_rectangle(
                x_centru - latime_bara / 2,
                y_sus,
                x_centru + latime_bara / 2,
                y_jos,
                fill=culoare,
                outline="",
            )
            self.canvas_grafic.create_text(
                x_centru,
                y_sus - 10,
                text=f"{valoare:.0f}",
                fill=c["fg"],
                font=("Segoe UI", 8, "bold"),
            )
            self.canvas_grafic.create_text(
                x_centru,
                y_jos + 16,
                text=eticheta,
                fill=c["fg"],
                font=("Segoe UI", 8),
            )

    def _actualizeaza_raport(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return

        raport = self.rapoarte.genereaza_raport_text(utilizator.username)
        self.text_raport.configure(state="normal")
        self.text_raport.delete("1.0", tk.END)
        self.text_raport.insert("1.0", raport)
        self.text_raport.configure(state="disabled")
        self._deseneaza_grafic()

    def _exporta_csv(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return

        cale = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Fișiere CSV", "*.csv")],
            initialfile=f"extras_{utilizator.username}.csv",
            title="Salvează extrasul de cont",
        )
        if not cale:
            return

        try:
            self.rapoarte.exporta_extras_csv(utilizator.username, cale)
            messagebox.showinfo(
                "Export reușit", f"Extrasul a fost salvat în:\n{cale}"
            )
        except (ValueError, OSError) as err:
            messagebox.showerror("Eroare export", str(err))

    def _actualizeaza_destinatari_si_agenda(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return

        self.admin = AdminUtilizator(self.fisier_date)
        optiuni = []
        for alias, iban in utilizator.beneficiari_salvati.items():
            optiuni.append(f"[Favorit] {alias} | {iban}")

        for u in self.admin.listeaza_utilizatori():
            if u.username != utilizator.username:
                optiuni.append(f"{u.nume_complet} ({u.username}) | {u.iban}")

        self.combo_destinatari["values"] = optiuni

        self.lista_beneficiari.delete(0, tk.END)
        for alias, iban in utilizator.beneficiari_salvati.items():
            self.lista_beneficiari.insert(tk.END, f"{alias} | {iban}")

    def _actualizeaza_interfata(self) -> None:
        utilizator = self.auth.reincarca_utilizator_curent()
        if utilizator is None:
            return

        self.label_sold.configure(text=f"Sold curent: {utilizator.sold:.2f} RON")
        self.label_economii_header.configure(
            text=f"Economii: {utilizator.sold_economii:.2f} RON"
        )
        self.label_sold_economii.configure(
            text=f"Sold cont economii: {utilizator.sold_economii:.2f} RON (Dobândă: 5.0%/an)"
        )
        self.label_limita_curenta.configure(
            text=f"Limită actuală: {utilizator.limita_zilnica:.2f} RON"
        )

        self._actualizeaza_destinatari_si_agenda()
        self._aplica_filtre_istoric()
        self._actualizeaza_raport()