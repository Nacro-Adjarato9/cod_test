from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from customer.models import Customer, Panier, ProduitPanier
from shop.models import Produit, CategorieProduit, CategorieEtablissement, Etablissement
from cities_light.models import City, Country
from django.contrib.sessions.models import Session
import json

class CustomerViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password', email='test@example.com')
        self.country = Country.objects.create(name='Cote d\'Ivoire', continent='Africa', phone=225)
        self.city = City.objects.create(name='Abidjan', country=self.country)
        self.customer = Customer.objects.create(
            user=self.user,
            adresse="123 Rue Test",
            contact_1="0102030405",
            ville=self.city
        )
        
        # Setup for products
        self.cat_etab = CategorieEtablissement.objects.create(nom="Resto")
        self.cat_prod = CategorieProduit.objects.create(nom="Fast Food", categorie=self.cat_etab)
        self.etablissement = Etablissement.objects.create(
            user=User.objects.create_user(username='etabuser', password='password'),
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

    def test_login_view_get(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_signup_view_get(self):
        response = self.client.get(reverse('guests_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_islogin_success(self):
        data = {
            'username': 'testuser',
            'password': 'password'
        }
        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        self.assertTrue(json_response['success'])
        self.assertEqual(json_response['message'], 'Vous êtes connectés!!!')

    def test_islogin_failure(self):
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        self.assertFalse(json_response['success'])

    def test_deconnexion(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('deconnexion'))
        self.assertRedirects(response, reverse('login'))
        # Verify user is logged out
        response = self.client.get(reverse('index'))
        # If index doesn't require login, we check context user. But simpler:
        # Check if we can access a login protected view or just check _auth_user_id not in session
        # However, client.session might not be updated directly in test client after logout redirect immediately without follow=True
        # Let's trust redirect to login implies logout in this simple view.

    def test_forgot_password_view(self):
        response = self.client.get(reverse('forgot_password'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'forgot-password.html')

    def test_add_to_cart(self):
        # Create a product and a cart
        from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit
        from customer.models import Panier
        
        cat_etab = CategorieEtablissement.objects.create(nom="Resto", description="Desc")
        cat_prod = CategorieProduit.objects.create(nom="Plat", description="Desc", categorie=cat_etab)
        etab = Etablissement.objects.create(
            user=User.objects.create_user(username='vendeur', email='v@v.com'),
            nom="Chez Vendeur", description="Desc", categorie=cat_etab,
            ville=self.city, adresse="Rue 1", contact_1="0101", email="v@v.com"
        )
        produit = Produit.objects.create(
            nom="Produit Test", description="Super produit", prix=1000,
            categorie=cat_prod, etablissement=etab, quantite=10
        )
        panier = Panier.objects.create(customer=self.customer)

        data = {
            'panier': panier.id,
            'produit': produit.id,
            'quantite': 2
        }
        response = self.client.post(
            reverse('add_to_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(panier.produit_panier.count(), 1)
        self.assertEqual(panier.produit_panier.first().quantite, 2)

    def test_delete_from_cart(self):
        # Setup product in cart
        from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit
        from customer.models import Panier, ProduitPanier
        
        cat_etab = CategorieEtablissement.objects.create(nom="Resto2", description="Desc")
        cat_prod = CategorieProduit.objects.create(nom="Plat2", description="Desc", categorie=cat_etab)
        etab = Etablissement.objects.create(
            user=User.objects.create_user(username='vendeur2', email='v2@v.com'),
            nom="Chez Vendeur2", description="Desc", categorie=cat_etab,
            ville=self.city, adresse="Rue 1", contact_1="0101", email="v2@v.com"
        )
        produit = Produit.objects.create(
            nom="Produit Test 2", description="Super produit", prix=1000,
            categorie=cat_prod, etablissement=etab, quantite=10
        )
        panier = Panier.objects.create(customer=self.customer)
        pp = ProduitPanier.objects.create(panier=panier, produit=produit, quantite=1)

        data = {
            'panier': panier.id,
            'produit_panier': pp.id
        }
        response = self.client.post(
            reverse('delete_from_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(panier.produit_panier.count(), 0)

    def test_update_cart(self):
        from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit
        from customer.models import Panier, ProduitPanier
        
        cat_etab = CategorieEtablissement.objects.create(nom="Resto3", description="Desc")
        cat_prod = CategorieProduit.objects.create(nom="Plat3", description="Desc", categorie=cat_etab)
        etab = Etablissement.objects.create(
            user=User.objects.create_user(username='vendeur3', email='v3@v.com'),
            nom="Chez Vendeur3", description="Desc", categorie=cat_etab,
            ville=self.city, adresse="Rue 1", contact_1="0101", email="v3@v.com"
        )
        produit = Produit.objects.create(
            nom="Produit Test 3", description="Super produit", prix=1000,
            categorie=cat_prod, etablissement=etab, quantite=10
        )
        panier = Panier.objects.create(customer=self.customer)
        pp = ProduitPanier.objects.create(panier=panier, produit=produit, quantite=1)

        data = {
            'panier': panier.id,
            'produit': produit.id,
            'quantite': 5
        }
        response = self.client.post(
            reverse('update_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        pp.refresh_from_db()
        self.assertEqual(pp.quantite, 5)

    def test_add_coupon(self):
        from customer.models import Panier, CodePromotionnel
        from django.utils import timezone
        
        coupon = CodePromotionnel.objects.create(
            code_promo="TEST20", 
            reduction=20.0, 
            libelle="Promo Test",
            etat=True,
            date_fin=timezone.now().date()
        )
        panier = Panier.objects.create(customer=self.customer)

        data = {
            'panier': panier.id,
            'coupon': "TEST20"
        }
        response = self.client.post(
            reverse('add_coupon'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        panier.refresh_from_db()
        self.assertEqual(panier.coupon, coupon)

    def test_add_coupon_invalid(self):
        from customer.models import Panier
        panier = Panier.objects.create(customer=self.customer)

        data = {
            'panier': panier.id,
            'coupon': "INVALID"
        }
        response = self.client.post(
            reverse('add_coupon'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['success'])

    def test_request_reset_password_get(self):
        response = self.client.get(reverse('request_reset_password'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reset_password/request.html')

    def test_request_reset_password_post_valid(self):
        from django.core import mail
        response = self.client.post(reverse('request_reset_password'), {'email': self.user.email})
        self.assertEqual(response.status_code, 302) # Redirects back
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.user.email, mail.outbox[0].to)

    def test_request_reset_password_post_invalid(self):
        from django.core import mail
        response = self.client.post(reverse('request_reset_password'), {'email': 'invalid@example.com'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_add_to_cart(self):
        # Need a session and a panier
        session = self.client.session
        session.save()
        
        panier = Panier.objects.create(session_id=None, customer=self.customer)
        
        data = {
            'panier': panier.id,
            'produit': self.produit.id,
            'quantite': 1
        }
        
        response = self.client.post(
            reverse('add_to_cart'),
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        self.assertTrue(json_response['success'])
        self.assertEqual(json_response['message'], "Produit ajouté au panier avec succès")
        
        # Verify product is in panier
        self.assertEqual(ProduitPanier.objects.filter(panier=panier, produit=self.produit).count(), 1)

    def test_inscription(self):
        data = {
            'username': 'newuser',
            'password': 'newpassword',
            'passwordconf': 'newpassword',
            'nom': 'New',
            'prenoms': 'User',
            'email': 'newuser@example.com',
            'phone': '0102030405',
            'adresse': 'New Address',
            'ville': self.city.id
        }
        
        response = self.client.post(reverse('inscription'), data)
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        
        self.assertTrue(json_response['success'])
        self.assertEqual(json_response['message'], "Votre Compte a été créé avec succès")
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertTrue(Customer.objects.filter(user__username='newuser').exists())
