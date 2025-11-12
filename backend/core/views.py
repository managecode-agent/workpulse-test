from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import RegisterSerializer, UserSerializer
from .serializers import AttachmentSerializer
from .models import Task, Attachment
from .supabase_client import upload_to_supabase
from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer, UserSerializer, UserSearchSerializer
from rest_framework.filters import SearchFilter

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

class UserSearchView(generics.ListAPIView):
    """
    API view to search for users by username or email.
    """
    queryset = User.objects.all()
    serializer_class = UserSearchSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [SearchFilter]
    search_fields = ['username', 'email']







class LoginCompatView(TokenObtainPairView):
    """
    Compatibility endpoint for legacy clients expecting /api/auth/login/.
    Delegates to SimpleJWT TokenObtainPairView.
    """
    pass


class AttachmentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload_file = request.FILES.get("file")
        task_id = request.data.get("task_id")
        if not upload_file:
            return Response({"detail": "No file provided under 'file'."}, status=status.HTTP_400_BAD_REQUEST)

        task_instance = None
        if task_id:
            task_instance = get_object_or_404(Task, id=task_id, owner=request.user)

        file_bytes = upload_file.read()
        bucket, path = upload_to_supabase(
            file_bytes=file_bytes,
            filename=upload_file.name,
            content_type=getattr(upload_file, "content_type", None),
        )

        attachment = Attachment.objects.create(
            task=task_instance,
            uploader=request.user,
            filename=upload_file.name,
            supabase_path=f"{bucket}/{path}",
        )
        return Response(AttachmentSerializer(attachment).data, status=status.HTTP_201_CREATED)


