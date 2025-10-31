from rest_framework import viewsets, permissions, filters, status, generics
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import get_user_model
from .models import Brand, Category, Product, Review, Like, Cart
from .serializers import (
    UserSerializer,
    BrandSerializer,
    CategorySerializer,
    ProductSerializer,
    ReviewSerializer,
    LikeSerializer,
    CartSerializer,
)

User = get_user_model()

# ---------------------------
# User ViewSet
# ---------------------------
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Get details of the current authenticated user"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


# ---------------------------
# Brand ViewSet
# ---------------------------
class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']


# ---------------------------
# Category ViewSet
# ---------------------------
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']


# ---------------------------
# Product ViewSet
# ---------------------------
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('brand', 'category')
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['brand', 'category', 'price']
    search_fields = ['name', 'description', 'brand__name', 'category__name']
    ordering_fields = ['price', 'created_at']

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        """Toggle like on a product"""
        product = self.get_object()
        user = request.user
        like, created = Like.objects.get_or_create(user=user, product=product)
        if not created:
            like.delete()
            return Response({'message': 'Unliked product'}, status=status.HTTP_200_OK)
        return Response({'message': 'Liked product'}, status=status.HTTP_201_CREATED)


# ---------------------------
# Review ViewSet
# ---------------------------
class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related('product', 'user').all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ---------------------------
# Like ViewSet
# ---------------------------
class LikeViewSet(viewsets.ModelViewSet):
    queryset = Like.objects.select_related('product', 'user').all()
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticated]


# ---------------------------
# Cart ViewSet
# ---------------------------
class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).select_related('product')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def total(self, request):
        """Calculate total price of all cart items"""
        cart_items = self.get_queryset()
        total = sum([item.total_price for item in cart_items])
        return Response({'total_price': total})


# ---------------------------
# User Registration View
# ---------------------------
class RegisterUserView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
