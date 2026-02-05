from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from shop.models import (
    Produit, CategorieProduit, CategorieEtablissement, Etablissement, Favorite
)
from cities_light.models import Country, City
from django.core.files.uploadedfile import SimpleUploadedFile


class ShopViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser', password='password'
        )

        # Setup data
        self.country = Country.objects.create(name='Test Country')
        self.city = City.objects.create(name='Test City', country=self.country)
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Resto", description="Desc"
        )
        self.cat_prod = CategorieProduit.objects.create(
            nom="Plat", description="Desc", categorie=self.cat_etab
        )

        image = SimpleUploadedFile(
            "test_logo.jpg", b"file_content", content_type="image/jpeg"
        )

        self.etab = Etablissement.objects.create(
            user=User.objects.create_user(username='vendeur', email='v@v.com'),
            nom="Chez Vendeur",
            description="Desc",
            categorie=self.cat_etab,
            ville=self.city,
            adresse="Rue 1",
            pays="Pays",
            contact_1="0101",
            email="v@v.com",
            logo=image,
            couverture=image
        )
        self.produit = Produit.objects.create(
            nom="Produit Test",
            description="Super produit",
            prix=1000,
            categorie=self.cat_prod,
            etablissement=self.etab,
            image=image
        )

    def test_shop_view(self):
        response = self.client.get(reverse('shop'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shop.html')
        self.assertContains(response, "Produit Test")

    def test_product_detail_view(self):
        response = self.client.get(
            reverse('product_detail', args=[self.produit.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'product-details.html')
        self.assertContains(response, "Produit Test")

    def test_cart_view(self):
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cart.html')

    def test_checkout_view_not_logged_in(self):
        response = self.client.get(reverse('checkout'))
        # Should redirect to login
        self.assertNotEqual(response.status_code, 200)
        self.assertEqual(response.status_code, 302)

    def test_checkout_view_logged_in(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('checkout'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'checkout.html')

    def test_toggle_favorite_not_logged_in(self):
        response = self.client.get(
            reverse('toggle_favorite', args=[self.produit.id])
        )
        self.assertEqual(response.status_code, 302)  # Redirects to login

    def test_toggle_favorite_logged_in(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(
            reverse('toggle_favorite', args=[self.produit.id])
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Favorite.objects.filter(
                user=self.user, produit=self.produit
            ).exists()
        )

        # Toggle again to remove
        response = self.client.get(
            reverse('toggle_favorite', args=[self.produit.id])
        )
        self.assertFalse(
            Favorite.objects.filter(
                user=self.user, produit=self.produit
            ).exists()
        )

    def test_paiement_success_no_auth(self):
        response = self.client.get(reverse('paiement_success'))
        self.assertEqual(response.status_code, 302)  # Redirects to index

    def test_paiement_success_auth(self):
        self.client.login(username='testuser', password='password')
        from customer.models import Customer
        if not hasattr(self.user, 'customer'):
            Customer.objects.create(
                user=self.user, adresse="Add", contact_1="01", ville=self.city
            )

        response = self.client.get(reverse('paiement_success'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'paiement.html')

    def test_dashboard_access(self):
        # User needs to be logged in AND have an establishment
        self.client.login(username='vendeur', password='password')
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()

        self.client.login(username='vendeur', password='password')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_ajout_article_get(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        response = self.client.get(reverse('ajout-article'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'ajout-article.html')

    def test_ajout_article_post(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        from django.core.files.uploadedfile import SimpleUploadedFile
        image = SimpleUploadedFile(
            "test_image.jpg", b"file_content", content_type="image/jpeg"
        )

        data = {
            'nom': 'New Product',
            'description': 'Desc',
            'prix': '500',
            'quantite': '10',
            'categorie': self.cat_prod.id,
            'image': image
        }
        response = self.client.post(reverse('ajout-article'), data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Produit.objects.filter(nom='New Product').exists())

    def test_article_detail_dashboard(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        response = self.client.get(reverse('article-detail'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'article-detail.html')
        self.assertContains(response, "Produit Test")

    def test_modifier_article(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        data = {
            'nom': 'Produit Test Modified',
            'description': 'Desc Modified',
            'prix': '1500',
            'quantite': '20',
            'categorie': self.cat_prod.id
        }
        response = self.client.post(
            reverse('modifier', args=[self.produit.id]), data
        )
        self.assertEqual(response.status_code, 302)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.nom, 'Produit Test Modified')
        self.assertEqual(self.produit.prix, 1500)

    def test_supprimer_article(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        response = self.client.post(
            reverse('supprimer-article', args=[self.produit.id])
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Produit.objects.filter(id=self.produit.id).exists())

    def test_commande_recu(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        response = self.client.get(reverse('commande-reçu'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'commande-reçu.html')

    def test_etablissement_parametre(self):
        u = User.objects.get(username='vendeur')
        u.set_password('password')
        u.save()
        self.client.login(username='vendeur', password='password')

        response = self.client.get(reverse('etablissement-parametre'))
        self.assertEqual(response.status_code, 200)

        data = {
            'nom': 'Chez Vendeur Updated',
            'nom_responsable': 'Responsable',
            'prenoms_responsable': 'Prenom',
            'contact': '0202',
            'ville': self.city.id,
            'adresse': 'Rue 2',
            'email': 'v_updated@v.com'
        }
        response = self.client.post(reverse('etablissement-parametre'), data)
        self.assertEqual(response.status_code, 302)
        self.etab.refresh_from_db()
        self.assertEqual(self.etab.nom, 'Chez Vendeur Updated')
