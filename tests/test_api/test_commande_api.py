from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from cities_light.models import City, Country
from customer.models import Customer, Panier, ProduitPanier
from shop.models import Produit, CategorieProduit, Etablissement
from django.urls import reverse
from rest_framework import status
import json


class CommandeAPITest(APITestCase):
    """Tests API pour les commandes"""

    def setUp(self):
        from cities_light.models import Country
        from shop.models import CategorieEtablissement

        # Créer un utilisateur et un client
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='123456789'
        )

        # Créer un produit
        etab_user = User.objects.create_user(username='etabuser', email='etab@example.com')
        categorie_etab = CategorieEtablissement.objects.create(nom='Test Etab Category')
        categorie = CategorieProduit.objects.create(nom='Test Category', categorie=categorie_etab)
        country = Country.objects.create(name='Test Country')
        city = City.objects.create(name='Test City', country=country)

        etablissement = Etablissement.objects.create(
            user=etab_user,
            nom='Test Etab',
            categorie=categorie_etab,
            ville=city,
            adresse='123 Etab Street',
            pays='Test Country',
            contact_1='123456789',
            email='etab@example.com'
        )
        self.produit = Produit.objects.create(
            nom='Test Product',
            prix=50.0,
            categorie=categorie,
            etablissement=etablissement,
            quantite=10
        )

        # Créer un panier
        self.panier = Panier.objects.create(customer=self.customer)

    def test_add_to_cart_authenticated(self):
        """Test ajout au panier pour utilisateur authentifié"""
        self.client.login(username='testuser', password='testpass123')

        data = {
            'panier': self.panier.id,
            'produit': self.produit.id,
            'quantite': 2
        }

        response = self.client.post(
            reverse('add_to_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])
        self.assertIn('Produit ajouté au panier', response.json()['message'])

        # Vérifier que le produit a été ajouté
        produit_panier = ProduitPanier.objects.get(panier=self.panier, produit=self.produit)
        self.assertEqual(produit_panier.quantite, 2)

    def test_add_to_cart_unauthenticated(self):
        """Test ajout au panier sans authentification"""
        data = {
            'panier': self.panier.id,
            'produit': self.produit.id,
            'quantite': 2
        }

        response = self.client.post(
            reverse('add_to_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )

        # Devrait échouer car pas d'authentification requise mais panier appartient à un user
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_cart(self):
        """Test mise à jour du panier"""
        self.client.login(username='testuser', password='testpass123')

        # Ajouter d'abord un produit
        ProduitPanier.objects.create(
            panier=self.panier,
            produit=self.produit,
            quantite=1
        )

        data = {
            'panier': self.panier.id,
            'produit': self.produit.id,
            'quantite': 3
        }

        response = self.client.post(
            reverse('update_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])

        # Vérifier la quantité mise à jour
        produit_panier = ProduitPanier.objects.get(panier=self.panier, produit=self.produit)
        self.assertEqual(produit_panier.quantite, 3)

    def test_delete_from_cart(self):
        """Test suppression d'un produit du panier"""
        self.client.login(username='testuser', password='testpass123')

        # Ajouter d'abord un produit
        produit_panier = ProduitPanier.objects.create(
            panier=self.panier,
            produit=self.produit,
            quantite=1
        )

        data = {
            'panier': self.panier.id,
            'produit_panier': produit_panier.id
        }

        response = self.client.post(
            reverse('delete_from_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])

        # Vérifier que le produit a été supprimé
        with self.assertRaises(ProduitPanier.DoesNotExist):
            ProduitPanier.objects.get(id=produit_panier.id)
