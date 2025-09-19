from rest_framework.routers import DefaultRouter
from .views import ConversionViewSet

router = DefaultRouter()
router.register(r"convert", ConversionViewSet, basename="convert")

urlpatterns = router.urls
