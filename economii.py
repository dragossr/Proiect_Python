from datetime import datetime
from typing import Dict
from stocare import incarca_json, salveaza_json
from utilizator import UtilizatorBancar


class EconomiiBancare:
    DOBANDA_ANUALA_IMPLICITA = 0.05

    def __init__(self, fisier_date: str = "date_bancare.json"):
        self.fisier_date = fisier_date

    def _incarca_toti(self) -> Dict[str, UtilizatorBancar]:
        date_brute = incarca_json(self.fisier_date)
        return {
            username: UtilizatorBancar.from_dict(date)
            for username, date in date_brute.items()
        }

    def _salveaza_toti(self, utilizatori: Dict[str, UtilizatorBancar]) -> None:
        date_de_salvat = {
            username: utilizator.to_dict()
            for username, utilizator in utilizatori.items()
        }
        salveaza_json(self.fisier_date, date_de_salvat)

    def _valideaza_suma(self, suma: float) -> float:
        try:
            valoare = float(suma)
        except (TypeError, ValueError):
            raise ValueError("Suma introdusă nu este un număr valid.")

        if valoare <= 0:
            raise ValueError("Suma trebuie să fie mai mare decât 0.")

        return round(valoare, 2)

    def _creeaza_tranzactie(
        self, tip: str, suma: float, detalii: str, sold_dupa: float
    ) -> Dict:
        return {
            "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tip": tip,
            "suma": suma,
            "detalii": detalii,
            "sold_dupa": sold_dupa,
        }

    def depune_in_economii(
        self, username: str, suma: float
    ) -> UtilizatorBancar:
        suma_valida = self._valideaza_suma(suma)
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = utilizatori[username_curat]
        if suma_valida > utilizator.sold:
            raise ValueError("Fonduri insuficiente în contul curent.")

        utilizator.sold = round(utilizator.sold - suma_valida, 2)
        utilizator.sold_economii = round(
            utilizator.sold_economii + suma_valida, 2
        )
        utilizator.istoric.append(
            self._creeaza_tranzactie(
                "ECONOMII_DEPUNERE",
                suma_valida,
                f"Transfer către economii (Sold economii: {utilizator.sold_economii:.2f} RON)",
                utilizator.sold,
            )
        )

        self._salveaza_toti(utilizatori)
        return utilizator

    def retrage_din_economii(
        self, username: str, suma: float
    ) -> UtilizatorBancar:
        suma_valida = self._valideaza_suma(suma)
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = utilizatori[username_curat]
        if suma_valida > utilizator.sold_economii:
            raise ValueError("Fonduri insuficiente în contul de economii.")

        utilizator.sold_economii = round(
            utilizator.sold_economii - suma_valida, 2
        )
        utilizator.sold = round(utilizator.sold + suma_valida, 2)
        utilizator.istoric.append(
            self._creeaza_tranzactie(
                "ECONOMII_RETRAGERE",
                suma_valida,
                f"Retragere din economii (Sold economii: {utilizator.sold_economii:.2f} RON)",
                utilizator.sold,
            )
        )

        self._salveaza_toti(utilizatori)
        return utilizator

    def simuleaza_dobanda_lunara(
        self, username: str, rata_anuala: float = DOBANDA_ANUALA_IMPLICITA
    ) -> float:
        if rata_anuala <= 0:
            raise ValueError("Rata dobânzii trebuie să fie pozitivă.")

        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = utilizatori[username_curat]
        if utilizator.sold_economii <= 0:
            raise ValueError("Nu ai fonduri în contul de economii.")

        dobanda = round(utilizator.sold_economii * (rata_anuala / 12), 2)
        if dobanda <= 0:
            dobanda = 0.01

        utilizator.sold_economii = round(utilizator.sold_economii + dobanda, 2)
        utilizator.istoric.append(
            self._creeaza_tranzactie(
                "DOBANDA",
                dobanda,
                f"Dobândă lunară {rata_anuala * 100:.1f}%/an (Sold economii: {utilizator.sold_economii:.2f} RON)",
                utilizator.sold,
            )
        )

        self._salveaza_toti(utilizatori)
        return dobanda