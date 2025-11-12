from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status


class AuthCompatTests(APITestCase):
    def setUp(self):
        self.User = get_user_model()
        self.username = "testuser"
        self.password = "Passw0rd!"
        self.email = "test@example.com"
        self.user = self.User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password,
        )

    def test_login_compat_endpoint_returns_tokens(self):
        url = reverse("auth-login-compat")
        response = self.client.post(url, {"username": self.username, "password": self.password}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.content)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_register_endpoint_allows_post(self):
        url = reverse("auth-register")
        payload = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "NewPassw0rd!"
        }
        response = self.client.post(url, payload, format="json")
        self.assertIn(response.status_code, (status.HTTP_201_CREATED, status.HTTP_200_OK), response.content)
        # Ensure user exists
        self.assertTrue(self.User.objects.filter(username="newuser").exists())


