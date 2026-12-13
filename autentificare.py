from typing import Optional
from stocare import incarca_json
from utilizator import UtilizatorBancar


class Autentificare:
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

        if utilizator.parola != parola:
            raise ValueError("Username sau parolă incorectă.")

        self.utilizator_curent = utilizator
        return utilizator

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
            self.utilizator_curent = UtilizatorBancar.from_dict(date_utilizatori[username])
        return self.utilizator_curent