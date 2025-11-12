from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User, Task, Attachment, GroupRole
from .models import Group

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    model = User
    list_display = ("username", "email", "is_staff", "is_superuser")
    search_fields = ("username", "email")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "owner", "deadline", "created_at")
    search_fields = ("title", "status")
    list_filter = ("status",)


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("filename", "uploader", "supabase_path", "created_at")
    search_fields = ("filename", "supabase_path")


# @admin.register(WorkGroup)
# class WorkGroupAdmin(admin.ModelAdmin):
#     list_display = ("name", "owner", "created_at")
#     search_fields = ("name", "owner__username")


# @admin.register(Membership)
# class MembershipAdmin(admin.ModelAdmin):
#     list_display = ("user", "group", "is_admin", "created_at")
#     search_fields = ("user__username", "group__name")
#     list_filter = ("is_admin",)


@admin.register(GroupRole)
class GroupRoleAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)



@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner', 'created_at')
    search_fields = ('name', 'owner__username', 'owner__email')
