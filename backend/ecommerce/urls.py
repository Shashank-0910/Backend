from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet,
    BrandViewSet,
    CategoryViewSet,
    ProductViewSet,
    ReviewViewSet,
    LikeViewSet,
    CartViewSet,
)

# Create a router and register all your viewsets
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'brands', BrandViewSet, basename='brand')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'likes', LikeViewSet, basename='like')
router.register(r'cart', CartViewSet, basename='cart')

# Include the router-generated routes
urlpatterns = [
    path('', include(router.urls)),
]
