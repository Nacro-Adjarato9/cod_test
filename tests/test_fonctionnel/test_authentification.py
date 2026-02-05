from django.test import TestCase, Client


class AuthentificationTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_placeholder(self):
        self.assertTrue(True)
