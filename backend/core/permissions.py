from rest_framework.permissions import BasePermission
# from .models import Membership


# class IsGroupAdmin(BasePermission):
#     """
#     Allows access only to group admins for a given WorkGroup id.
#     Expects `group_id` kwarg or `group_id` in view.kwargs.
#     """

#     def has_permission(self, request, view):
#         group_id = view.kwargs.get("group_id") or request.parser_context.get("kwargs", {}).get("group_id")
#         if not group_id or not request.user or not request.user.is_authenticated:
#             return False
#         try:
#             group = WorkGroup.objects.get(id=group_id)
#         except WorkGroup.DoesNotExist:
#             return False
#         return Membership.objects.filter(group=group, user=request.user, is_admin=True).exists()

# backend/core/permissions.py
from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Only allow owners to edit/delete the object. Read-only allowed otherwise.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any authenticated user (or you can allow anonymous read if desired)
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write permissions only for owner
        return getattr(obj, 'owner', None) == request.user
