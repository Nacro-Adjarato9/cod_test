from django.test import TestCase
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from customer.models import (
    Customer, CodePromotionnel, Panier, Commande, ProduitPanier
)
from shop.models import (
    Produit, CategorieProduit, CategorieEtablissement, Etablissement
)
from cities_light.models import City, Country
from datetime import date, timedelta
from django.utils import timezone


class CustomerModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='password'
        )
        self.country = Country.objects.create(
            name='Cote d\'Ivoire', continent='Africa', phone=225
        )
        self.city = City.objects.create(name='Abidjan', country=self.country)
        self.customer = Customer.objects.create(
            user=self.user,
            adresse="123 Rue Test",
            contact_1="0102030405",
            ville=self.city,
            pays="Cote d'Ivoire"
        )

    def test_customer_creation(self):
        self.assertEqual(str(self.customer), "testuser")
        self.assertEqual(self.customer.user.username, "testuser")
        self.assertEqual(self.customer.contact_1, "0102030405")


class CodePromotionnelModelTest(TestCase):
    def setUp(self):
        self.code_promo = CodePromotionnel.objects.create(
            libelle="Promo Noel",
            etat=True,
            date_fin=date.today() + timedelta(days=30),
            reduction=10.0,
            nombre_u=100,
            code_promo="NOEL2024"
        )

    def test_code_promo_creation(self):
        self.assertEqual(str(self.code_promo), "Promo Noel")
        self.assertEqual(self.code_promo.reduction, 10.0)


class PanierModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='password'
        )
        self.country = Country.objects.create(
            name='Cote d\'Ivoire', continent='Africa', phone=225
        )
        self.city = City.objects.create(name='Abidjan', country=self.country)
        self.customer = Customer.objects.create(
            user=self.user,
            adresse="123 Rue Test",
            contact_1="0102030405",
            ville=self.city
        )
        self.session = Session.objects.create(
            session_key='testsession',
            expire_date=timezone.now() + timedelta(days=1)
        )
        self.panier = Panier.objects.create(
            session_id=self.session,
            customer=self.customer
        )

        # Setup for products
        self.cat_etab = CategorieEtablissement.objects.create(nom="Resto")
        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food", categorie=self.cat_etab
        )
        self.etablissement = Etablissement.objects.create(
            user=User.objects.create_user(
                username='etabuser', password='password'
            ),
            nom="Chez Mario",
            description="Pizzeria",
            categorie=self.cat_etab,
            adresse="Rue 12",
            email="mario@test.com",
            contact_1="01010101",
            ville=self.city
        )
        self.produit = Produit.objects.create(
            nom="Pizza",
            description="Delicieuse",
            prix=5000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )
        self.produit_panier = ProduitPanier.objects.create(
            produit=self.produit,
            panier=self.panier,
            quantite=2
        )

    def test_panier_creation(self):
        self.assertEqual(str(self.panier), "panier")
        self.assertEqual(self.panier.customer, self.customer)

    def test_panier_total(self):
        # 5000 * 2 = 10000
        self.assertEqual(self.panier.total, 10000)

    def test_panier_check_empty(self):
        self.assertTrue(self.panier.check_empty)

    def test_panier_with_coupon(self):
        code_promo = CodePromotionnel.objects.create(
            libelle="Promo Test",
            etat=True,
            date_fin=date.today() + timedelta(days=30),
            reduction=10.0,  # 10%
            nombre_u=100,
            code_promo="TEST10"
        )
        self.panier.coupon = code_promo
        self.panier.save()

        # Total is 10000. 10% is 1000. Final should be 9000.
        self.assertEqual(self.panier.total_with_coupon, 9000)


class CommandeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='password'
        )
        self.country = Country.objects.create(
            name='Cote d\'Ivoire', continent='Africa', phone=225
        )
        self.city = City.objects.create(name='Abidjan', country=self.country)
        self.customer = Customer.objects.create(
            user=self.user,
            adresse="123 Rue Test",
            contact_1="0102030405",
            ville=self.city
        )
        self.commande = Commande.objects.create(
            customer=self.customer,
            prix_total=10000.0,
            status=True
        )

    def test_commande_creation(self):
        self.assertEqual(str(self.commande), "commande")
        self.assertEqual(self.commande.prix_total, 10000.0)
        self.assertTrue(self.commande.check_paiement)
