from django.test import TestCase
from django.contrib.auth.models import User
from customer.models import (
    Customer, PasswordResetToken, CodePromotionnel, Panier, Commande,
    ProduitPanier
)
from shop.models import Produit
from cities_light.models import City
from django.utils.timezone import now, timedelta


class CustomerModelTest(TestCase):
    """Tests unitaires pour le modèle Customer"""

    def setUp(self):
        from cities_light.models import Country
        self.user = User.objects.create_user(
            username='testuser', email='test@example.com'
        )
        country = Country.objects.create(name='Test Country')
        self.city = City.objects.create(name='Test City', country=country)

    def test_customer_creation(self):
        customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789',
            ville=self.city,
            pays='Test Country'
        )
        self.assertEqual(customer.user.username, 'testuser')
        self.assertEqual(str(customer), 'testuser')

    def test_customer_str(self):
        customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789'
        )
        self.assertEqual(str(customer), 'testuser')


class PasswordResetTokenModelTest(TestCase):
    """Tests unitaires pour le modèle PasswordResetToken"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', email='test@example.com'
        )

    def test_token_creation(self):
        token = PasswordResetToken.objects.create(
            user=self.user,
            token='testtoken123'
        )
        self.assertEqual(token.user.username, 'testuser')
        self.assertTrue(token.is_valid())

    def test_token_validity(self):
        # Test token valide
        token = PasswordResetToken.objects.create(
            user=self.user,
            token='testtoken123'
        )
        self.assertTrue(token.is_valid())

        # Test token expiré
        token.created_at = now() - timedelta(hours=2)
        token.save()
        self.assertFalse(token.is_valid())

    def test_token_str(self):
        token = PasswordResetToken.objects.create(
            user=self.user,
            token='testtoken123'
        )
        self.assertEqual(str(token), f"Token for {self.user.username}")


class CodePromotionnelModelTest(TestCase):
    """Tests unitaires pour le modèle CodePromotionnel"""

    def test_code_creation(self):
        code = CodePromotionnel.objects.create(
            libelle='Test Promo',
            etat=True,
            date_fin=now().date() + timedelta(days=30),
            reduction=10.0,
            code_promo='TEST10'
        )
        self.assertEqual(code.libelle, 'Test Promo')
        self.assertEqual(str(code), 'Test Promo')


class PanierModelTest(TestCase):
    """Tests unitaires pour le modèle Panier"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', email='test@example.com'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789'
        )
        self.panier = Panier.objects.create(customer=self.customer)

    def test_panier_creation(self):
        self.assertEqual(str(self.panier), 'panier')

    def test_panier_total_empty(self):
        self.assertEqual(self.panier.total, 0)

    def test_panier_check_empty(self):
        self.assertFalse(self.panier.check_empty)


class CommandeModelTest(TestCase):
    """Tests unitaires pour le modèle Commande"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', email='test@example.com'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789'
        )

    def test_commande_creation(self):
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=100.0
        )
        self.assertEqual(commande.customer.user.username, 'testuser')
        self.assertEqual(str(commande), 'commande')
        self.assertTrue(commande.check_paiement)


class ProduitPanierModelTest(TestCase):
    """Tests unitaires pour le modèle ProduitPanier"""

    def setUp(self):
        # Créer un produit factice pour les tests
        from shop.models import (
            CategorieProduit, Etablissement, CategorieEtablissement
        )
        from django.contrib.auth.models import User
        from cities_light.models import Country

        # Créer les objets requis
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass'
        )
        categorie_etab = CategorieEtablissement.objects.create(
            nom='Test Cat Etab', description='Test'
        )
        country = Country.objects.create(name='Test Country')
        City.objects.create(name='Test City', country=country)

        categorie = CategorieProduit.objects.create(
            nom='Test Category', categorie=categorie_etab
        )
        etablissement = Etablissement.objects.create(
            user=user,
            nom='Test Etab',
            description='Test description',
            logo='test.jpg',
            couverture='test.jpg',
            categorie=categorie_etab,
            adresse='Test Address',
            pays='Test Country',
            contact_1='123456789',
            email='test@example.com'
        )
        self.produit = Produit.objects.create(
            nom='Test Product',
            prix=50.0,
            categorie=categorie,
            etablissement=etablissement,
            quantite=10
        )

        # Réutiliser l'utilisateur créé plus haut
        self.user = user
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789'
        )
        self.panier = Panier.objects.create(customer=self.customer)

    def test_produit_panier_total_normal(self):
        produit_panier = ProduitPanier.objects.create(
            produit=self.produit,
            panier=self.panier,
            quantite=2
        )
        self.assertEqual(produit_panier.total, 100.0)  # 50 * 2

    def test_produit_panier_total_promotion(self):
        # Simuler un produit en promotion
        from django.utils.timezone import now
        from datetime import timedelta
        self.produit.prix_promotionnel = 40.0
        self.produit.date_debut_promo = now().date()
        self.produit.date_fin_promo = now().date() + timedelta(days=1)
        self.produit.save()

        produit_panier = ProduitPanier.objects.create(
            produit=self.produit,
            panier=self.panier,
            quantite=2
        )
        self.assertEqual(produit_panier.total, 80.0)  # 40 * 2
