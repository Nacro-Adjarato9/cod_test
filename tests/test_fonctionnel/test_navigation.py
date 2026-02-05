from django.test import TestCase, Client
from django.contrib.auth.models import User
from customer.models import Customer
from django.urls import reverse


class NavigationTest(TestCase):
    """Tests fonctionnels pour la navigation utilisateur"""

    def setUp(self):
        self.client = Client()

        # Créer un utilisateur authentifié
        self.user = User.objects.create_user(
            username='navuser',
            email='nav@example.com',
            password='navpass123'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Nav Street',
            contact_1='123456789'
        )

    def test_login_page_access_unauthenticated(self):
        """Test accès à la page de connexion sans authentification"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_signup_page_access_unauthenticated(self):
        """Test accès à la page d'inscription sans authentification"""
        response = self.client.get(reverse('guests_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_forgot_password_page_access_unauthenticated(self):
        """Test accès à la page mot de passe oublié sans authentification"""
        response = self.client.get(reverse('forgot_password'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'forgot-password.html')

    def test_authenticated_user_redirect_from_login(self):
        """Test redirection depuis login pour utilisateur déjà connecté"""
        self.client.login(username='navuser', password='navpass123')
        response = self.client.get(reverse('login'))
        # Devrait rediriger vers 'index' selon la vue
        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_redirect_from_signup(self):
        """Test redirection depuis signup pour utilisateur déjà connecté"""
        self.client.login(username='navuser', password='navpass123')
        response = self.client.get(reverse('guests_signup'))
        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_redirect_from_forgot_password(self):
        """Test redirection depuis forgot password pour utilisateur déjà connecté"""
        self.client.login(username='navuser', password='navpass123')
        response = self.client.get(reverse('forgot_password'))
        self.assertEqual(response.status_code, 302)

    def test_logout_functionality(self):
        """Test fonctionnalité de déconnexion"""
        self.client.login(username='navuser', password='navpass123')

        # Vérifier que l'utilisateur est connecté
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 302)  # Redirection car connecté

        # Se déconnecter
        response = self.client.get(reverse('deconnexion'))
        self.assertEqual(response.status_code, 302)  # Redirection après déconnexion

        # Vérifier que l'utilisateur n'est plus connecté
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)  # Plus de redirection
