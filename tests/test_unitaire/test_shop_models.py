from django.test import TestCase
from django.contrib.auth.models import User
from shop.models import (
    CategorieEtablissement, CategorieProduit, Etablissement, Produit, Favorite
)
from cities_light.models import Country, City
from datetime import timedelta
import datetime


class ShopModelsTest(TestCase):
    def setUp(self):
        # Setup basic data
        self.user = User.objects.create_user(
            username='shopowner', email='owner@example.com', password='password'
        )

        # Create Country and City
        self.country = Country.objects.create(name='Cote d Ivoire')
        self.city = City.objects.create(name='Abidjan', country=self.country)

        # Create Categories
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Best food"
        )
        self.cat_prod = CategorieProduit.objects.create(
            nom="Pizza",
            description="Italian Pizza",
            categorie=self.cat_etab
        )

        # Create Etablissement
        self.etablissement = Etablissement.objects.create(
            user=self.user,
            nom="Chez Mario",
            description="Pizzeria",
            categorie=self.cat_etab,
            ville=self.city,
            adresse="Cocody",
            pays="Cote d Ivoire",
            contact_1="0102030405",
            email="mario@example.com"
        )

    def test_categorie_etablissement(self):
        self.assertEqual(str(self.cat_etab), "Restaurant")
        self.assertTrue(self.cat_etab.slug)
        self.assertTrue("restaurant" in self.cat_etab.slug)

    def test_categorie_produit(self):
        self.assertEqual(str(self.cat_prod), "Pizza")
        self.assertTrue(self.cat_prod.slug)
        self.assertEqual(self.cat_prod.categorie, self.cat_etab)

    def test_etablissement_creation(self):
        self.assertEqual(str(self.etablissement), "Chez Mario")
        # Test user name splitting logic in save()
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Chez")
        self.assertEqual(self.user.last_name, "Mario")
        self.assertEqual(self.user.email, "mario@example.com")

    def test_produit_creation(self):
        produit = Produit.objects.create(
            nom="Margarita",
            description="Cheese pizza",
            prix=5000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )
        self.assertEqual(str(produit), "Margarita")
        self.assertTrue(produit.slug)
        # Should be set in save()
        self.assertEqual(produit.categorie_etab, self.cat_etab)

    def test_produit_promotion(self):
        produit = Produit.objects.create(
            nom="Promo Pizza",
            description="Promo",
            prix=5000,
            prix_promotionnel=4000,
            categorie=self.cat_prod,
            etablissement=self.etablissement,
            date_debut_promo=datetime.date.today(),
            date_fin_promo=datetime.date.today() + timedelta(days=5)
        )
        self.assertTrue(produit.check_promotion)

        # Test expired promo
        produit.date_fin_promo = datetime.date.today() - timedelta(days=1)
        produit.save()
        self.assertFalse(produit.check_promotion)

    def test_favorite(self):
        customer_user = User.objects.create_user(
            username='customer', password='password'
        )
        produit = Produit.objects.create(
            nom="Fav Pizza",
            description="Fav",
            prix=5000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )
        favorite = Favorite.objects.create(user=customer_user, produit=produit)
        self.assertEqual(str(favorite), "customer - Fav Pizza")

        # Test unique constraint (should fail if we try to add again)
        with self.assertRaises(Exception):
            Favorite.objects.create(user=customer_user, produit=produit)
