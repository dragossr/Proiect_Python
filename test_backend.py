import csv
import os
import tempfile
import unittest
from administrator_utilizatori import AdminUtilizator
from autentificare import Autentificare
from operatiuni_bancare import OperatiuniBancare
from rapoarte import RapoarteBancare


class TestBackendBancar(unittest.TestCase):
    def setUp(self):
        self.director_temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.director_temp.cleanup)
        self.fisier_test = os.path.join(self.director_temp.name, "test_date.json")
        self.admin = AdminUtilizator(self.fisier_test)
        self.auth = Autentificare(self.fisier_test)
        self.operatiuni = OperatiuniBancare(self.fisier_test)
        self.rapoarte = RapoarteBancare(self.fisier_test)

    def test_signup_si_persistenta(self):
        u1 = self.admin.sign_up("Ion Popescu", "IonP", "parola123", 250.5)
        u2 = self.admin.sign_up("Maria Ionescu", "maria", "secret1", 0.0)

        self.assertEqual(u1.username, "ionp")
        self.assertEqual(u1.sold, 250.5)
        self.assertTrue(u1.iban.startswith("RO"))
        self.assertNotEqual(u1.iban, u2.iban)

        admin_nou = AdminUtilizator(self.fisier_test)
        self.assertEqual(len(admin_nou.listeaza_utilizatori()), 2)

    def test_signup_date_invalide(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 100.0)

        with self.assertRaises(ValueError):
            self.admin.sign_up("", "user2", "parola123", 0.0)

        with self.assertRaises(ValueError):
            self.admin.sign_up("Ana", "", "parola123", 0.0)

        with self.assertRaises(ValueError):
            self.admin.sign_up("Ana", "ana", "123", 0.0)

        with self.assertRaises(ValueError):
            self.admin.sign_up("Ana", "ana", "parola123", -50.0)

        with self.assertRaises(ValueError):
            self.admin.sign_up("Alt Ion", "ION", "parola123", 0.0)

    def test_autentificare_login_logout_si_reincarcare(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 100.0)

        with self.assertRaises(ValueError):
            self.auth.login("ion", "gresita")

        with self.assertRaises(ValueError):
            self.auth.login("inexistent", "parola123")

        utilizator = self.auth.login("ION", "parola123")
        self.assertTrue(self.auth.este_autentificat())
        self.assertEqual(utilizator.username, "ion")

        self.operatiuni.depunere("ion", 50.0)
        actualizat = self.auth.reincarca_utilizator_curent()
        self.assertEqual(actualizat.sold, 150.0)

        self.auth.logout()
        self.assertFalse(self.auth.este_autentificat())
        self.assertIsNone(self.auth.obtine_utilizator_curent())

    def test_depunere_valida_si_invalida(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 100.0)

        rezultat = self.operatiuni.depunere("ion", 75.25, "Salariu")
        self.assertEqual(rezultat.sold, 175.25)
        self.assertEqual(len(rezultat.istoric), 1)
        self.assertEqual(rezultat.istoric[0]["tip"], "DEPUNERE")

        with self.assertRaises(ValueError):
            self.operatiuni.depunere("ion", 0)

        with self.assertRaises(ValueError):
            self.operatiuni.depunere("ion", -20)

        with self.assertRaises(ValueError):
            self.operatiuni.depunere("ion", "abc")

    def test_retragere_valida(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 200.0)

        rezultat = self.operatiuni.retragere("ion", 80.5, "ATM")
        self.assertEqual(rezultat.sold, 119.5)
        self.assertEqual(len(rezultat.istoric), 1)
        self.assertEqual(rezultat.istoric[0]["tip"], "RETRAGERE")

    def test_retragere_peste_sold_respinsa_fara_modificari(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 100.0)
        self.operatiuni.depunere("ion", 50.0)

        sold_inainte = self.operatiuni.obtine_sold("ion")
        istoric_inainte = self.operatiuni.obtine_istoric("ion")
        with open(self.fisier_test, "r", encoding="utf-8") as f:
            continut_inainte = f.read()

        with self.assertRaises(ValueError):
            self.operatiuni.retragere("ion", 200.0)

        self.assertEqual(self.operatiuni.obtine_sold("ion"), sold_inainte)
        self.assertEqual(self.operatiuni.obtine_istoric("ion"), istoric_inainte)
        with open(self.fisier_test, "r", encoding="utf-8") as f:
            continut_dupa = f.read()
        self.assertEqual(continut_dupa, continut_inainte)

    def test_transfer_intre_conturi(self):
        u1 = self.admin.sign_up("Ion Popescu", "ion", "parola123", 500.0)
        u2 = self.admin.sign_up("Maria Ionescu", "maria", "parola456", 100.0)

        self.operatiuni.transfer("ion", u2.iban, 150.0, "Chirie")

        self.assertEqual(self.operatiuni.obtine_sold("ion"), 350.0)
        self.assertEqual(self.operatiuni.obtine_sold("maria"), 250.0)
        self.assertEqual(self.operatiuni.obtine_istoric("ion")[-1]["tip"], "TRANSFER_TRIMIS")
        self.assertEqual(self.operatiuni.obtine_istoric("maria")[-1]["tip"], "TRANSFER_PRIMIT")

        with self.assertRaises(ValueError):
            self.operatiuni.transfer("ion", u1.iban, 10.0)

        with self.assertRaises(ValueError):
            self.operatiuni.transfer("ion", "RO00INEXISTENT0000000000", 10.0)

        with self.assertRaises(ValueError):
            self.operatiuni.transfer("ion", u2.iban, 1000.0)

    def test_rapoarte_sumar_filtrare_si_export_csv(self):
        self.admin.sign_up("Ion Popescu", "ion", "parola123", 100.0)
        u2 = self.admin.sign_up("Maria Ionescu", "maria", "parola456", 50.0)

        self.operatiuni.depunere("ion", 200.0)
        self.operatiuni.retragere("ion", 50.0)
        self.operatiuni.transfer("ion", u2.iban, 40.0)

        sumar = self.rapoarte.sumar_cont("ion")
        self.assertEqual(sumar["sold_curent"], 210.0)
        self.assertEqual(sumar["numar_tranzactii"], 3)
        self.assertEqual(sumar["total_depuneri"], 200.0)
        self.assertEqual(sumar["total_retrageri"], 50.0)
        self.assertEqual(sumar["total_transferuri_trimise"], 40.0)
        self.assertEqual(sumar["flux_net"], 110.0)

        doar_depuneri = self.rapoarte.filtreaza_tranzactii("ion", tip="DEPUNERE")
        self.assertEqual(len(doar_depuneri), 1)

        with self.assertRaises(ValueError):
            self.rapoarte.filtreaza_tranzactii("ion", tip="TIP_GRESIT")

        with self.assertRaises(ValueError):
            self.rapoarte.filtreaza_tranzactii("ion", data_start="2026-12-31", data_sfarsit="2026-01-01")

        raport_text = self.rapoarte.genereaza_raport_text("ion")
        self.assertIn("Ion Popescu", raport_text)
        self.assertIn("210.00 RON", raport_text)

        cale_csv = os.path.join(self.director_temp.name, "extras.csv")
        self.rapoarte.exporta_extras_csv("ion", cale_csv)
        self.assertTrue(os.path.exists(cale_csv))

        with open(cale_csv, "r", encoding="utf-8-sig") as f:
            randuri = list(csv.DictReader(f))
        self.assertEqual(len(randuri), 3)


if __name__ == "__main__":
    unittest.main()