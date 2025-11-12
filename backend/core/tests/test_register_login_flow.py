from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status


class RegisterLoginFlowTests(APITestCase):
    def test_register_then_obtain_and_refresh_tokens(self):
        # Register
        reg_url = reverse("auth-register")
        payload = {"username": "flowuser", "email": "flow@ex.com", "password": "Passw0rd!"}
        reg_resp = self.client.post(reg_url, payload, format="json")
        self.assertIn(reg_resp.status_code, (status.HTTP_201_CREATED, status.HTTP_200_OK), reg_resp.content)

        # Obtain pair (login or token endpoint)
        token_url = reverse("token_obtain_pair")
        tok_resp = self.client.post(token_url, {"username": "flowuser", "password": "Passw0rd!"}, format="json")
        self.assertEqual(tok_resp.status_code, status.HTTP_200_OK, tok_resp.content)
        self.assertIn("access", tok_resp.data)
        self.assertIn("refresh", tok_resp.data)

        # Refresh
        refresh_url = reverse("token_refresh")
        ref_resp = self.client.post(refresh_url, {"refresh": tok_resp.data["refresh"]}, format="json")
        self.assertEqual(ref_resp.status_code, status.HTTP_200_OK, ref_resp.content)
        self.assertIn("access", ref_resp.data)


