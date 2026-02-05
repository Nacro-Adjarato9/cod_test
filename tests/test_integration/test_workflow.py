from django.test import TestCase, Client
from django.contrib.auth.models import User
from customer.models import (
    Customer, Panier, ProduitPanier, Commande, CodePromotionnel
)
from shop.models import Produit, CategorieProduit, Etablissement
from django.urls import reverse
import json
from cities_light.models import City


class WorkflowIntegrationTest(TestCase):
    """Tests d'intégration pour les workflows complets"""

    def setUp(self):
        self.client = Client()

        # Créer une ville
        from cities_light.models import Country
        country = Country.objects.create(name='Test Country')
        self.city = City.objects.create(name='Test City', country=country)

        # Créer un produit
        from shop.models import CategorieEtablissement
        from django.contrib.auth.models import User
        user = User.objects.create_user(
            username='testuser2',
            email='test2@example.com',
            password='testpass'
        )
        categorie_etab = CategorieEtablissement.objects.create(
            nom='Test Cat Etab', description='Test'
        )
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

    def test_complete_user_registration_and_login_workflow(self):
        """Test workflow complet : inscription -> connexion"""

        # Étape 1: Inscription
        signup_data = {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': 'workflowuser',
            'email': 'workflow@example.com',
            'phone': '123456789',
            'ville': str(self.city.id),
            'adresse': '123 Workflow Street',
            'password': 'workflowpass123',
            'passwordconf': 'workflowpass123'
        }

        response = self.client.post(reverse('inscription'), signup_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

        # Vérifier que l'utilisateur et le client ont été créés
        user = User.objects.get(username='workflowuser')
        customer = Customer.objects.get(user=user)
        self.assertEqual(customer.contact_1, '123456789')

        # Étape 2: Connexion
        login_data = {
            'username': 'workflowuser',
            'password': 'workflowpass123'
        }

        response = self.client.post(
            reverse('post'),
            data=json.dumps(login_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

    def test_cart_management_workflow(self):
        """Test workflow complet de gestion du panier"""

        # Créer un utilisateur et se connecter
        user = User.objects.create_user(
            username='cartuser',
            email='cart@example.com',
            password='cartpass123'
        )
        customer = Customer.objects.create(
            user=user,
            adresse='123 Cart Street',
            contact_1='123456789'
        )
        panier = Panier.objects.create(customer=customer)

        self.client.login(username='cartuser', password='cartpass123')

        # Étape 1: Ajouter un produit au panier
        add_data = {
            'panier': panier.id,
            'produit': self.produit.id,
            'quantite': 2
        }

        response = self.client.post(
            reverse('add_to_cart'),
            data=json.dumps(add_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

        # Vérifier que le produit est dans le panier
        produit_panier = ProduitPanier.objects.get(
            panier=panier, produit=self.produit
        )
        self.assertEqual(produit_panier.quantite, 2)

        # Étape 2: Mettre à jour la quantité
        update_data = {
            'panier': panier.id,
            'produit': self.produit.id,
            'quantite': 3
        }

        response = self.client.post(
            reverse('update_cart'),
            data=json.dumps(update_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

        # Vérifier la quantité mise à jour
        produit_panier.refresh_from_db()
        self.assertEqual(produit_panier.quantite, 3)

        # Étape 3: Supprimer le produit du panier
        delete_data = {
            'panier': panier.id,
            'produit_panier': produit_panier.id
        }

        response = self.client.post(
            reverse('delete_from_cart'),
            data=json.dumps(delete_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

        # Vérifier que le produit a été supprimé
        with self.assertRaises(ProduitPanier.DoesNotExist):
            ProduitPanier.objects.get(id=produit_panier.id)

    def test_coupon_workflow(self):
        """Test workflow d'application d'un coupon"""

        # Créer un utilisateur et un panier
        user = User.objects.create_user(
            username='couponuser',
            email='coupon@example.com',
            password='couponpass123'
        )
        customer = Customer.objects.create(
            user=user,
            adresse='123 Coupon Street',
            contact_1='123456789'
        )
        panier = Panier.objects.create(customer=customer)

        # Créer un coupon
        coupon = CodePromotionnel.objects.create(
            libelle='Test Coupon',
            etat=True,
            date_fin=panier.date_add.date(),
            reduction=10.0,  # 10%
            code_promo='TEST10'
        )

        # Ajouter un produit au panier
        ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=2
        )

        self.client.login(username='couponuser', password='couponpass123')

        # Appliquer le coupon
        coupon_data = {
            'panier': panier.id,
            'coupon': 'TEST10'
        }

        response = self.client.post(
            reverse('add_coupon'),
            data=json.dumps(coupon_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

        # Vérifier que le coupon a été appliqué
        panier.refresh_from_db()
        self.assertEqual(panier.coupon, coupon)

        # Vérifier le total avec réduction
        expected_total = 100.0  # 50 * 2
        expected_with_coupon = 90.0  # 100 - 10%
        self.assertEqual(panier.total, expected_total)
        self.assertEqual(panier.total_with_coupon, expected_with_coupon)

    def test_order_creation_workflow(self):
        """Test workflow de création de commande"""

        # Créer un utilisateur avec un panier
        user = User.objects.create_user(
            username='orderuser',
            email='order@example.com',
            password='orderpass123'
        )
        customer = Customer.objects.create(
            user=user,
            adresse='123 Order Street',
            contact_1='123456789'
        )
        panier = Panier.objects.create(customer=customer)

        # Ajouter des produits au panier
        ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=1
        )

        # Créer une commande
        commande = Commande.objects.create(
            customer=customer,
            prix_total=panier.total
        )

        # Vérifier que la commande a été créée
        self.assertEqual(commande.customer, customer)
        self.assertEqual(commande.prix_total, 50.0)
        self.assertTrue(commande.check_paiement)
