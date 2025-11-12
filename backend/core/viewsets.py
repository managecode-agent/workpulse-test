from rest_framework import viewsets, permissions
from .models import Task
from .serializers import TaskSerializer
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Group
from .serializers import GroupSerializer, GroupCreateSerializer, UserSimpleSerializer
from .permissions import IsOwnerOrReadOnly
from django.db.models import Q



User = get_user_model()



class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(Q(owner=user) | Q(assignees=user)).distinct().order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'create':
            return GroupCreateSerializer
        return GroupSerializer

    def get_queryset(self):
        user = self.request.user
        # Show groups where user is owner or member
        return Group.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        owner = self.request.user
        serializer.save()
    
  

    @action(detail=True, methods=['post'], url_path='add-members')
    def add_members(self, request, pk=None):
        group = self.get_object()
        if group.owner != request.user:
            return Response({"detail": "Only owner can add members."}, status=status.HTTP_403_FORBIDDEN)

        member_emails = request.data.get('member_emails', [])
        if not isinstance(member_emails, list):
            return Response({"detail": "member_emails must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        users = User.objects.filter(email__in=member_emails)
        group.members.add(*users)
        return Response({"added": UserSimpleSerializer(users, many=True).data}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='remove-members')
    def remove_members(self, request, pk=None):
        group = self.get_object()
        if group.owner != request.user:
            return Response({"detail": "Only owner can remove members."}, status=status.HTTP_403_FORBIDDEN)

        member_ids = request.data.get('member_ids', [])
        if not member_ids:
            return Response({"detail": "Provide member_ids"}, status=status.HTTP_400_BAD_REQUEST)

        users = User.objects.filter(id__in=member_ids)
        group.members.remove(*users)
        return Response({"removed_ids": list(users.values_list('id', flat=True))}, status=status.HTTP_200_OK)