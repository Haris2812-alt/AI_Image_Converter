import os
from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.files import File
from .models import Conversion
from .serializers import ConversionSerializer
from .replicate_client import image_to_video, image_to_3d  # keep helpers in one place


class ConversionViewSet(viewsets.ModelViewSet):
    queryset = Conversion.objects.all().order_by("-created_at")
    serializer_class = ConversionSerializer
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        f = request.FILES.get("input_file")
        conversion_type = request.data.get("conversion_type")
        prompt = request.data.get("prompt", "")
        length = int(request.data.get("length", 5))

        if not f:
            return Response(
                {"detail": "input_file is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        if conversion_type not in ("video", "3d"):
            return Response(
                {"detail": "conversion_type must be 'video' or '3d'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        conv = Conversion.objects.create(
            input_file=f,
            conversion_type=conversion_type,
            prompt=prompt,
            status="processing"
        )

        try:
            input_path = conv.input_file.path

            if conversion_type == "video":
                out_path = image_to_video(input_path, prompt=prompt, length=length)
            else:
                out_path = image_to_3d(input_path, prompt=prompt)

            with open(out_path, "rb") as out_f:
                django_file = File(out_f)
                name = os.path.basename(out_path)
                conv.output_file.save(name, django_file, save=True)

            conv.status = "done"
            conv.save()
        except Exception as exc:
            import traceback
            traceback.print_exc()  # shows real error in console
            conv.status = "failed"
            conv.error = str(exc)
            conv.save()
            return Response(
                {"detail": "Conversion failed", "error": str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        serializer = ConversionSerializer(conv)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


def home(request):
    return render(request, "index.html")
