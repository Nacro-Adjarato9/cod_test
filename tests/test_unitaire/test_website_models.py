from django.test import TestCase
from website.models import (
    SiteInfo, Banniere, Appreciation, About, WhyChooseUs, Galerie, Horaire,
    Partenaire
)


class WebsiteModelsTest(TestCase):
    def test_site_info_str(self):
        info = SiteInfo.objects.create(
            titre="Mon Site",
            slogan="Le meilleur",
            description="Description",
            contact_1="01010101",
            email="info@site.com",
            adresse="Abidjan"
        )
        self.assertEqual(str(info), "Mon Site")

    def test_banniere_str(self):
        ban = Banniere.objects.create(titre="Promo Noel", description="Desc")
        self.assertEqual(str(ban), "Promo Noel")

    def test_appreciation_str(self):
        app = Appreciation.objects.create(
            titre="Super service",
            description="J'aime",
            auteur="Jean",
            role="Client"
        )
        self.assertEqual(str(app), "Super service")

    def test_about_str(self):
        about = About.objects.create(
            titre="A propos",
            sous_titre="Notre histoire",
            description="Bla bla"
        )
        self.assertEqual(str(about), "A propos")

    def test_why_choose_us_str(self):
        item = WhyChooseUs.objects.create(
            titre="Qualite",
            description="Top qualite",
            icon="zmdi-favorite"
        )
        self.assertEqual(str(item), "Qualite")

    def test_galerie_str(self):
        img = Galerie.objects.create(
            titre="Photo 1", description="Belle photo"
        )
        self.assertEqual(str(img), "Photo 1")

    def test_horaire_str(self):
        h = Horaire.objects.create(titre="Lundi", description="8h-18h")
        self.assertEqual(str(h), "Lundi")

    def test_partenaire_str(self):
        p = Partenaire.objects.create(
            nom="Partner 1", description="Bon partenaire"
        )
        self.assertEqual(str(p), "Partner 1")
