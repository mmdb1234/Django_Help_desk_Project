from uuid import uuid4

from django.utils.text import slugify
from rest_framework import serializers

from .models import Ticket, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
        extra_kwargs = {'slug': {'required': False}}

    def validate_name(self, value):
        name = ' '.join(value.split())
        matches = Category.objects.filter(name__iexact=name)
        if self.instance:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise serializers.ValidationError('این دسته‌بندی قبلاً ثبت شده است.')
        return name

    def create(self, validated_data):
        if 'slug' not in validated_data:
            prefix = slugify(validated_data['name'])[:37].rstrip('-') or 'category'
            validated_data['slug'] = f'{prefix}-{uuid4().hex[:12]}'
        return super().create(validated_data)


class TicketSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name', default=None)
    customer_name = serializers.ReadOnlyField(source='customer.username')
    assigned_to_name = serializers.ReadOnlyField(source='assigned_to.username')

    class Meta:
        model = Ticket
        fields = '__all__'
        read_only_fields = ['customer', 'created_at', 'updated_at']


class CustomerTicketSerializer(TicketSerializer):
    """مشتری می‌تواند دسته‌بندی و اولویت تیکت خود را انتخاب کند،
    اما وضعیت،assignee و تیکت دیگران را نمی‌تواند تغییر دهد."""

    class Meta(TicketSerializer.Meta):
        fields = ['id', 'title', 'description', 'status', 'priority',
                  'category', 'category_name', 'customer', 'customer_name',
                  'assigned_to', 'assigned_to_name', 'created_at', 'updated_at']
        read_only_fields = ['status', 'customer', 'assigned_to', 'created_at', 'updated_at']
