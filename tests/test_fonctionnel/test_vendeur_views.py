from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from shop.models import (
    Etablissement, CategorieEtablissement, CategorieProduit, Produit
)
from cities_light.models import Country, City
from django.core.files.uploadedfile import SimpleUploadedFile


class VendeurViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

        # 1. Setup Dependencies
        self.country = Country.objects.create(name='TestCountry', slug='testcountry')
        self.city = City.objects.create(name='TestCity', country=self.country, slug='testcity')
        
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Resto", description="Desc"
        )
        self.cat_prod = CategorieProduit.objects.create(
            nom="Plat", description="Desc", categorie=self.cat_etab
        )

        image = SimpleUploadedFile(
            "test_logo.jpg", b"file_content", content_type="image/jpeg"
        )

        # 2. Setup Seller User (Vendeur)
        self.seller_user = User.objects.create_user(
            username='seller', email='seller@test.com', password='password'
        )
        self.etab = Etablissement.objects.create(
            user=self.seller_user,
            nom="Chez Seller",
            description="Desc",
            categorie=self.cat_etab,
            ville=self.city,
            adresse="Rue Seller",
            pays="Pays",
            contact_1="01010101",
            email="seller@test.com",
            logo=image,
            couverture=image
        )

        # 3. Setup Normal User (Customer)
        self.normal_user = User.objects.create_user(
            username='customer', email='cust@test.com', password='password'
        )

        # 4. Setup Product
        self.produit = Produit.objects.create(
            nom="Pizza Test",
            description="Yummy",
            prix=5000,
            quantite=10,
            categorie=self.cat_prod,
            etablissement=self.etab,
            image=image
        )

    def test_dashboard_access_seller(self):
        """Test that a seller can access their dashboard."""
        self.client.login(username='seller', password='password')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')
        self.assertContains(response, "Chez Seller")

    def test_dashboard_access_normal_user(self):
        """Test that a normal user (no establishment) gets 404 on dashboard."""
        self.client.login(username='customer', password='password')
        response = self.client.get(reverse('dashboard'))
        # get_object_or_404(Etablissement) raises 404
        self.assertEqual(response.status_code, 404)

    def test_dashboard_access_anonymous(self):
        """Test that anonymous users are redirected to login."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('login')))

    def test_ajout_article_view(self):
        """Test adding a new article."""
        self.client.login(username='seller', password='password')
        
        image = SimpleUploadedFile(
            "new_prod.jpg", b"new_content", content_type="image/jpeg"
        )
        
        data = {
            'nom': 'Nouveau Plat',
            'description': 'Delicieux',
            'prix': '2000',
            'quantite': '50',
            'categorie': self.cat_prod.id,
            'image': image
        }
        
        response = self.client.post(reverse('ajout-article'), data)
        
        # Check redirection after success
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Produit.objects.filter(nom='Nouveau Plat').exists())

    def test_article_detail_view(self):
        """Test listing articles."""
        self.client.login(username='seller', password='password')
        response = self.client.get(reverse('article-detail'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pizza Test")

    def test_modifier_article(self):
        """Test editing an article."""
        self.client.login(username='seller', password='password')
        
        data = {
            'nom': 'Pizza Modifiee',
            'description': 'Updated',
            'prix': '6000',
            'quantite': '5',
            'categorie': self.cat_prod.id,
        }
        
        response = self.client.post(
            reverse('modifier', args=[self.produit.id]), data
        )
        
        self.assertEqual(response.status_code, 302)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.nom, 'Pizza Modifiee')
        self.assertEqual(self.produit.prix, 6000)

    def test_supprimer_article(self):
        """Test deleting an article."""
        self.client.login(username='seller', password='password')
        
        response = self.client.post(
            reverse('supprimer-article', args=[self.produit.id])
        )
        
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Produit.objects.filter(id=self.produit.id).exists())

    def test_etablissement_parametre(self):
        """Test updating establishment settings."""
        self.client.login(username='seller', password='password')
        
        data = {
            'nom': 'Chez Seller Updated',
            'nom_responsable': 'Doe',
            'prenoms_responsable': 'John',
            'contact': '02020202',
            'ville': self.city.id,
            'adresse': 'New Rue',
            'email': 'new@test.com'
        }
        
        response = self.client.post(reverse('etablissement-parametre'), data)
        
        self.assertEqual(response.status_code, 302)
        self.etab.refresh_from_db()
        self.assertEqual(self.etab.nom, 'Chez Seller Updated')
        self.assertEqual(self.etab.contact_1, '02020202')
