from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Ticket, Category
from .serializers import TicketSerializer, CustomerTicketSerializer, CategorySerializer

class IsSupportOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['support', 'admin']

class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all().order_by('-created_at')
    serializer_class = TicketSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'priority']

    @property
    def filterset_fields(self):
        fields = ['status', 'priority']
        if getattr(self.request.user, 'can_view_categories', False):
            fields.append('category')
        return fields

    def get_serializer_class(self):
        if getattr(self.request.user, 'can_manage_tickets', False):
            return TicketSerializer
        return CustomerTicketSerializer
    
    def get_queryset(self):
        tickets = super().get_queryset()
        user = self.request.user
        if user.role == 'customer':
            return tickets.filter(customer=user)
        return tickets.select_related('category')
    
    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

class CategoryPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.can_view_categories
        return request.user.can_manage_categories


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.order_by('name', 'pk')
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated, CategoryPermission]
