from django.test import TestCase, Client
from django.urls import reverse
from website.models import About, WhyChooseUs, SiteInfo
from django.core.files.uploadedfile import SimpleUploadedFile


class WebsiteViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        image = SimpleUploadedFile(
            "test_image.jpg", b"file_content", content_type="image/jpeg"
        )

        About.objects.create(
            titre="A propos", description="Desc", status=True, image=image
        )
        WhyChooseUs.objects.create(
            titre="Why", description="Because", status=True
        )

        SiteInfo.objects.create(
            titre="Site",
            slogan="Slogan",
            description="Desc",
            contact_1="01",
            email="e@e.com",
            status=True,
            arriere_plan_appreciation=image,
            image_session_pourquoi_nous_choisir=image,
            image_page_contact=image,
            couverture_page_about=image,
            logo=image,
            icon=image
        )

    def test_index_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')
        self.assertContains(response, "A propos")

    def test_about_view(self):
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'about-us.html')
        self.assertContains(response, "Why")
