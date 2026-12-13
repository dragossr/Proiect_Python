import random
from typing import Dict, Optional, Tuple
from stocare import incarca_json, salveaza_json
from utilizator import UtilizatorBancar


class Autentificare:
    MAX_INCERCARI = 3

    def __init__(self, fisier_date: str = "date_bancare.json"):
        self.fisier_date = fisier_date
        self.utilizator_curent: Optional[UtilizatorBancar] = None
        self._coduri_resetare: Dict[str, Tuple[str, str]] = {}

    def _gaseste_username(
        self, date_utilizatori: Dict, identificator: str
    ) -> Optional[str]:
        ident_curat = identificator.strip().lower()
        telefon_curat = UtilizatorBancar.normalizeaza_telefon(identificator)

        if ident_curat in date_utilizatori:
            return ident_curat

        for username, date in date_utilizatori.items():
            email_salvat = str(date.get("email", "")).strip().lower()
            telefon_salvat = UtilizatorBancar.normalizeaza_telefon(
                str(date.get("telefon", ""))
            )
            if email_salvat and ident_curat == email_salvat:
                return username
            if telefon_salvat and telefon_curat == telefon_salvat:
                return username

        return None

    def login(self, identificator: str, parola: str) -> UtilizatorBancar:
        ident_curat = identificator.strip()

        if not ident_curat or not parola:
            raise ValueError(
                "Identificatorul (username, email sau telefon) și parola sunt obligatorii."
            )

        date_utilizatori = incarca_json(self.fisier_date)
        username_gasit = self._gaseste_username(date_utilizatori, ident_curat)

        if username_gasit is None:
            raise ValueError("Date de autentificare incorecte.")

        utilizator = UtilizatorBancar.from_dict(date_utilizatori[username_gasit])

        if utilizator.blocat:
            raise ValueError(
                "Contul este blocat după prea multe încercări greșite."
            )

        if not utilizator.verifica_parola(parola):
            utilizator.incercari_esuate += 1
            if utilizator.incercari_esuate >= self.MAX_INCERCARI:
                utilizator.blocat = True
            date_utilizatori[username_gasit] = utilizator.to_dict()
            salveaza_json(self.fisier_date, date_utilizatori)

            if utilizator.blocat:
                raise ValueError(
                    "Contul a fost blocat după 3 încercări greșite."
                )
            raise ValueError("Date de autentificare incorecte.")

        if utilizator.incercari_esuate > 0 or utilizator.parola == parola:
            utilizator.incercari_esuate = 0
            utilizator.parola = UtilizatorBancar.hash_parola(parola)
            date_utilizatori[username_gasit] = utilizator.to_dict()
            salveaza_json(self.fisier_date, date_utilizatori)

        self.utilizator_curent = utilizator
        return utilizator

    def solicita_resetare_parola(self, email: str) -> str:
        email_curat = email.strip().lower()
        if not email_curat or "@" not in email_curat:
            raise ValueError("Introdu o adresă de email validă.")

        date_utilizatori = incarca_json(self.fisier_date)
        username_gasit = None
        for username, date in date_utilizatori.items():
            if str(date.get("email", "")).strip().lower() == email_curat:
                username_gasit = username
                break

        if username_gasit is None:
            raise ValueError("Nu există niciun cont asociat acestui email.")

        cod = f"{random.randint(100000, 999999)}"
        self._coduri_resetare[email_curat] = (username_gasit, cod)
        return cod

    def reseteaza_parola_cu_cod(
        self, email: str, cod: str, parola_noua: str
    ) -> None:
        email_curat = email.strip().lower()
        cod_curat = cod.strip()

        if email_curat not in self._coduri_resetare:
            raise ValueError(
                "Nu există o cerere activă de resetare pentru acest email."
            )

        username_gasit, cod_asteptat = self._coduri_resetare[email_curat]
        if cod_curat != cod_asteptat:
            raise ValueError("Codul de verificare este incorect.")

        if len(parola_noua) < 4:
            raise ValueError(
                "Parola nouă trebuie să aibă cel puțin 4 caractere."
            )

        date_utilizatori = incarca_json(self.fisier_date)
        if username_gasit not in date_utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = UtilizatorBancar.from_dict(date_utilizatori[username_gasit])
        utilizator.parola = UtilizatorBancar.hash_parola(parola_noua)
        utilizator.blocat = False
        utilizator.incercari_esuate = 0
        date_utilizatori[username_gasit] = utilizator.to_dict()
        salveaza_json(self.fisier_date, date_utilizatori)

        del self._coduri_resetare[email_curat]

    def schimba_parola(
        self, username: str, parola_veche: str, parola_noua: str
    ) -> None:
        username_curat = username.strip().lower()

        if len(parola_noua) < 4:
            raise ValueError(
                "Parola nouă trebuie să aibă cel puțin 4 caractere."
            )

        date_utilizatori = incarca_json(self.fisier_date)
        if username_curat not in date_utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = UtilizatorBancar.from_dict(date_utilizatori[username_curat])
        if not utilizator.verifica_parola(parola_veche):
            raise ValueError("Parola veche este incorectă.")

        utilizator.parola = UtilizatorBancar.hash_parola(parola_noua)
        date_utilizatori[username_curat] = utilizator.to_dict()
        salveaza_json(self.fisier_date, date_utilizatori)

        if (
            self.utilizator_curent is not None
            and self.utilizator_curent.username == username_curat
        ):
            self.utilizator_curent = utilizator

    def deblocheaza_cont(self, username: str) -> None:
        username_curat = username.strip().lower()
        date_utilizatori = incarca_json(self.fisier_date)

        if username_curat not in date_utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = UtilizatorBancar.from_dict(date_utilizatori[username_curat])
        utilizator.blocat = False
        utilizator.incercari_esuate = 0
        date_utilizatori[username_curat] = utilizator.to_dict()
        salveaza_json(self.fisier_date, date_utilizatori)

    def logout(self) -> None:
        self.utilizator_curent = None

    def este_autentificat(self) -> bool:
        return self.utilizator_curent is not None

    def obtine_utilizator_curent(self) -> Optional[UtilizatorBancar]:
        return self.utilizator_curent

    def reincarca_utilizator_curent(self) -> Optional[UtilizatorBancar]:
        if self.utilizator_curent is None:
            return None

        date_utilizatori = incarca_json(self.fisier_date)
        username = self.utilizator_curent.username

        if username in date_utilizatori:
            self.utilizator_curent = UtilizatorBancar.from_dict(
                date_utilizatori[username]
            )
        return self.utilizator_curent