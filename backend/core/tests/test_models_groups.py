from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import WorkGroup, Membership


class GroupModelTests(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.owner = self.User.objects.create_user(username="owner", password="Passw0rd!")
        self.user2 = self.User.objects.create_user(username="user2", password="Passw0rd!")

    def test_membership_unique_constraint(self):
        g = WorkGroup.objects.create(name="G1", owner=self.owner)
        Membership.objects.create(group=g, user=self.owner, is_admin=True)
        # second membership for same user+group should raise
        with self.assertRaises(Exception):
            Membership.objects.create(group=g, user=self.owner, is_admin=False)


