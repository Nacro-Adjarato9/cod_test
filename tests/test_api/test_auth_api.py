from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from customer.models import Customer
from django.urls import reverse
from rest_framework import status
import json
from cities_light.models import City


class AuthAPITest(APITestCase):
    """Tests API pour l'authentification"""

    def setUp(self):
        from cities_light.models import Country

        # Créer un utilisateur existant pour les tests
        self.user = User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Existing Street',
            contact_1='123456789'
        )

        # Créer une ville pour les tests
        country = Country.objects.create(name='Test Country')
        self.city = City.objects.create(name='Test City', country=country)

    def test_login_success_username(self):
        """Test connexion réussie avec username"""
        data = {
            'username': 'existinguser',
            'password': 'testpass123'
        }

        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])
        self.assertIn('connectés', response.json()['message'])

    def test_login_success_email(self):
        """Test connexion réussie avec email"""
        data = {
            'username': 'existing@example.com',
            'password': 'testpass123'
        }

        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])

    def test_login_wrong_password(self):
        """Test connexion avec mauvais mot de passe"""
        data = {
            'username': 'existinguser',
            'password': 'wrongpassword'
        }

        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['success'])
        self.assertIn('correcte', response.json()['message'])

    def test_login_nonexistent_user(self):
        """Test connexion avec utilisateur inexistant"""
        data = {
            'username': 'nonexistent',
            'password': 'testpass123'
        }

        response = self.client.post(
            reverse('post'),
            data=json.dumps(data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['success'])

    def test_signup_success(self):
        """Test inscription réussie"""
        data = {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': 'newuser',
            'email': 'newuser@example.com',
            'phone': '987654321',
            'ville': str(self.city.id),
            'adresse': '456 New Street',
            'password': 'newpass123',
            'passwordconf': 'newpass123'
        }

        response = self.client.post(reverse('inscription'), data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['success'])

        # Vérifier que l'utilisateur a été créé
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertEqual(user.first_name, 'Jean')
        self.assertEqual(user.last_name, 'Dupont')

    def test_signup_password_mismatch(self):
        """Test inscription avec mots de passe différents"""
        data = {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': 'newuser2',
            'email': 'newuser2@example.com',
            'phone': '987654321',
            'ville': str(self.city.id),
            'adresse': '456 New Street',
            'password': 'newpass123',
            'passwordconf': 'differentpass'
        }

        response = self.client.post(reverse('inscription'), data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['success'])
        self.assertIn('incorrect', response.json()['message'])

    def test_signup_invalid_email(self):
        """Test inscription avec email invalide"""
        data = {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': 'newuser3',
            'email': 'invalid-email',
            'phone': '987654321',
            'ville': str(self.city.id),
            'adresse': '456 New Street',
            'password': 'newpass123',
            'passwordconf': 'newpass123'
        }

        response = self.client.post(reverse('inscription'), data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['success'])

    def test_signup_duplicate_username(self):
        """Test inscription avec username déjà existant"""
        data = {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': 'existinguser',  # Username déjà existant
            'email': 'newemail@example.com',
            'phone': '987654321',
            'ville': str(self.city.id),
            'adresse': '456 New Street',
            'password': 'newpass123',
            'passwordconf': 'newpass123'
        }

        response = self.client.post(reverse('inscription'), data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['success'])
        self.assertIn('existe déjà', response.json()['message'])
