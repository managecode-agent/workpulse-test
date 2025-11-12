# backend/core/serializers.py
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Task, Attachment, Group, GroupRole

User = get_user_model()


# -----------------------
# User / Auth serializers
# -----------------------
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")
        # read_only_fields = ("id",)

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")
        read_only_fields = ("id", "username", "email")


class UserSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")


class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")


# -----------------------
# Task serializers
# -----------------------
class TaskSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)

    # For reading assigned users
    assignees = UserSerializer(many=True, read_only=True)
    # For writing assigned users (supply array of user PKs)
    assignee_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=User.objects.all(), source="assignees"
    )

    # Group relationship:
    # - group: read-only representation (PK)
    # - group_id: write-only field to assign group by PK
    group = serializers.PrimaryKeyRelatedField(read_only=True)
    group_id = serializers.PrimaryKeyRelatedField(
        queryset=Group.objects.all(), write_only=True, source="group", required=False, allow_null=True
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "status",
            "deadline",
            "group",
            "group_id",
            "owner",
            "assignees",
            "assignee_ids",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "owner", "created_at", "updated_at")


# -----------------------
# Attachment serializer
# -----------------------
class AttachmentSerializer(serializers.ModelSerializer):
    uploader = UserSerializer(read_only=True)

    class Meta:
        model = Attachment
        fields = ("id", "task", "uploader", "filename", "supabase_path", "created_at")
        read_only_fields = ("id", "uploader", "supabase_path", "created_at")


# -----------------------
# GroupRole serializer (keeps this if GroupRole exists)
# -----------------------
class GroupRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupRole
        fields = ("id", "name", "permissions")
        read_only_fields = ("id",)


# -----------------------
# Group serializers
# -----------------------
class GroupSerializer(serializers.ModelSerializer):
    owner = UserSimpleSerializer(read_only=True)
    members = UserSimpleSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = ("id", "name", "owner", "members", "created_at")
        read_only_fields = ("id", "owner", "created_at")


class GroupCreateSerializer(serializers.ModelSerializer):
    member_emails = serializers.ListField(
        child=serializers.EmailField(),
        write_only=True,
        required=False,
        help_text="List of emails to add as members"
    )

    class Meta:
        model = Group
        fields = ("id", "name", "member_emails")
        # read_only_fields = ("id",)

    def create(self, validated_data):
        member_emails = validated_data.pop("member_emails", [])
        owner = self.context["request"].user
        group = Group.objects.create(owner=owner, **validated_data)

        if member_emails:
            users = User.objects.filter(email__in=member_emails)
            if users:
                group.members.add(*users)

        # ensure owner is a member by default
        group.members.add(owner)
        return group
