from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Dict, Optional
from administrator_utilizatori import AdminUtilizator
from autentificare import Autentificare
from economii import EconomiiBancare
from operatiuni_bancare import OperatiuniBancare
from rapoarte import RapoarteBancare


def _dreptunghi_rotunjit(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r: float = 18,
    **kwargs,
):
    puncte = [
        x1 + r, y1,
        x1 + r, y1,
        x2 - r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(puncte, smooth=True, **kwargs)


class AplicatieBancara:
    TIPURI_INTRARI = {
        "DEPUNERE",
        "TRANSFER_PRIMIT",
        "DOBANDA",
        "ECONOMII_RETRAGERE",
    }

    TIPURI_IESIRI_ZILNICE = {"RETRAGERE", "TRANSFER_TRIMIS", "PLATA_FACTURA"}

    ETICHETE_TIP = {
        "DEPUNERE": ("↓", "Depunere"),
        "RETRAGERE": ("↑", "Retragere"),
        "TRANSFER_TRIMIS": ("↗", "Transfer trimis"),
        "TRANSFER_PRIMIT": ("↙", "Transfer primit"),
        "PLATA_FACTURA": ("≡", "Plată factură"),
        "ECONOMII_DEPUNERE": ("★", "Către economii"),
        "ECONOMII_RETRAGERE": ("★", "Din economii"),
        "DOBANDA": ("%", "Dobândă economii"),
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
        self.pagina_curenta = "acasa"
        self.mod_auth = "login"
        self._email_reset_activ: Optional[str] = None
        self._nav_butoane: Dict[str, tk.Button] = {}

        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")

        self.root.title("MasterBank — Digital Banking")
        self.root.geometry("1120x700")
        self.root.minsize(960, 620)

        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)

        self._aplica_stil_ttk()
        self.afiseaza_ecran_autentificare()

    def _c(self) -> Dict[str, str]:
        if self.dark_mode:
            return {
                "bg": "#0B0E14",
                "sidebar": "#111622",
                "card": "#161C2C",
                "card_alt": "#1D2436",
                "border": "#252E42",
                "fg": "#F8FAFC",
                "muted": "#94A3B8",
                "accent": "#3B82F6",
                "accent_hover": "#2563EB",
                "accent_soft": "#1B2942",
                "input_bg": "#111622",
                "green": "#34D399",
                "green_soft": "#102C26",
                "red": "#F87171",
                "red_soft": "#311920",
                "amber": "#FBBF24",
                "amber_soft": "#332813",
                "card_bank_bg": "#0F172A",
                "card_bank_accent": "#1E3A8A",
                "btn_sec": "#1F2937",
                "btn_sec_hover": "#334155",
            }
        return {
            "bg": "#F3F5F9",
            "sidebar": "#FFFFFF",
            "card": "#FFFFFF",
            "card_alt": "#F8FAFC",
            "border": "#E2E8F0",
            "fg": "#0F172A",
            "muted": "#64748B",
            "accent": "#0066FF",
            "accent_hover": "#0052CC",
            "accent_soft": "#EAF2FF",
            "input_bg": "#F8FAFC",
            "green": "#059669",
            "green_soft": "#ECFDF5",
            "red": "#DC2626",
            "red_soft": "#FEF2F2",
            "amber": "#D97706",
            "amber_soft": "#FFFBEB",
            "card_bank_bg": "#111827",
            "card_bank_accent": "#1D4ED8",
            "btn_sec": "#EEF2F6",
            "btn_sec_hover": "#E2E8F0",
        }

    def _aplica_stil_ttk(self) -> None:
        c = self._c()
        self.root.configure(bg=c["bg"])
        self.container.configure(bg=c["bg"])
        self.style.configure(
            "Modern.TCombobox",
            fieldbackground=c["input_bg"],
            background=c["card"],
            foreground=c["fg"],
            bordercolor=c["border"],
            arrowcolor=c["fg"],
            padding=6,
        )
        self.style.map(
            "Modern.TCombobox",
            fieldbackground=[("readonly", c["input_bg"])],
            foreground=[("readonly", c["fg"])],
            selectbackground=[("readonly", c["input_bg"])],
            selectforeground=[("readonly", c["fg"])],
        )

    def _curata_widget(self, parinte: tk.Widget) -> None:
        self.root.unbind_all("<MouseWheel>")
        for widget in parinte.winfo_children():
            widget.destroy()

    def _creeaza_card(
        self, parinte: tk.Widget, padx: int = 20, pady: int = 18
    ) -> tk.Frame:
        c = self._c()
        return tk.Frame(
            parinte,
            bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1,
            padx=padx,
            pady=pady,
        )

    def _creeaza_buton(
        self,
        parinte: tk.Widget,
        text: str,
        command: Callable,
        stil: str = "primary",
        padx: int = 16,
        pady: int = 9,
        font=("Segoe UI", 10, "bold"),
    ) -> tk.Button:
        c = self._c()
        if stil == "primary":
            bg, hover, fg = c["accent"], c["accent_hover"], "#FFFFFF"
        elif stil == "danger":
            bg, hover, fg = c["red_soft"], c["red"], c["red"]
        else:
            bg, hover, fg = c["btn_sec"], c["btn_sec_hover"], c["fg"]

        btn = tk.Button(
            parinte,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground="#FFFFFF" if stil in ("primary", "danger") else fg,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=padx,
            pady=pady,
            font=font,
        )

        def on_enter(_e):
            btn.configure(bg=hover)
            if stil == "danger":
                btn.configure(fg="#FFFFFF")

        def on_leave(_e):
            btn.configure(bg=bg, fg=fg)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def _creeaza_input(
        self,
        parinte: tk.Widget,
        eticheta: str = "",
        show: str = "",
        valoare_initiala: str = "",
        spatiu_jos: int = 12,
    ) -> tk.Entry:
        c = self._c()
        if eticheta:
            tk.Label(
                parinte,
                text=eticheta,
                bg=parinte.cget("bg"),
                fg=c["muted"],
                font=("Segoe UI", 9, "bold"),
            ).pack(anchor="w", pady=(0, 4))

        wrap = tk.Frame(
            parinte,
            bg=c["input_bg"],
            highlightbackground=c["border"],
            highlightthickness=1,
            padx=10,
            pady=7,
        )
        wrap.pack(fill="x", pady=(0, spatiu_jos))

        entry = tk.Entry(
            wrap,
            bg=c["input_bg"],
            fg=c["fg"],
            insertbackground=c["fg"],
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
            show=show,
        )
        entry.pack(side="left", fill="x", expand=True)
        if valoare_initiala:
            entry.insert(0, valoare_initiala)

        if show:
            stare = {"ascuns": True}
            toggle = tk.Label(
                wrap,
                text="Arată",
                bg=c["input_bg"],
                fg=c["accent"],
                font=("Segoe UI", 8, "bold"),
                cursor="hand2",
                padx=4,
            )
            toggle.pack(side="right", padx=(6, 0))

            def comuta_vizibilitate(_e=None):
                stare["ascuns"] = not stare["ascuns"]
                entry.configure(show=show if stare["ascuns"] else "")
                toggle.configure(text="Arată" if stare["ascuns"] else "Ascunde")

            toggle.bind("<Button-1>", comuta_vizibilitate)

        entry.bind(
            "<FocusIn>", lambda _e: wrap.configure(highlightbackground=c["accent"])
        )
        entry.bind(
            "<FocusOut>", lambda _e: wrap.configure(highlightbackground=c["border"])
        )
        return entry

    def _comuta_tema(self) -> None:
        self.dark_mode = not self.dark_mode
        self._aplica_stil_ttk()
        if self.auth.este_autentificat():
            self.afiseaza_panou_principal(self.pagina_curenta)
        else:
            self.afiseaza_ecran_autentificare()

    def _calculeaza_iesiri_azi(self, utilizator) -> float:
        azi = datetime.now().strftime("%Y-%m-%d")
        total = 0.0
        for tr in utilizator.istoric:
            if (
                str(tr.get("data", "")).startswith(azi)
                and tr.get("tip") in self.TIPURI_IESIRI_ZILNICE
            ):
                total += float(tr.get("suma", 0.0))
        return round(total, 2)

    def _formateaza_suma(self, valoare: float) -> str:
        return f"{valoare:,.2f}".replace(",", " ")

    # ==========================================================
    # ECRAN AUTENTIFICARE / INREGISTRARE / RESETARE PAROLA
    # ==========================================================
    def afiseaza_ecran_autentificare(self) -> None:
        self._curata_widget(self.container)
        c = self._c()
        self.container.configure(bg=c["bg"])

        top_bar = tk.Frame(self.container, bg=c["bg"], padx=24, pady=16)
        top_bar.pack(fill="x")

        tk.Label(
            top_bar,
            text="●  MasterBank",
            bg=c["bg"],
            fg=c["accent"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left")

        self._creeaza_buton(
            top_bar,
            text="☀ Light" if self.dark_mode else "☾ Dark",
            command=self._comuta_tema,
            stil="secondary",
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right")

        card = self._creeaza_card(self.container, padx=32, pady=24)
        card.place(relx=0.5, rely=0.52, anchor="center", width=430)

        if self.mod_auth == "login":
            tk.Label(
                card,
                text="Bine ai revenit",
                bg=c["card"],
                fg=c["fg"],
                font=("Segoe UI", 20, "bold"),
            ).pack(anchor="w")
            tk.Label(
                card,
                text="Conectează-te pentru a-ți gestiona contul.",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 10),
            ).pack(anchor="w", pady=(4, 20))

            self.entry_login_user = self._creeaza_input(
                card, "Username, Email sau Telefon"
            )
            self.entry_login_pass = self._creeaza_input(
                card, "Parolă", show="•", spatiu_jos=6
            )
            self.entry_login_pass.bind("<Return>", lambda _e: self._executa_login())

            forgot_row = tk.Frame(card, bg=c["card"])
            forgot_row.pack(fill="x", pady=(0, 14))
            link_forgot = tk.Label(
                forgot_row,
                text="Ai uitat parola?",
                bg=c["card"],
                fg=c["accent"],
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            link_forgot.pack(side="right")
            link_forgot.bind(
                "<Button-1>", lambda _e: self._schimba_mod_auth("forgot")
            )

            self._creeaza_buton(
                card, "Conectare", self._executa_login, stil="primary", pady=11
            ).pack(fill="x", pady=(0, 14))

            footer = tk.Frame(card, bg=c["card"])
            footer.pack(fill="x")
            tk.Label(
                footer,
                text="Nu ai încă un cont?",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 9),
            ).pack(side="left")
            link = tk.Label(
                footer,
                text="Creează cont",
                bg=c["card"],
                fg=c["accent"],
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            link.pack(side="left", padx=(6, 0))
            link.bind("<Button-1>", lambda _e: self._schimba_mod_auth("signup"))

        elif self.mod_auth == "signup":
            tk.Label(
                card,
                text="Deschide cont nou",
                bg=c["card"],
                fg=c["fg"],
                font=("Segoe UI", 19, "bold"),
            ).pack(anchor="w")
            tk.Label(
                card,
                text="Primești instant un IBAN unic și card virtual.",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 9),
            ).pack(anchor="w", pady=(3, 14))

            self.entry_signup_nume = self._creeaza_input(
                card, "Nume complet", spatiu_jos=9
            )
            self.entry_signup_email = self._creeaza_input(
                card, "Email", spatiu_jos=9
            )

            rand_user_tel = tk.Frame(card, bg=c["card"])
            rand_user_tel.pack(fill="x")
            rand_user_tel.columnconfigure(0, weight=1)
            rand_user_tel.columnconfigure(1, weight=1)

            col_u = tk.Frame(rand_user_tel, bg=c["card"])
            col_u.grid(row=0, column=0, sticky="ew", padx=(0, 6))
            self.entry_signup_user = self._creeaza_input(
                col_u, "Username", spatiu_jos=9
            )

            col_t = tk.Frame(rand_user_tel, bg=c["card"])
            col_t.grid(row=0, column=1, sticky="ew", padx=(6, 0))
            self.entry_signup_telefon = self._creeaza_input(
                col_t, "Telefon", spatiu_jos=9
            )

            self.entry_signup_pass = self._creeaza_input(
                card, "Parolă (min. 4 caractere)", show="•", spatiu_jos=9
            )
            self.entry_signup_sold = self._creeaza_input(
                card, "Sold inițial (RON)", valoare_initiala="0", spatiu_jos=12
            )

            self._creeaza_buton(
                card, "Creează cont", self._executa_signup, stil="primary", pady=10
            ).pack(fill="x", pady=(0, 12))

            footer = tk.Frame(card, bg=c["card"])
            footer.pack(fill="x")
            tk.Label(
                footer,
                text="Ai deja un cont?",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 9),
            ).pack(side="left")
            link = tk.Label(
                footer,
                text="Autentifică-te",
                bg=c["card"],
                fg=c["accent"],
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            link.pack(side="left", padx=(6, 0))
            link.bind("<Button-1>", lambda _e: self._schimba_mod_auth("login"))

        else:
            tk.Label(
                card,
                text="Resetare parolă",
                bg=c["card"],
                fg=c["fg"],
                font=("Segoe UI", 19, "bold"),
            ).pack(anchor="w")

            if self._email_reset_activ is None:
                tk.Label(
                    card,
                    text="Introdu adresa de email asociată contului tău.",
                    bg=c["card"],
                    fg=c["muted"],
                    font=("Segoe UI", 9),
                ).pack(anchor="w", pady=(4, 18))

                self.entry_reset_email = self._creeaza_input(card, "Email")
                self.entry_reset_email.bind(
                    "<Return>", lambda _e: self._executa_trimite_cod_reset()
                )

                self._creeaza_buton(
                    card,
                    "Trimite cod pe email",
                    self._executa_trimite_cod_reset,
                    stil="primary",
                    pady=11,
                ).pack(fill="x", pady=(4, 14))
            else:
                tk.Label(
                    card,
                    text=f"Am trimis un cod de 6 cifre către {self._email_reset_activ}",
                    bg=c["card"],
                    fg=c["muted"],
                    font=("Segoe UI", 9),
                    wraplength=350,
                    justify="left",
                ).pack(anchor="w", pady=(4, 16))

                self.entry_reset_cod = self._creeaza_input(
                    card, "Cod de verificare (6 cifre)", spatiu_jos=10
                )
                self.entry_reset_parola = self._creeaza_input(
                    card, "Parolă nouă (min. 4 caractere)", show="•", spatiu_jos=14
                )
                self.entry_reset_parola.bind(
                    "<Return>", lambda _e: self._executa_confirma_reset()
                )

                self._creeaza_buton(
                    card,
                    "Schimbă parola",
                    self._executa_confirma_reset,
                    stil="primary",
                    pady=10,
                ).pack(fill="x", pady=(0, 8))

                self._creeaza_buton(
                    card,
                    "Retrimite codul",
                    self._executa_retrimite_cod,
                    stil="secondary",
                    pady=8,
                    font=("Segoe UI", 9, "bold"),
                ).pack(fill="x", pady=(0, 12))

            link_inapoi = tk.Label(
                card,
                text="← Înapoi la autentificare",
                bg=c["card"],
                fg=c["accent"],
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            link_inapoi.pack(anchor="w")
            link_inapoi.bind("<Button-1>", lambda _e: self._schimba_mod_auth("login"))

    def _schimba_mod_auth(self, mod: str) -> None:
        self.mod_auth = mod
        if mod != "forgot":
            self._email_reset_activ = None
        self.afiseaza_ecran_autentificare()

    def _executa_login(self) -> None:
        try:
            self.auth.login(
                self.entry_login_user.get(), self.entry_login_pass.get()
            )
            self.afiseaza_panou_principal("acasa")
        except ValueError as err:
            messagebox.showerror("Autentificare eșuată", str(err))

    def _executa_signup(self) -> None:
        email = self.entry_signup_email.get().strip()
        telefon = self.entry_signup_telefon.get().strip()
        if not email:
            messagebox.showerror(
                "Eroare", "Adresa de email este obligatorie pentru conturile noi."
            )
            return
        if not telefon:
            messagebox.showerror(
                "Eroare", "Numărul de telefon este obligatoriu pentru conturile noi."
            )
            return

        sold_text = self.entry_signup_sold.get().strip() or "0"
        try:
            sold_initial = float(sold_text)
        except ValueError:
            messagebox.showerror("Eroare", "Soldul inițial trebuie să fie un număr.")
            return

        try:
            self.admin = AdminUtilizator(self.fisier_date)
            utilizator = self.admin.sign_up(
                self.entry_signup_nume.get(),
                self.entry_signup_user.get(),
                self.entry_signup_pass.get(),
                sold_initial,
                email=email,
                telefon=telefon,
            )
            messagebox.showinfo(
                "Cont creat cu succes",
                f"Bun venit la MasterBank, {utilizator.nume_complet}!\n\n"
                f"Username: {utilizator.username}\n"
                f"Email: {utilizator.email}\n"
                f"Telefon: {utilizator.telefon}\n"
                f"IBAN: {utilizator.iban}",
            )
            self.mod_auth = "login"
            self.afiseaza_ecran_autentificare()
        except ValueError as err:
            messagebox.showerror("Eroare înregistrare", str(err))

    def _executa_trimite_cod_reset(self) -> None:
        email = self.entry_reset_email.get().strip().lower()
        try:
            cod = self.auth.solicita_resetare_parola(email)
            self._email_reset_activ = email
            messagebox.showinfo(
                "Email primit — MasterBank",
                f"Către: {email}\nSubiect: Resetare parolă MasterBank\n\n"
                f"Codul tău de verificare este: {cod}\n\n"
                f"Introdu acest cod în aplicație pentru a seta o parolă nouă.",
            )
            self.afiseaza_ecran_autentificare()
        except ValueError as err:
            messagebox.showerror("Eroare resetare", str(err))

    def _executa_retrimite_cod(self) -> None:
        if not self._email_reset_activ:
            return
        try:
            cod = self.auth.solicita_resetare_parola(self._email_reset_activ)
            messagebox.showinfo(
                "Email primit — MasterBank",
                f"Către: {self._email_reset_activ}\n"
                f"Noul tău cod de verificare este: {cod}",
            )
        except ValueError as err:
            messagebox.showerror("Eroare", str(err))

    def _executa_confirma_reset(self) -> None:
        if not self._email_reset_activ:
            return
        try:
            self.auth.reseteaza_parola_cu_cod(
                self._email_reset_activ,
                self.entry_reset_cod.get(),
                self.entry_reset_parola.get(),
            )
            self._email_reset_activ = None
            self.mod_auth = "login"
            messagebox.showinfo(
                "Parolă resetată",
                "Parola a fost actualizată cu succes. Te poți autentifica acum cu noua parolă.",
            )
            self.afiseaza_ecran_autentificare()
        except ValueError as err:
            messagebox.showerror("Eroare resetare", str(err))

    # ==========================================================
    # SHELL PRINCIPAL (SIDEBAR + ZONA DE CONTINUT)
    # ==========================================================
    def afiseaza_panou_principal(self, pagina: str = "acasa") -> None:
        self.pagina_curenta = pagina
        utilizator = self.auth.reincarca_utilizator_curent()
        if utilizator is None:
            self.afiseaza_ecran_autentificare()
            return

        self._curata_widget(self.container)
        c = self._c()
        self.container.configure(bg=c["bg"])

        sidebar = tk.Frame(self.container, bg=c["sidebar"], width=230)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Frame(self.container, bg=c["border"], width=1).pack(
            side="left", fill="y"
        )

        logo_box = tk.Frame(sidebar, bg=c["sidebar"], padx=22, pady=24)
        logo_box.pack(fill="x")
        tk.Label(
            logo_box,
            text="●  MasterBank",
            bg=c["sidebar"],
            fg=c["accent"],
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            logo_box,
            text=utilizator.nume_complet,
            bg=c["sidebar"],
            fg=c["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        nav_wrap = tk.Frame(sidebar, bg=c["sidebar"], padx=14)
        nav_wrap.pack(fill="x", pady=(6, 0))
        self._nav_butoane = {}

        elemente_nav = [
            ("acasa", "⌂   Acasă"),
            ("tranzactii", "⇄   Tranzacții"),
            ("economii", "★   Economii"),
            ("statistici", "◔   Statistici"),
            ("setari", "⚙   Setări"),
        ]
        for cheie, eticheta in elemente_nav:
            activ = cheie == self.pagina_curenta
            btn = tk.Button(
                nav_wrap,
                text=eticheta,
                anchor="w",
                command=lambda k=cheie: self.deschide_pagina(k),
                bg=c["accent_soft"] if activ else c["sidebar"],
                fg=c["accent"] if activ else c["fg"],
                activebackground=c["accent_soft"],
                activeforeground=c["accent"],
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=14,
                pady=11,
                font=("Segoe UI", 10, "bold" if activ else "normal"),
            )
            btn.pack(fill="x", pady=3)
            self._nav_butoane[cheie] = btn

        footer_side = tk.Frame(sidebar, bg=c["sidebar"], padx=14, pady=18)
        footer_side.pack(side="bottom", fill="x")

        self._creeaza_buton(
            footer_side,
            text="☀  Light Mode" if self.dark_mode else "☾  Dark Mode",
            command=self._comuta_tema,
            stil="secondary",
            pady=8,
            font=("Segoe UI", 9, "bold"),
        ).pack(fill="x", pady=(0, 8))

        self._creeaza_buton(
            footer_side,
            text="Deconectare",
            command=self._executa_logout,
            stil="danger",
            pady=8,
            font=("Segoe UI", 9, "bold"),
        ).pack(fill="x")

        self.zona_continut = tk.Frame(self.container, bg=c["bg"], padx=28, pady=24)
        self.zona_continut.pack(side="left", fill="both", expand=True)

        self.deschide_pagina(self.pagina_curenta)

    def deschide_pagina(self, pagina: str) -> None:
        self.pagina_curenta = pagina
        c = self._c()

        for cheie, btn in self._nav_butoane.items():
            activ = cheie == pagina
            btn.configure(
                bg=c["accent_soft"] if activ else c["sidebar"],
                fg=c["accent"] if activ else c["fg"],
                font=("Segoe UI", 10, "bold" if activ else "normal"),
            )

        self._curata_widget(self.zona_continut)
        utilizator = self.auth.reincarca_utilizator_curent()
        if utilizator is None:
            self.afiseaza_ecran_autentificare()
            return

        if pagina == "acasa":
            self._pagina_acasa(utilizator)
        elif pagina == "tranzactii":
            self._pagina_tranzactii(utilizator)
        elif pagina == "economii":
            self._pagina_economii(utilizator)
        elif pagina == "statistici":
            self._pagina_statistici(utilizator)
        elif pagina == "setari":
            self._pagina_setari(utilizator)

    def _executa_logout(self) -> None:
        self.auth.logout()
        self.mod_auth = "login"
        self.afiseaza_ecran_autentificare()

    # ==========================================================
    # PAGINA 1: ACASA (DASHBOARD)
    # ==========================================================
    def _pagina_acasa(self, utilizator) -> None:
        c = self._c()
        prenume = utilizator.nume_complet.split()[0]

        header = tk.Frame(self.zona_continut, bg=c["bg"])
        header.pack(fill="x", pady=(0, 18))

        tk.Label(
            header,
            text=f"Salut, {prenume}",
            bg=c["bg"],
            fg=c["fg"],
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Privire de ansamblu asupra contului tău",
            bg=c["bg"],
            fg=c["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        rand_sus = tk.Frame(self.zona_continut, bg=c["bg"])
        rand_sus.pack(fill="x", pady=(0, 18))
        rand_sus.columnconfigure(0, weight=3)
        rand_sus.columnconfigure(1, weight=2)

        card_sold = self._creeaza_card(rand_sus, padx=24, pady=22)
        card_sold.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        tk.Label(
            card_sold,
            text="CONT CURENT RON",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        tk.Label(
            card_sold,
            text=f"{self._formateaza_suma(utilizator.sold)} RON",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 28, "bold"),
        ).pack(anchor="w", pady=(4, 6))

        iban_row = tk.Frame(card_sold, bg=c["card"])
        iban_row.pack(anchor="w", pady=(0, 18))
        tk.Label(
            iban_row,
            text=utilizator.iban,
            bg=c["card"],
            fg=c["muted"],
            font=("Consolas", 10),
        ).pack(side="left")

        btn_copy = tk.Button(
            iban_row,
            text="Copiază",
            bg=c["accent_soft"],
            fg=c["accent"],
            activebackground=c["accent"],
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=9,
            pady=2,
            font=("Segoe UI", 8, "bold"),
        )
        btn_copy.configure(
            command=lambda: self._copiaza_iban_rapid(utilizator.iban, btn_copy)
        )
        btn_copy.pack(side="left", padx=(10, 0))

        actiuni_row = tk.Frame(card_sold, bg=c["card"])
        actiuni_row.pack(fill="x")
        actiuni = [
            ("+", "Depune", self._modal_depunere),
            ("↗", "Transferă", self._modal_transfer),
            ("↓", "Retrage", self._modal_retragere),
            ("≡", "Facturi", self._modal_factura),
        ]
        for idx, (simbol, text_act, cmd) in enumerate(actiuni):
            actiuni_row.columnconfigure(idx, weight=1)
            self._creeaza_buton_rapid(
                actiuni_row, simbol, text_act, cmd
            ).grid(row=0, column=idx, sticky="n")

        card_vizual_wrap = tk.Frame(rand_sus, bg=c["bg"])
        card_vizual_wrap.grid(row=0, column=1, sticky="nsew")
        canvas_card = tk.Canvas(
            card_vizual_wrap,
            width=330,
            height=210,
            bg=c["bg"],
            highlightthickness=0,
        )
        canvas_card.pack(fill="both", expand=True)
        canvas_card.bind(
            "<Configure>",
            lambda e: self._deseneaza_card_virtual(
                canvas_card, utilizator, e.width, e.height
            ),
        )

        rand_jos = tk.Frame(self.zona_continut, bg=c["bg"])
        rand_jos.pack(fill="both", expand=True)
        rand_jos.columnconfigure(0, weight=3)
        rand_jos.columnconfigure(1, weight=2)
        rand_jos.rowconfigure(0, weight=1)

        card_recente = self._creeaza_card(rand_jos, padx=22, pady=18)
        card_recente.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        head_rec = tk.Frame(card_recente, bg=c["card"])
        head_rec.pack(fill="x", pady=(0, 12))
        tk.Label(
            head_rec,
            text="Tranzacții recente",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        vezi_tot = tk.Label(
            head_rec,
            text="Vezi tot →",
            bg=c["card"],
            fg=c["accent"],
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        vezi_tot.pack(side="right")
        vezi_tot.bind("<Button-1>", lambda _e: self.deschide_pagina("tranzactii"))

        ultimele = list(reversed(utilizator.istoric[-5:]))
        if not ultimele:
            tk.Label(
                card_recente,
                text="Nu ai încă tranzacții. Folosește butonul + Depune pentru a începe.",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 10),
            ).pack(pady=40)
        else:
            for idx, tr in enumerate(ultimele):
                self._rand_tranzactie(
                    card_recente, tr, cu_separator=idx < len(ultimele) - 1
                )

        col_dreapta = tk.Frame(rand_jos, bg=c["bg"])
        col_dreapta.grid(row=0, column=1, sticky="nsew")

        card_eco = self._creeaza_card(col_dreapta, padx=20, pady=18)
        card_eco.pack(fill="x", pady=(0, 14))

        eco_head = tk.Frame(card_eco, bg=c["card"])
        eco_head.pack(fill="x")
        tk.Label(
            eco_head,
            text="★  Seif Economii",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")
        tk.Label(
            eco_head,
            text="5.0% / an",
            bg=c["green_soft"],
            fg=c["green"],
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
        ).pack(side="right")

        tk.Label(
            card_eco,
            text=f"{self._formateaza_suma(utilizator.sold_economii)} RON",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 19, "bold"),
        ).pack(anchor="w", pady=(10, 10))

        self._creeaza_buton(
            card_eco,
            "Gestionează economii",
            lambda: self.deschide_pagina("economii"),
            stil="secondary",
            pady=7,
            font=("Segoe UI", 9, "bold"),
        ).pack(fill="x")

        card_lim = self._creeaza_card(col_dreapta, padx=20, pady=18)
        card_lim.pack(fill="both", expand=True)

        iesiri_azi = self._calculeaza_iesiri_azi(utilizator)
        limita = max(utilizator.limita_zilnica, 0.01)
        procent = min(iesiri_azi / limita, 1.0)

        tk.Label(
            card_lim,
            text="Limită zilnică cheltuieli",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w")

        tk.Label(
            card_lim,
            text=f"{self._formateaza_suma(iesiri_azi)} / {self._formateaza_suma(utilizator.limita_zilnica)} RON azi",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(4, 12))

        bara = tk.Canvas(
            card_lim, height=10, bg=c["card"], highlightthickness=0
        )
        bara.pack(fill="x")

        def deseneaza_bara(event):
            bara.delete("all")
            w = max(event.width, 40)
            _dreptunghi_rotunjit(
                bara, 0, 0, w, 10, r=5, fill=c["btn_sec"], outline=""
            )
            if procent > 0:
                culoare_bara = c["red"] if procent > 0.85 else c["accent"]
                w_fill = max(w * procent, 12)
                _dreptunghi_rotunjit(
                    bara, 0, 0, w_fill, 10, r=5, fill=culoare_bara, outline=""
                )

        bara.bind("<Configure>", deseneaza_bara)

    def _creeaza_buton_rapid(
        self, parinte: tk.Widget, simbol: str, eticheta: str, command: Callable
    ) -> tk.Frame:
        c = self._c()
        box = tk.Frame(parinte, bg=c["card"], cursor="hand2")

        canvas = tk.Canvas(
            box, width=48, height=48, bg=c["card"], highlightthickness=0, cursor="hand2"
        )
        canvas.pack()
        cerc = canvas.create_oval(
            2, 2, 46, 46, fill=c["accent_soft"], outline=""
        )
        txt = canvas.create_text(
            24, 24, text=simbol, fill=c["accent"], font=("Segoe UI", 16, "bold")
        )

        lbl = tk.Label(
            box,
            text=eticheta,
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        lbl.pack(pady=(6, 0))

        def on_enter(_e):
            canvas.itemconfig(cerc, fill=c["accent"])
            canvas.itemconfig(txt, fill="#FFFFFF")

        def on_leave(_e):
            canvas.itemconfig(cerc, fill=c["accent_soft"])
            canvas.itemconfig(txt, fill=c["accent"])

        for w in (box, canvas, lbl):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", lambda _e: command())

        return box

    def _deseneaza_card_virtual(
        self, canvas: tk.Canvas, utilizator, w: int, h: int
    ) -> None:
        canvas.delete("all")
        if w < 100 or h < 100:
            return
        c = self._c()

        _dreptunghi_rotunjit(
            canvas, 2, 2, w - 2, h - 2, r=20, fill=c["card_bank_bg"], outline=""
        )
        canvas.create_oval(
            w - 130, -40, w + 40, 130, fill=c["card_bank_accent"], outline=""
        )
        canvas.create_oval(
            w - 90, h - 90, w + 50, h + 50, fill="#1E293B", outline=""
        )

        canvas.create_text(
            24, 28, text="MasterBank", fill="#FFFFFF", anchor="w", font=("Segoe UI", 13, "bold")
        )
        canvas.create_text(
            w - 24, 28, text="DEBIT", fill="#93C5FD", anchor="e", font=("Segoe UI", 9, "bold")
        )

        _dreptunghi_rotunjit(canvas, 24, 66, 62, 92, r=6, fill="#EAB308", outline="")

        ultimele_4 = utilizator.iban[-4:] if len(utilizator.iban) >= 4 else "0000"
        canvas.create_text(
            24,
            h - 62,
            text=f"••••   ••••   ••••   {ultimele_4}",
            fill="#F8FAFC",
            anchor="w",
            font=("Consolas", 13, "bold"),
        )

        canvas.create_text(
            24,
            h - 26,
            text=utilizator.nume_complet.upper(),
            fill="#CBD5E1",
            anchor="w",
            font=("Segoe UI", 9, "bold"),
        )

        canvas.create_oval(w - 64, h - 42, w - 40, h - 18, fill="#EF4444", outline="")
        canvas.create_oval(w - 48, h - 42, w - 24, h - 18, fill="#F59E0B", outline="")

    def _copiaza_iban_rapid(self, iban: str, btn: tk.Button) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(iban)
        btn.configure(text="✓ Copiat")
        self.root.after(
            1500, lambda: btn.configure(text="Copiază") if btn.winfo_exists() else None
        )

    def _rand_tranzactie(
        self, parinte: tk.Widget, tr: Dict, cu_separator: bool = True
    ) -> None:
        c = self._c()
        tip = tr.get("tip", "")
        este_intrare = tip in self.TIPURI_INTRARI
        simbol, titlu_default = self.ETICHETE_TIP.get(tip, ("•", tip))

        if tip == "PLATA_FACTURA":
            badge_bg, badge_fg = c["amber_soft"], c["amber"]
        elif este_intrare:
            badge_bg, badge_fg = c["green_soft"], c["green"]
        else:
            badge_bg, badge_fg = c["accent_soft"], c["accent"]

        row = tk.Frame(parinte, bg=c["card"], pady=7)
        row.pack(fill="x")

        ic = tk.Canvas(row, width=36, height=36, bg=c["card"], highlightthickness=0)
        ic.pack(side="left", padx=(0, 12))
        ic.create_oval(1, 1, 35, 35, fill=badge_bg, outline="")
        ic.create_text(18, 18, text=simbol, fill=badge_fg, font=("Segoe UI", 12, "bold"))

        info = tk.Frame(row, bg=c["card"])
        info.pack(side="left", fill="x", expand=True)

        detalii = str(tr.get("detalii", "")).strip() or titlu_default
        if len(detalii) > 54:
            detalii = detalii[:51] + "..."
        tk.Label(
            info,
            text=detalii,
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            info,
            text=f"{tr.get('data', '')}  •  {titlu_default}",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 8),
            anchor="w",
        ).pack(anchor="w")

        dreapta = tk.Frame(row, bg=c["card"])
        dreapta.pack(side="right", padx=(10, 0))

        suma = float(tr.get("suma", 0.0))
        semn = "+" if este_intrare else "-"
        culoare_suma = c["green"] if este_intrare else c["fg"]
        tk.Label(
            dreapta,
            text=f"{semn}{self._formateaza_suma(suma)} RON",
            bg=c["card"],
            fg=culoare_suma,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="e")

        tk.Label(
            dreapta,
            text=f"Sold: {self._formateaza_suma(float(tr.get('sold_dupa', 0.0)))} RON",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 8),
        ).pack(anchor="e")

        if cu_separator:
            tk.Frame(parinte, bg=c["border"], height=1).pack(fill="x")

    # ==========================================================
    # MODALE ACTIUNI RAPIDE
    # ==========================================================
    def _creeaza_modal(self, titlu: str, subtitlu: str, h: int = 380) -> tk.Toplevel:
        c = self._c()
        modal = tk.Toplevel(self.root)
        modal.title(titlu)
        modal.configure(bg=c["card"])
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        w = 420
        x = self.root.winfo_x() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - h) // 2
        modal.geometry(f"{w}x{h}+{max(x, 40)}+{max(y, 40)}")
        modal.bind("<Escape>", lambda _e: modal.destroy())

        body = tk.Frame(modal, bg=c["card"], padx=26, pady=22)
        body.pack(fill="both", expand=True)

        tk.Label(
            body, text=titlu, bg=c["card"], fg=c["fg"], font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            body, text=subtitlu, bg=c["card"], fg=c["muted"], font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 18))

        modal.body = body
        return modal

    def _modal_depunere(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        c = self._c()
        modal = self._creeaza_modal(
            "Depunere fonduri", "Adaugă bani instant în contul curent.", h=370
        )

        entry_suma = self._creeaza_input(modal.body, "Sumă (RON)")

        chips = tk.Frame(modal.body, bg=c["card"])
        chips.pack(fill="x", pady=(0, 12))
        for val in ("100", "500", "1000"):
            self._creeaza_buton(
                chips,
                f"+{val} RON",
                lambda v=val: (
                    entry_suma.delete(0, tk.END),
                    entry_suma.insert(0, v),
                ),
                stil="secondary",
                padx=10,
                pady=4,
                font=("Segoe UI", 8, "bold"),
            ).pack(side="left", padx=(0, 6))

        entry_det = self._creeaza_input(modal.body, "Detalii (opțional)")

        def confirma():
            try:
                self.operatiuni.depunere(
                    utilizator.username,
                    entry_suma.get(),
                    entry_det.get() or "Depunere numerar",
                )
                modal.destroy()
                self.deschide_pagina(self.pagina_curenta)
            except ValueError as err:
                messagebox.showerror("Eroare depunere", str(err), parent=modal)

        self._creeaza_buton(
            modal.body, "Confirmă depunerea", confirma, stil="primary", pady=10
        ).pack(fill="x", pady=(6, 0))

    def _modal_retragere(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        modal = self._creeaza_modal(
            "Retragere numerar",
            f"Disponibil: {self._formateaza_suma(utilizator.sold)} RON",
            h=330,
        )

        entry_suma = self._creeaza_input(modal.body, "Sumă (RON)")
        entry_det = self._creeaza_input(modal.body, "Detalii (opțional)")

        def confirma():
            try:
                self.operatiuni.retragere(
                    utilizator.username,
                    entry_suma.get(),
                    entry_det.get() or "Retragere numerar",
                )
                modal.destroy()
                self.deschide_pagina(self.pagina_curenta)
            except ValueError as err:
                messagebox.showerror("Eroare retragere", str(err), parent=modal)

        self._creeaza_buton(
            modal.body, "Confirmă retragerea", confirma, stil="primary", pady=10
        ).pack(fill="x", pady=(6, 0))

    def _modal_transfer(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        c = self._c()
        modal = self._creeaza_modal(
            "Transfer bancar",
            f"Disponibil: {self._formateaza_suma(utilizator.sold)} RON",
            h=465,
        )

        self.admin = AdminUtilizator(self.fisier_date)
        optiuni = [
            f"[Favorit] {alias} | {iban}"
            for alias, iban in utilizator.beneficiari_salvati.items()
        ]
        for u in self.admin.listeaza_utilizatori():
            if u.username != utilizator.username:
                optiuni.append(f"{u.nume_complet} ({u.username}) | {u.iban}")

        tk.Label(
            modal.body,
            text="Alege destinatar (opțional)",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        combo = ttk.Combobox(
            modal.body, values=optiuni, state="readonly", style="Modern.TCombobox"
        )
        combo.pack(fill="x", pady=(0, 12))

        entry_iban = self._creeaza_input(modal.body, "IBAN destinatar")
        entry_suma = self._creeaza_input(modal.body, "Sumă (RON)")
        entry_det = self._creeaza_input(modal.body, "Detalii transfer")

        def pe_selectie(_e):
            val = combo.get()
            if " | " in val:
                entry_iban.delete(0, tk.END)
                entry_iban.insert(0, val.split(" | ")[-1].strip())

        combo.bind("<<ComboboxSelected>>", pe_selectie)

        def confirma():
            try:
                self.operatiuni.transfer(
                    utilizator.username,
                    entry_iban.get(),
                    entry_suma.get(),
                    entry_det.get() or "Transfer bancar",
                )
                modal.destroy()
                self.deschide_pagina(self.pagina_curenta)
            except ValueError as err:
                messagebox.showerror("Eroare transfer", str(err), parent=modal)

        self._creeaza_buton(
            modal.body, "Trimite banii", confirma, stil="primary", pady=10
        ).pack(fill="x", pady=(6, 0))

    def _modal_factura(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        c = self._c()
        modal = self._creeaza_modal(
            "Plată factură",
            f"Disponibil: {self._formateaza_suma(utilizator.sold)} RON",
            h=400,
        )

        tk.Label(
            modal.body,
            text="Furnizor",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        combo_furn = ttk.Combobox(
            modal.body,
            values=["Enel Energie", "Digi", "Engie Gaz", "Apă Nova", "Chirie"],
            style="Modern.TCombobox",
        )
        combo_furn.set("Enel Energie")
        combo_furn.pack(fill="x", pady=(0, 12))

        entry_cod = self._creeaza_input(modal.body, "Cod client / Referință")
        entry_suma = self._creeaza_input(modal.body, "Sumă (RON)")

        def confirma():
            try:
                self.operatiuni.plata_factura(
                    utilizator.username,
                    combo_furn.get(),
                    entry_suma.get(),
                    entry_cod.get(),
                )
                modal.destroy()
                self.deschide_pagina(self.pagina_curenta)
            except ValueError as err:
                messagebox.showerror("Eroare plată", str(err), parent=modal)

        self._creeaza_buton(
            modal.body, "Plătește factura", confirma, stil="primary", pady=10
        ).pack(fill="x", pady=(6, 0))

    # ==========================================================
    # PAGINA 2: TRANZACTII
    # ==========================================================
    def _pagina_tranzactii(self, utilizator) -> None:
        c = self._c()

        tk.Label(
            self.zona_continut,
            text="Tranzacții",
            bg=c["bg"],
            fg=c["fg"],
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w", pady=(0, 14))

        card_filtre = self._creeaza_card(self.zona_continut, padx=16, pady=12)
        card_filtre.pack(fill="x", pady=(0, 14))

        row_f = tk.Frame(card_filtre, bg=c["card"])
        row_f.pack(fill="x")

        search_wrap = tk.Frame(
            row_f,
            bg=c["input_bg"],
            highlightbackground=c["border"],
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        search_wrap.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(
            search_wrap, text="⌕", bg=c["input_bg"], fg=c["muted"], font=("Segoe UI", 11)
        ).pack(side="left", padx=(0, 6))
        self.entry_cautare = tk.Entry(
            search_wrap,
            bg=c["input_bg"],
            fg=c["fg"],
            insertbackground=c["fg"],
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
        )
        self.entry_cautare.pack(side="left", fill="x", expand=True)
        self.entry_cautare.bind(
            "<KeyRelease>", lambda _e: self._actualizeaza_lista_tranzactii()
        )

        self.combo_filtru_tip = ttk.Combobox(
            row_f,
            state="readonly",
            width=18,
            style="Modern.TCombobox",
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
        self.combo_filtru_tip.pack(side="left", padx=(0, 8))
        self.combo_filtru_tip.bind(
            "<<ComboboxSelected>>", lambda _e: self._actualizeaza_lista_tranzactii()
        )

        self.entry_data_start = self._mini_input_data(row_f, "De la (YYYY-MM-DD)")
        self.entry_data_sfarsit = self._mini_input_data(row_f, "Până la")

        self._creeaza_buton(
            row_f,
            "Filtrează",
            self._actualizeaza_lista_tranzactii,
            stil="primary",
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 6))

        self._creeaza_buton(
            row_f,
            "Reset",
            self._reseteaza_filtre_tranzactii,
            stil="secondary",
            padx=10,
            pady=6,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        card_lista = self._creeaza_card(self.zona_continut, padx=0, pady=0)
        card_lista.pack(fill="both", expand=True)

        canvas = tk.Canvas(card_lista, bg=c["card"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(card_lista, orient="vertical", command=canvas.yview)
        self.lista_tr_container = tk.Frame(canvas, bg=c["card"], padx=22, pady=12)

        win_id = canvas.create_window(
            (0, 0), window=self.lista_tr_container, anchor="nw"
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        self.lista_tr_container.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width)
        )

        def pe_scroll(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda _e: self.root.bind_all("<MouseWheel>", pe_scroll))
        canvas.bind("<Leave>", lambda _e: self.root.unbind_all("<MouseWheel>"))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._actualizeaza_lista_tranzactii()

    def _mini_input_data(self, parinte: tk.Widget, placeholder: str) -> tk.Entry:
        c = self._c()
        wrap = tk.Frame(
            parinte,
            bg=c["input_bg"],
            highlightbackground=c["border"],
            highlightthickness=1,
            padx=8,
            pady=6,
        )
        wrap.pack(side="left", padx=(0, 8))
        entry = tk.Entry(
            wrap,
            width=12,
            bg=c["input_bg"],
            fg=c["fg"],
            insertbackground=c["fg"],
            relief="flat",
            bd=0,
            font=("Segoe UI", 9),
        )
        entry.pack()
        entry.placeholder = placeholder
        entry.insert(0, placeholder)
        entry.configure(fg=c["muted"])

        def on_in(_e):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.configure(fg=c["fg"])

        def on_out(_e):
            if not entry.get().strip():
                entry.insert(0, placeholder)
                entry.configure(fg=c["muted"])

        entry.bind("<FocusIn>", on_in)
        entry.bind("<FocusOut>", on_out)
        return entry

    def _valoare_data(self, entry: tk.Entry) -> Optional[str]:
        val = entry.get().strip()
        if not val or val == getattr(entry, "placeholder", ""):
            return None
        return val

    def _actualizeaza_lista_tranzactii(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        c = self._c()

        tip = self.combo_filtru_tip.get()
        tip_param = None if tip == "TOATE" else tip
        data_start = self._valoare_data(self.entry_data_start)
        data_sfarsit = self._valoare_data(self.entry_data_sfarsit)
        cautare = self.entry_cautare.get().strip() or None

        try:
            rezultate = self.rapoarte.filtreaza_tranzactii(
                utilizator.username,
                tip=tip_param,
                data_start=data_start,
                data_sfarsit=data_sfarsit,
                cautare=cautare,
            )
        except ValueError as err:
            messagebox.showerror("Filtru invalid", str(err))
            return

        for w in self.lista_tr_container.winfo_children():
            w.destroy()

        if not rezultate:
            tk.Label(
                self.lista_tr_container,
                text="Nu au fost găsite tranzacții pentru filtrele selectate.",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 10),
            ).pack(pady=40)
            return

        invers = list(reversed(rezultate))
        for idx, tr in enumerate(invers):
            self._rand_tranzactie(
                self.lista_tr_container, tr, cu_separator=idx < len(invers) - 1
            )

    def _reseteaza_filtre_tranzactii(self) -> None:
        c = self._c()
        self.combo_filtru_tip.set("TOATE")
        self.entry_cautare.delete(0, tk.END)
        for entry in (self.entry_data_start, self.entry_data_sfarsit):
            entry.delete(0, tk.END)
            entry.insert(0, entry.placeholder)
            entry.configure(fg=c["muted"])
        self._actualizeaza_lista_tranzactii()

    # ==========================================================
    # PAGINA 3: ECONOMII
    # ==========================================================
    def _pagina_economii(self, utilizator) -> None:
        c = self._c()

        tk.Label(
            self.zona_continut,
            text="Seif Economii",
            bg=c["bg"],
            fg=c["fg"],
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w", pady=(0, 16))

        hero = self._creeaza_card(self.zona_continut, padx=26, pady=24)
        hero.pack(fill="x", pady=(0, 18))

        top_eco = tk.Frame(hero, bg=c["card"])
        top_eco.pack(fill="x")
        tk.Label(
            top_eco,
            text="SOLD ECONOMII",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Label(
            top_eco,
            text="Dobândă activă: 5.0% / an",
            bg=c["green_soft"],
            fg=c["green"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=3,
        ).pack(side="right")

        tk.Label(
            hero,
            text=f"{self._formateaza_suma(utilizator.sold_economii)} RON",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 30, "bold"),
        ).pack(anchor="w", pady=(6, 4))

        tk.Label(
            hero,
            text=f"Sold disponibil în contul curent: {self._formateaza_suma(utilizator.sold)} RON",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(0, 16))

        self._creeaza_buton(
            hero,
            "★  Simulează trecerea unei luni (+dobândă)",
            self._executa_dobanda,
            stil="primary",
            pady=10,
        ).pack(anchor="w")

        grid_eco = tk.Frame(self.zona_continut, bg=c["bg"])
        grid_eco.pack(fill="x")
        grid_eco.columnconfigure(0, weight=1)
        grid_eco.columnconfigure(1, weight=1)

        card_dep = self._creeaza_card(grid_eco, padx=22, pady=20)
        card_dep.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(
            card_dep,
            text="Adaugă în economii",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))
        self.entry_eco_dep = self._creeaza_input(card_dep, "Sumă din contul curent (RON)")
        self._creeaza_buton(
            card_dep, "Mută în economii", self._executa_eco_dep, stil="primary"
        ).pack(fill="x")

        card_ret = self._creeaza_card(grid_eco, padx=22, pady=20)
        card_ret.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(
            card_ret,
            text="Retrage în contul curent",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))
        self.entry_eco_ret = self._creeaza_input(card_ret, "Sumă din economii (RON)")
        self._creeaza_buton(
            card_ret, "Transferă în cont curent", self._executa_eco_ret, stil="secondary"
        ).pack(fill="x")

    def _executa_eco_dep(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.economii.depune_in_economii(
                utilizator.username, self.entry_eco_dep.get()
            )
            self.deschide_pagina("economii")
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
            self.deschide_pagina("economii")
        except ValueError as err:
            messagebox.showerror("Eroare economii", str(err))

    def _executa_dobanda(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            dobanda = self.economii.simuleaza_dobanda_lunara(utilizator.username)
            self.deschide_pagina("economii")
            messagebox.showinfo(
                "Dobândă creditată",
                f"Ai primit +{self._formateaza_suma(dobanda)} RON dobândă în contul de economii.",
            )
        except ValueError as err:
            messagebox.showerror("Eroare dobândă", str(err))

    # ==========================================================
    # PAGINA 4: STATISTICI & EXPORT CSV
    # ==========================================================
    def _pagina_statistici(self, utilizator) -> None:
        c = self._c()
        sumar = self.rapoarte.sumar_cont(utilizator.username)

        head = tk.Frame(self.zona_continut, bg=c["bg"])
        head.pack(fill="x", pady=(0, 16))
        tk.Label(
            head,
            text="Statistici & Rapoarte",
            bg=c["bg"],
            fg=c["fg"],
            font=("Segoe UI", 22, "bold"),
        ).pack(side="left")

        self._creeaza_buton(
            head,
            "↓  Exportă extras CSV",
            self._exporta_csv,
            stil="primary",
            pady=8,
        ).pack(side="right")

        kpi_row = tk.Frame(self.zona_continut, bg=c["bg"])
        kpi_row.pack(fill="x", pady=(0, 16))
        for i in range(3):
            kpi_row.columnconfigure(i, weight=1)

        kpi_date = [
            ("TOTAL INTRĂRI", f"+{self._formateaza_suma(sumar['total_intrari'])} RON", c["green"]),
            ("TOTAL IEȘIRI", f"-{self._formateaza_suma(sumar['total_iesiri'])} RON", c["red"]),
            ("FLUX NET", f"{self._formateaza_suma(sumar['flux_net'])} RON", c["accent"]),
        ]
        for idx, (titlu, val, col) in enumerate(kpi_date):
            card = self._creeaza_card(kpi_row, padx=20, pady=16)
            padx_grid = (0, 10) if idx == 0 else ((10, 0) if idx == 2 else (5, 5))
            card.grid(row=0, column=idx, sticky="nsew", padx=padx_grid)
            tk.Label(
                card, text=titlu, bg=c["card"], fg=c["muted"], font=("Segoe UI", 8, "bold")
            ).pack(anchor="w")
            tk.Label(
                card, text=val, bg=c["card"], fg=col, font=("Segoe UI", 18, "bold")
            ).pack(anchor="w", pady=(6, 0))

        jos = tk.Frame(self.zona_continut, bg=c["bg"])
        jos.pack(fill="both", expand=True)
        jos.columnconfigure(0, weight=3)
        jos.columnconfigure(1, weight=2)
        jos.rowconfigure(0, weight=1)

        card_grafic = self._creeaza_card(jos, padx=20, pady=18)
        card_grafic.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        tk.Label(
            card_grafic,
            text="Distribuție operațiuni",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        canvas_g = tk.Canvas(card_grafic, bg=c["card"], highlightthickness=0)
        canvas_g.pack(fill="both", expand=True)
        canvas_g.bind(
            "<Configure>",
            lambda e: self._deseneaza_grafic_modern(canvas_g, sumar, e.width, e.height),
        )

        card_detalii = self._creeaza_card(jos, padx=20, pady=18)
        card_detalii.grid(row=0, column=1, sticky="nsew")

        tk.Label(
            card_detalii,
            text="Sumar detaliat",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        linii = [
            ("Total tranzacții", str(sumar["numar_tranzactii"])),
            ("Depuneri", f"{self._formateaza_suma(sumar['total_depuneri'])} RON"),
            ("Retrageri", f"{self._formateaza_suma(sumar['total_retrageri'])} RON"),
            ("Transferuri primite", f"{self._formateaza_suma(sumar['total_transferuri_primite'])} RON"),
            ("Transferuri trimise", f"{self._formateaza_suma(sumar['total_transferuri_trimise'])} RON"),
            ("Plăți facturi", f"{self._formateaza_suma(sumar['total_facturi'])} RON"),
            ("Dobândă câștigată", f"{self._formateaza_suma(sumar['total_dobanda'])} RON"),
        ]
        for idx, (k, v) in enumerate(linii):
            r = tk.Frame(card_detalii, bg=c["card"], pady=6)
            r.pack(fill="x")
            tk.Label(r, text=k, bg=c["card"], fg=c["muted"], font=("Segoe UI", 9)).pack(side="left")
            tk.Label(
                r, text=v, bg=c["card"], fg=c["fg"], font=("Segoe UI", 9, "bold")
            ).pack(side="right")
            if idx < len(linii) - 1:
                tk.Frame(card_detalii, bg=c["border"], height=1).pack(fill="x")

    def _deseneaza_grafic_modern(
        self, canvas: tk.Canvas, sumar: Dict, w: int, h: int
    ) -> None:
        canvas.delete("all")
        if w < 120 or h < 120:
            return
        c = self._c()

        date = [
            ("Depuneri", sumar["total_depuneri"], c["green"]),
            ("Retrageri", sumar["total_retrageri"], c["red"]),
            ("Primite", sumar["total_transferuri_primite"], c["accent"]),
            ("Trimise", sumar["total_transferuri_trimise"], "#8B5CF6"),
            ("Facturi", sumar["total_facturi"], c["amber"]),
        ]
        maxim = max((val for _, val, _ in date), default=0.0)
        if maxim <= 0:
            canvas.create_text(
                w / 2,
                h / 2,
                text="Efectuează câteva tranzacții pentru a vedea graficul.",
                fill=c["muted"],
                font=("Segoe UI", 10),
            )
            return

        margine_sus = 32
        margine_jos = 38
        zona_h = max(h - margine_sus - margine_jos, 40)
        slot = (w - 30) / len(date)

        for pas in (0.25, 0.5, 0.75, 1.0):
            y_linie = h - margine_jos - zona_h * pas
            canvas.create_line(
                15, y_linie, w - 15, y_linie, fill=c["border"], dash=(3, 4)
            )

        for idx, (eticheta, val, col) in enumerate(date):
            xc = 15 + slot * idx + slot / 2
            bw = min(slot * 0.48, 48)
            bh = (val / maxim) * zona_h
            y_jos = h - margine_jos
            y_sus = y_jos - bh

            if bh > 6:
                _dreptunghi_rotunjit(
                    canvas,
                    xc - bw / 2,
                    y_sus,
                    xc + bw / 2,
                    y_jos,
                    r=min(8, bh / 2),
                    fill=col,
                    outline="",
                )
            elif bh > 0:
                canvas.create_rectangle(
                    xc - bw / 2, y_sus, xc + bw / 2, y_jos, fill=col, outline=""
                )

            canvas.create_text(
                xc,
                y_sus - 12,
                text=f"{val:.0f}",
                fill=c["fg"],
                font=("Segoe UI", 8, "bold"),
            )
            canvas.create_text(
                xc,
                y_jos + 16,
                text=eticheta,
                fill=c["muted"],
                font=("Segoe UI", 8, "bold"),
            )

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
            messagebox.showinfo("Export reușit", f"Extrasul a fost salvat în:\n{cale}")
        except (ValueError, OSError) as err:
            messagebox.showerror("Eroare export", str(err))

    # ==========================================================
    # PAGINA 5: SETARI & AGENDA BENEFICIARI
    # ==========================================================
    def _pagina_setari(self, utilizator) -> None:
        c = self._c()

        tk.Label(
            self.zona_continut,
            text="Setări & Securitate",
            bg=c["bg"],
            fg=c["fg"],
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w", pady=(0, 16))

        sus = tk.Frame(self.zona_continut, bg=c["bg"])
        sus.pack(fill="x", pady=(0, 16))
        sus.columnconfigure(0, weight=1)
        sus.columnconfigure(1, weight=1)

        card_lim = self._creeaza_card(sus, padx=22, pady=18)
        card_lim.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(
            card_lim,
            text="Limită zilnică de cheltuieli",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            card_lim,
            text=f"Limită actuală: {self._formateaza_suma(utilizator.limita_zilnica)} RON / zi",
            bg=c["card"],
            fg=c["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 12))

        self.entry_limita_noua = self._creeaza_input(card_lim, "Limită nouă (RON)")
        self._creeaza_buton(
            card_lim, "Actualizează limita", self._executa_limita, stil="primary"
        ).pack(fill="x")

        card_par = self._creeaza_card(sus, padx=22, pady=18)
        card_par.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(
            card_par,
            text="Securitate parolă",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        self.entry_parola_veche = self._creeaza_input(card_par, "Parola actuală", show="•")
        self.entry_parola_noua = self._creeaza_input(card_par, "Parola nouă", show="•")
        self._creeaza_buton(
            card_par,
            "Schimbă parola",
            self._executa_schimbare_parola,
            stil="secondary",
        ).pack(fill="x")

        card_ag = self._creeaza_card(self.zona_continut, padx=22, pady=18)
        card_ag.pack(fill="both", expand=True)
        tk.Label(
            card_ag,
            text="Agendă beneficiari favoriți",
            bg=c["card"],
            fg=c["fg"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        form_ag = tk.Frame(card_ag, bg=c["card"])
        form_ag.pack(fill="x", pady=(0, 12))
        form_ag.columnconfigure(0, weight=1)
        form_ag.columnconfigure(1, weight=2)

        col1 = tk.Frame(form_ag, bg=c["card"])
        col1.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry_ben_nume = self._creeaza_input(col1, "Alias / Nume")

        col2 = tk.Frame(form_ag, bg=c["card"])
        col2.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.entry_ben_iban = self._creeaza_input(col2, "IBAN beneficiar")

        self._creeaza_buton(
            form_ag,
            "+ Adaugă",
            self._executa_adauga_beneficiar,
            stil="primary",
            pady=8,
        ).grid(row=0, column=2, sticky="s", pady=(0, 12))

        if not utilizator.beneficiari_salvati:
            tk.Label(
                card_ag,
                text="Nu ai beneficiari salvați. Adaugă IBAN-uri frecvente pentru transferuri rapide.",
                bg=c["card"],
                fg=c["muted"],
                font=("Segoe UI", 9),
            ).pack(anchor="w", pady=12)
        else:
            for alias, iban in utilizator.beneficiari_salvati.items():
                r = tk.Frame(card_ag, bg=c["card_alt"], padx=14, pady=9)
                r.pack(fill="x", pady=3)
                tk.Label(
                    r, text=alias, bg=c["card_alt"], fg=c["fg"], font=("Segoe UI", 10, "bold")
                ).pack(side="left")
                tk.Label(
                    r, text=iban, bg=c["card_alt"], fg=c["muted"], font=("Consolas", 9)
                ).pack(side="left", padx=(14, 0))
                self._creeaza_buton(
                    r,
                    "Șterge",
                    lambda a=alias: self._executa_sterge_beneficiar(a),
                    stil="danger",
                    padx=10,
                    pady=3,
                    font=("Segoe UI", 8, "bold"),
                ).pack(side="right")

    def _executa_limita(self) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.operatiuni.seteaza_limita_zilnica(
                utilizator.username, self.entry_limita_noua.get()
            )
            self.deschide_pagina("setari")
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
            self.deschide_pagina("setari")
            messagebox.showinfo("Succes", "Parola a fost actualizată.")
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
            self.deschide_pagina("setari")
        except ValueError as err:
            messagebox.showerror("Eroare agendă", str(err))

    def _executa_sterge_beneficiar(self, alias: str) -> None:
        utilizator = self.auth.obtine_utilizator_curent()
        if utilizator is None:
            return
        try:
            self.admin.sterge_beneficiar(utilizator.username, alias)
            self.deschide_pagina("setari")
        except ValueError as err:
            messagebox.showerror("Eroare agendă", str(err))