from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'phone', 'avatar',
                  'first_name', 'last_name', 'password',
                  'can_manage_categories', 'can_view_categories']
        read_only_fields = ['id']

    def validate(self, data):
        if self.instance is None and not data.get('password'):
            raise serializers.ValidationError({'password': 'رمز عبور الزامی است'})
        return data

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'phone']
    
    def validate(self, data):
        username = data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise serializers.ValidationError({"username": "این نام کاربری قبلاً ثبت شده است"})
        
        # بررسی اینکه ایمیل تکراری نباشد
        email = data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "این ایمیل قبلاً ثبت شده است"})
        
        return data
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', ''),
            phone=validated_data.get('phone', ''),
            role='customer'  
        )
        return user
