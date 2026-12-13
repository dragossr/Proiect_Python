import csv
from datetime import datetime
from typing import Dict, List, Optional
from stocare import incarca_json
from utilizator import UtilizatorBancar


class RapoarteBancare:
    TIPURI_VALIDE = {
        "DEPUNERE",
        "RETRAGERE",
        "TRANSFER_TRIMIS",
        "TRANSFER_PRIMIT",
        "PLATA_FACTURA",
        "ECONOMII_DEPUNERE",
        "ECONOMII_RETRAGERE",
        "DOBANDA",
    }

    def __init__(self, fisier_date: str = "date_bancare.json"):
        self.fisier_date = fisier_date

    def _obtine_utilizator(self, username: str) -> UtilizatorBancar:
        username_curat = username.strip().lower()
        date_brute = incarca_json(self.fisier_date)

        if username_curat not in date_brute:
            raise ValueError("Contul nu a fost găsit.")

        return UtilizatorBancar.from_dict(date_brute[username_curat])

    def _parseaza_data(self, data_str: str) -> datetime:
        try:
            return datetime.strptime(data_str.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("Formatul datei trebuie să fie YYYY-MM-DD.")

    def sumar_cont(self, username: str) -> Dict:
        utilizator = self._obtine_utilizator(username)
        istoric = utilizator.istoric

        total_depuneri = 0.0
        total_retrageri = 0.0
        total_transferuri_trimise = 0.0
        total_transferuri_primite = 0.0
        total_facturi = 0.0
        total_dobanda = 0.0
        cea_mai_mare = None

        for tranzactie in istoric:
            tip = tranzactie.get("tip", "")
            suma = float(tranzactie.get("suma", 0.0))

            if tip == "DEPUNERE":
                total_depuneri += suma
            elif tip == "RETRAGERE":
                total_retrageri += suma
            elif tip == "TRANSFER_TRIMIS":
                total_transferuri_trimise += suma
            elif tip == "TRANSFER_PRIMIT":
                total_transferuri_primite += suma
            elif tip == "PLATA_FACTURA":
                total_facturi += suma
            elif tip == "DOBANDA":
                total_dobanda += suma

            if cea_mai_mare is None or suma > float(cea_mai_mare.get("suma", 0.0)):
                cea_mai_mare = tranzactie

        total_intrari = round(
            total_depuneri + total_transferuri_primite + total_dobanda, 2
        )
        total_iesiri = round(
            total_retrageri + total_transferuri_trimise + total_facturi, 2
        )

        return {
            "nume_complet": utilizator.nume_complet,
            "iban": utilizator.iban,
            "sold_curent": round(utilizator.sold, 2),
            "sold_economii": round(utilizator.sold_economii, 2),
            "limita_zilnica": round(utilizator.limita_zilnica, 2),
            "numar_tranzactii": len(istoric),
            "total_depuneri": round(total_depuneri, 2),
            "total_retrageri": round(total_retrageri, 2),
            "total_transferuri_trimise": round(total_transferuri_trimise, 2),
            "total_transferuri_primite": round(total_transferuri_primite, 2),
            "total_facturi": round(total_facturi, 2),
            "total_dobanda": round(total_dobanda, 2),
            "total_intrari": total_intrari,
            "total_iesiri": total_iesiri,
            "flux_net": round(total_intrari - total_iesiri, 2),
            "cea_mai_mare_tranzactie": cea_mai_mare,
        }

    def filtreaza_tranzactii(
        self,
        username: str,
        tip: Optional[str] = None,
        data_start: Optional[str] = None,
        data_sfarsit: Optional[str] = None,
        cautare: Optional[str] = None,
    ) -> List[Dict]:
        utilizator = self._obtine_utilizator(username)
        rezultat = list(utilizator.istoric)

        if tip is not None and tip.strip():
            tip_curat = tip.strip().upper()
            if tip_curat not in self.TIPURI_VALIDE:
                raise ValueError("Tip de tranzacție invalid.")
            rezultat = [t for t in rezultat if t.get("tip") == tip_curat]

        start_dt = self._parseaza_data(data_start).date() if data_start else None
        sfarsit_dt = (
            self._parseaza_data(data_sfarsit).date() if data_sfarsit else None
        )

        if start_dt and sfarsit_dt and start_dt > sfarsit_dt:
            raise ValueError(
                "Data de început nu poate fi după data de sfârșit."
            )

        if start_dt or sfarsit_dt:
            filtrate = []
            for tranzactie in rezultat:
                data_tr = datetime.strptime(
                    tranzactie["data"], "%Y-%m-%d %H:%M:%S"
                ).date()
                if start_dt and data_tr < start_dt:
                    continue
                if sfarsit_dt and data_tr > sfarsit_dt:
                    continue
                filtrate.append(tranzactie)
            rezultat = filtrate

        if cautare is not None and cautare.strip():
            termen = cautare.strip().lower()
            rezultat = [
                t
                for t in rezultat
                if termen in str(t.get("detalii", "")).lower()
                or termen in str(t.get("tip", "")).lower()
                or termen in str(t.get("suma", "")).lower()
            ]

        return rezultat

    def exporta_extras_csv(self, username: str, cale_csv: str) -> str:
        utilizator = self._obtine_utilizator(username)
        coloane = ["data", "tip", "suma", "detalii", "sold_dupa"]

        with open(cale_csv, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=coloane)
            writer.writeheader()
            for tranzactie in utilizator.istoric:
                writer.writerow({col: tranzactie.get(col, "") for col in coloane})

        return cale_csv

    def genereaza_raport_text(self, username: str) -> str:
        sumar = self.sumar_cont(username)
        linii = [
            f"Raport financiar - {sumar['nume_complet']}",
            f"IBAN: {sumar['iban']}",
            f"Sold curent: {sumar['sold_curent']:.2f} RON",
            f"Sold economii: {sumar['sold_economii']:.2f} RON",
            f"Limită zilnică: {sumar['limita_zilnica']:.2f} RON",
            f"Total tranzacții: {sumar['numar_tranzactii']}",
            f"Total depuneri: {sumar['total_depuneri']:.2f} RON",
            f"Total retrageri: {sumar['total_retrageri']:.2f} RON",
            f"Transferuri primite: {sumar['total_transferuri_primite']:.2f} RON",
            f"Transferuri trimise: {sumar['total_transferuri_trimise']:.2f} RON",
            f"Plăți facturi: {sumar['total_facturi']:.2f} RON",
            f"Dobândă câștigată: {sumar['total_dobanda']:.2f} RON",
            f"Total intrări: {sumar['total_intrari']:.2f} RON",
            f"Total ieșiri: {sumar['total_iesiri']:.2f} RON",
            f"Flux net: {sumar['flux_net']:.2f} RON",
        ]
        return "\n".join(linii)