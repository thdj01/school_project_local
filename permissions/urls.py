from rest_framework.routers import DefaultRouter

from permissions.views import GroupViewSet, PermissionViewSet, RoleViewSet

router = DefaultRouter()

router.register(r'groups', GroupViewSet, basename='group')
router.register(r'permissions', PermissionViewSet, basename='permission')
router.register(r'permissions', RoleViewSet, basename='role')

urlpatterns = router.urls
