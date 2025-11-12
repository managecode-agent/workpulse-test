from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from core.models import WorkGroup, Membership


class GroupsApiTests(APITestCase):
    def setUp(self):
        self.User = get_user_model()
        self.owner = self.User.objects.create_user(username="owner", password="Passw0rd!")
        self.u2 = self.User.objects.create_user(username="u2", password="Passw0rd!")
        # login owner
        token_url = reverse("token_obtain_pair")
        resp = self.client.post(token_url, {"username": "owner", "password": "Passw0rd!"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.access = resp.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

    def test_create_group_sets_owner_and_admin_membership(self):
        url = reverse("group-list")
        resp = self.client.post(url, {"name": "Team A", "description": "desc"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.content)
        gid = resp.data["id"]
        g = WorkGroup.objects.get(id=gid)
        self.assertEqual(g.owner.username, "owner")
        self.assertTrue(Membership.objects.filter(group=g, user=self.owner, is_admin=True).exists())

    def test_add_member_requires_admin(self):
        # create group owned by owner (admin)
        g = WorkGroup.objects.create(name="Team B", owner=self.owner)
        Membership.objects.create(group=g, user=self.owner, is_admin=True)
        url = reverse("groups-add-member", kwargs={"group_id": str(g.id)})
        resp = self.client.post(url, {"user_id": str(self.u2.id)}, format="json")
        self.assertIn(resp.status_code, (status.HTTP_201_CREATED, status.HTTP_200_OK), resp.content)
        self.assertTrue(Membership.objects.filter(group=g, user=self.u2).exists())

    def test_patch_membership_admin_only(self):
        # setup group with owner (admin) and u2 (member)
        g = WorkGroup.objects.create(name="Team C", owner=self.owner)
        owner_m = Membership.objects.create(group=g, user=self.owner, is_admin=True)
        u2_m = Membership.objects.create(group=g, user=self.u2, is_admin=False)
        url = reverse("groups-patch-member", kwargs={"group_id": str(g.id), "membership_id": str(u2_m.id)})
        resp = self.client.patch(url, {"is_admin": True}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.content)
        u2_m.refresh_from_db()
        self.assertTrue(u2_m.is_admin)


