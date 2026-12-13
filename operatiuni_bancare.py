from datetime import datetime
from typing import Dict, List, Optional
from stocare import incarca_json, salveaza_json
from utilizator import UtilizatorBancar


class OperatiuniBancare:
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

    def _gaseste_dupa_iban(
        self, utilizatori: Dict[str, UtilizatorBancar], iban: str
    ) -> Optional[UtilizatorBancar]:
        iban_curat = iban.strip().upper()
        for utilizator in utilizatori.values():
            if utilizator.iban.upper() == iban_curat:
                return utilizator
        return None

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

    def depunere(
        self, username: str, suma: float, detalii: str = "Depunere numerar"
    ) -> UtilizatorBancar:
        suma_valida = self._valideaza_suma(suma)
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = utilizatori[username_curat]
        utilizator.sold = round(utilizator.sold + suma_valida, 2)
        utilizator.istoric.append(
            self._creeaza_tranzactie(
                "DEPUNERE", suma_valida, detalii.strip() or "Depunere numerar", utilizator.sold
            )
        )

        self._salveaza_toti(utilizatori)
        return utilizator

    def retragere(
        self, username: str, suma: float, detalii: str = "Retragere numerar"
    ) -> UtilizatorBancar:
        suma_valida = self._valideaza_suma(suma)
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = utilizatori[username_curat]

        if suma_valida > utilizator.sold:
            raise ValueError("Fonduri insuficiente.")

        utilizator.sold = round(utilizator.sold - suma_valida, 2)
        utilizator.istoric.append(
            self._creeaza_tranzactie(
                "RETRAGERE", suma_valida, detalii.strip() or "Retragere numerar", utilizator.sold
            )
        )

        self._salveaza_toti(utilizatori)
        return utilizator

    def transfer(
        self,
        username_expeditor: str,
        iban_destinatar: str,
        suma: float,
        detalii: str = "Transfer bancar",
    ) -> UtilizatorBancar:
        suma_valida = self._valideaza_suma(suma)
        username_curat = username_expeditor.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul expeditor nu a fost găsit.")

        expeditor = utilizatori[username_curat]
        destinatar = self._gaseste_dupa_iban(utilizatori, iban_destinatar)

        if destinatar is None:
            raise ValueError("IBAN-ul destinatar nu a fost găsit.")

        if destinatar.username == expeditor.username:
            raise ValueError("Nu poți face un transfer către propriul cont.")

        if suma_valida > expeditor.sold:
            raise ValueError("Fonduri insuficiente pentru transfer.")

        descriere = detalii.strip() or "Transfer bancar"

        expeditor.sold = round(expeditor.sold - suma_valida, 2)
        expeditor.istoric.append(
            self._creeaza_tranzactie(
                "TRANSFER_TRIMIS",
                suma_valida,
                f"Către {destinatar.nume_complet} ({destinatar.iban}) - {descriere}",
                expeditor.sold,
            )
        )

        destinatar.sold = round(destinatar.sold + suma_valida, 2)
        destinatar.istoric.append(
            self._creeaza_tranzactie(
                "TRANSFER_PRIMIT",
                suma_valida,
                f"De la {expeditor.nume_complet} ({expeditor.iban}) - {descriere}",
                destinatar.sold,
            )
        )

        self._salveaza_toti(utilizatori)
        return expeditor

    def obtine_sold(self, username: str) -> float:
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        return utilizatori[username_curat].sold

    def obtine_istoric(self, username: str) -> List[Dict]:
        username_curat = username.strip().lower()
        utilizatori = self._incarca_toti()

        if username_curat not in utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        return utilizatori[username_curat].istoric