from django.test import SimpleTestCase
from django.urls import reverse


class HomePageTests(SimpleTestCase):
    def test_home_page_renders_in_french_with_a_single_main_heading(self):
        response = self.client.get(reverse("pages:home"))
        content = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<html lang="fr">', html=False)
        self.assertEqual(content.count("<h1"), 1)
        self.assertContains(response, "Six phases, un pilotage continu.")
        self.assertContains(response, "contact@alluromz.com")
        self.assertContains(response, "/contact/")
        self.assertTemplateUsed(response, "pages/home.html")

    def test_header_uses_the_local_alluro_logo_asset(self):
        response = self.client.get(reverse("pages:home"))

        self.assertContains(response, "img/logo-alluro.png")
        self.assertContains(response, 'alt="Alluro Hydraulics Engineering"', html=False)


class ServicesPageTests(SimpleTestCase):
    def test_services_page_lists_six_phases_and_marks_domains_to_confirm(self):
        response = self.client.get(reverse("pages:services"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().count("<h1"), 1)
        self.assertContains(response, "Faisabilité")
        self.assertContains(response, "Conception")
        self.assertContains(response, "Achats")
        self.assertContains(response, "Réalisation")
        self.assertContains(response, "Mise en service")
        self.assertContains(response, "Exploitation")
        self.assertContains(response, "À confirmer")
        self.assertContains(response, "Gestion de projet transversale")
        self.assertTemplateUsed(response, "pages/services.html")


class OsmosisPageTests(SimpleTestCase):
    def test_osmosis_page_explains_the_process_and_both_output_streams(self):
        response = self.client.get(reverse("pages:osmosis"))
        content = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(content.count("<h1"), 1)
        self.assertContains(response, "Eau d’alimentation")
        self.assertContains(response, "Prétraitement")
        self.assertContains(response, "Pompe haute pression")
        self.assertContains(response, "Perméat")
        self.assertContains(response, "Concentrat")
        self.assertContains(response, "SDI")
        self.assertContains(response, "logiciel actuel du fabricant")
        self.assertTemplateUsed(response, "pages/osmosis.html")


class AboutPageTests(SimpleTestCase):
    def test_about_page_uses_only_confirmed_company_information(self):
        response = self.client.get(reverse("pages:about"))
        content = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(content.count("<h1"), 1)
        self.assertContains(
            response,
            "Spécialisation déclarée : dessalement et traitement de l’eau par osmose inverse.",
        )
        self.assertContains(response, "raison sociale officielle")
        self.assertContains(response, "Références et qualifications")
        self.assertContains(response, "À propos</a>")
        self.assertTemplateUsed(response, "pages/about.html")
