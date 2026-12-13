from typing import Optional
from stocare import incarca_json, salveaza_json
from utilizator import UtilizatorBancar


class Autentificare:
    MAX_INCERCARI = 3

    def __init__(self, fisier_date: str = "date_bancare.json"):
        self.fisier_date = fisier_date
        self.utilizator_curent: Optional[UtilizatorBancar] = None

    def login(self, username: str, parola: str) -> UtilizatorBancar:
        username_curat = username.strip().lower()

        if not username_curat or not parola:
            raise ValueError("Username-ul și parola sunt obligatorii.")

        date_utilizatori = incarca_json(self.fisier_date)

        if username_curat not in date_utilizatori:
            raise ValueError("Username sau parolă incorectă.")

        utilizator = UtilizatorBancar.from_dict(date_utilizatori[username_curat])

        if utilizator.blocat:
            raise ValueError(
                "Contul este blocat după prea multe încercări greșite."
            )

        if not utilizator.verifica_parola(parola):
            utilizator.incercari_esuate += 1
            if utilizator.incercari_esuate >= self.MAX_INCERCARI:
                utilizator.blocat = True
            date_utilizatori[username_curat] = utilizator.to_dict()
            salveaza_json(self.fisier_date, date_utilizatori)

            if utilizator.blocat:
                raise ValueError(
                    "Contul a fost blocat după 3 încercări greșite."
                )
            raise ValueError("Username sau parolă incorectă.")

        if utilizator.incercari_esuate > 0 or utilizator.parola == parola:
            utilizator.incercari_esuate = 0
            utilizator.parola = UtilizatorBancar.hash_parola(parola)
            date_utilizatori[username_curat] = utilizator.to_dict()
            salveaza_json(self.fisier_date, date_utilizatori)

        self.utilizator_curent = utilizator
        return utilizator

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