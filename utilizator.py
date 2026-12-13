import hashlib
from typing import Dict, List, Optional


class UtilizatorBancar:
    def __init__(
        self,
        nume_complet: str,
        username: str,
        parola: str,
        iban: str,
        sold: float = 0.0,
        istoric: Optional[List[Dict]] = None,
        sold_economii: float = 0.0,
        limita_zilnica: float = 5000.0,
        incercari_esuate: int = 0,
        blocat: bool = False,
        beneficiari_salvati: Optional[Dict[str, str]] = None,
        email: str = "",
        telefon: str = "",
    ):
        self.nume_complet = nume_complet.strip()
        self.username = username.strip().lower()
        self.parola = parola
        self.iban = iban
        self.sold = round(float(sold), 2)
        self.istoric = istoric if istoric is not None else []
        self.sold_economii = round(float(sold_economii), 2)
        self.limita_zilnica = round(float(limita_zilnica), 2)
        self.incercari_esuate = int(incercari_esuate)
        self.blocat = bool(blocat)
        self.beneficiari_salvati = (
            dict(beneficiari_salvati) if beneficiari_salvati is not None else {}
        )
        self.email = email.strip().lower()
        self.telefon = self.normalizeaza_telefon(telefon)

    @staticmethod
    def normalizeaza_telefon(telefon: str) -> str:
        curat = telefon.strip()
        for caracter in (" ", "-", ".", "(", ")"):
            curat = curat.replace(caracter, "")
        return curat

    @staticmethod
    def hash_parola(parola: str) -> str:
        return hashlib.sha256(parola.encode("utf-8")).hexdigest()

    def verifica_parola(self, parola_introdusa: str) -> bool:
        return (
            self.parola == self.hash_parola(parola_introdusa)
            or self.parola == parola_introdusa
        )

    def to_dict(self) -> Dict:
        return {
            "nume_complet": self.nume_complet,
            "username": self.username,
            "parola": self.parola,
            "iban": self.iban,
            "sold": self.sold,
            "istoric": self.istoric,
            "sold_economii": self.sold_economii,
            "limita_zilnica": self.limita_zilnica,
            "incercari_esuate": self.incercari_esuate,
            "blocat": self.blocat,
            "beneficiari_salvati": self.beneficiari_salvati,
            "email": self.email,
            "telefon": self.telefon,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "UtilizatorBancar":
        return cls(
            nume_complet=data["nume_complet"],
            username=data["username"],
            parola=data["parola"],
            iban=data["iban"],
            sold=data.get("sold", 0.0),
            istoric=data.get("istoric", []),
            sold_economii=data.get("sold_economii", 0.0),
            limita_zilnica=data.get("limita_zilnica", 5000.0),
            incercari_esuate=data.get("incercari_esuate", 0),
            blocat=data.get("blocat", False),
            beneficiari_salvati=data.get("beneficiari_salvati", {}),
            email=data.get("email", ""),
            telefon=data.get("telefon", ""),
        )