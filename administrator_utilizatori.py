import random
from typing import Dict, List
from stocare import incarca_json, salveaza_json
from utilizator import UtilizatorBancar


class AdminUtilizator:
    def __init__(self, fisier_date: str = "date_bancare.json"):
        self.fisier_date = fisier_date
        self.utilizatori: Dict[str, UtilizatorBancar] = self._incarca_utilizatori()

    def _incarca_utilizatori(self) -> Dict[str, UtilizatorBancar]:
        date_brute = incarca_json(self.fisier_date)
        return {
            username: UtilizatorBancar.from_dict(date)
            for username, date in date_brute.items()
        }

    def _salveaza_utilizatori(self) -> None:
        date_de_salvat = {
            username: utilizator.to_dict()
            for username, utilizator in self.utilizatori.items()
        }
        salveaza_json(self.fisier_date, date_de_salvat)

    def _genereaza_iban_unic(self) -> str:
        ibanuri_existente = {u.iban for u in self.utilizatori.values()}
        while True:
            cifre_control = random.randint(10, 99)
            numar_cont = "".join(str(random.randint(0, 9)) for _ in range(16))
            iban_nou = f"RO{cifre_control}MSTR{numar_cont}"
            if iban_nou not in ibanuri_existente:
                return iban_nou

    def sign_up(
        self,
        nume_complet: str,
        username: str,
        parola: str,
        sold_initial: float = 0.0,
        email: str = "",
        telefon: str = "",
    ) -> UtilizatorBancar:
        self.utilizatori = self._incarca_utilizatori()
        username_curat = username.strip().lower()
        email_curat = email.strip().lower()
        telefon_curat = UtilizatorBancar.normalizeaza_telefon(telefon)

        if not nume_complet.strip():
            raise ValueError("Numele complet este obligatoriu.")
        if not username_curat:
            raise ValueError("Username-ul este obligatoriu.")
        if len(parola) < 4:
            raise ValueError("Parola trebuie să aibă cel puțin 4 caractere.")
        if sold_initial < 0:
            raise ValueError("Soldul inițial nu poate fi negativ.")
        if username_curat in self.utilizatori:
            raise ValueError("Acest username există deja.")

        if email_curat:
            if "@" not in email_curat or "." not in email_curat.split("@")[-1]:
                raise ValueError("Adresa de email nu este validă.")
            if any(u.email == email_curat for u in self.utilizatori.values()):
                raise ValueError("Acest email este deja asociat unui alt cont.")

        if telefon_curat:
            cifre = telefon_curat[1:] if telefon_curat.startswith("+") else telefon_curat
            if not cifre.isdigit() or len(cifre) < 10 or len(cifre) > 15:
                raise ValueError(
                    "Numărul de telefon nu este valid (minim 10 cifre)."
                )
            if any(u.telefon == telefon_curat for u in self.utilizatori.values()):
                raise ValueError(
                    "Acest număr de telefon este deja asociat unui alt cont."
                )

        iban_unic = self._genereaza_iban_unic()
        parola_criptata = UtilizatorBancar.hash_parola(parola)
        utilizator_nou = UtilizatorBancar(
            nume_complet=nume_complet,
            username=username_curat,
            parola=parola_criptata,
            iban=iban_unic,
            sold=sold_initial,
            email=email_curat,
            telefon=telefon_curat,
        )

        self.utilizatori[username_curat] = utilizator_nou
        self._salveaza_utilizatori()
        return utilizator_nou

    def listeaza_utilizatori(self) -> List[UtilizatorBancar]:
        self.utilizatori = self._incarca_utilizatori()
        return list(self.utilizatori.values())

    def adauga_beneficiar(
        self, username: str, nume_beneficiar: str, iban: str
    ) -> UtilizatorBancar:
        self.utilizatori = self._incarca_utilizatori()
        username_curat = username.strip().lower()
        nume_curat = nume_beneficiar.strip()
        iban_curat = iban.strip().upper()

        if username_curat not in self.utilizatori:
            raise ValueError("Contul nu a fost găsit.")
        if not nume_curat:
            raise ValueError("Numele beneficiarului este obligatoriu.")
        if len(iban_curat) < 10:
            raise ValueError("IBAN-ul introdus nu este valid.")

        utilizator = self.utilizatori[username_curat]
        if iban_curat == utilizator.iban.upper():
            raise ValueError("Nu poți salva propriul IBAN ca beneficiar.")

        utilizator.beneficiari_salvati[nume_curat] = iban_curat
        self._salveaza_utilizatori()
        return utilizator

    def sterge_beneficiar(
        self, username: str, nume_beneficiar: str
    ) -> UtilizatorBancar:
        self.utilizatori = self._incarca_utilizatori()
        username_curat = username.strip().lower()
        nume_curat = nume_beneficiar.strip()

        if username_curat not in self.utilizatori:
            raise ValueError("Contul nu a fost găsit.")

        utilizator = self.utilizatori[username_curat]
        if nume_curat not in utilizator.beneficiari_salvati:
            raise ValueError("Beneficiarul nu există în agendă.")

        del utilizator.beneficiari_salvati[nume_curat]
        self._salveaza_utilizatori()
        return utilizator