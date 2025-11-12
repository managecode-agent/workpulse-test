import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth import get_user_model


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Additional fields can be added later if needed

    def __str__(self) -> str:
        return self.username


# Stubs for later steps
class Task(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=50, default="todo")
    deadline = models.DateTimeField(null=True, blank=True)
    group_id = models.UUIDField(null=True, blank=True)
    assignees = models.ManyToManyField(User, related_name="assigned_tasks", blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tasks")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class Attachment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="attachments", null=True, blank=True)
    uploader = models.ForeignKey(User, on_delete=models.CASCADE, related_name="attachments")
    filename = models.CharField(max_length=255)
    supabase_path = models.CharField(max_length=1024, blank=True)  # filled after upload
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.filename



class GroupRole(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    # kept minimal for Part 1; semantics enforced in Part 2
    permissions = models.JSONField(blank=True, null=True)

    def __str__(self) -> str:
        return self.name


# class Membership(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships")
#     group = models.ForeignKey(WorkGroup, on_delete=models.CASCADE, related_name="memberships")
#     is_admin = models.BooleanField(default=False)
#     roles = models.ManyToManyField(GroupRole, blank=True, related_name="memberships")
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         constraints = [
#             models.UniqueConstraint(fields=["user", "group"], name="unique_membership_user_group"),
#         ]

#     def __str__(self) -> str:
#         return f"{self.user.username}@{self.group.name}"


#added this for the second time 

User = get_user_model()


class Group(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    owner = models.ForeignKey(User, related_name='owned_groups', on_delete=models.CASCADE)
    members = models.ManyToManyField(User, related_name='workpulse_groups', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('owner', 'name')

    def __str__(self):
        return f"{self.name} (owner={self.owner})"


# class WorkGroup(models.Model):
#     # similar fields, maybe different related_name; adjust if your real model fields differ
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     name = models.CharField(max_length=150)
#     owner = models.ForeignKey(User, related_name='owned_workgroups', on_delete=models.CASCADE)
#     members = models.ManyToManyField(User, related_name='workgroups', blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)