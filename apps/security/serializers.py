from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Action, Resource, Role, Permission


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})
    password_repeat = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'patronymic', 'password', 'password_repeat')

    def validate(self, data):
        if data['password'] != data['password_repeat']:
            raise serializers.ValidationError({"password": "Пароли не совпадают."})
        return data

    def create(self, validated_data):
        # Удаляем повтор пароля перед созданием пользователя
        validated_data.pop('password_repeat')
        # Используем метод create_user нашего менеджера для хеширования пароля
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            # Стандартная функция authenticate проверит пароль через check_password
            user = authenticate(request=self.context.get('request'),
                                email=email, password=password)
            if not user:
                raise serializers.ValidationError("Неверный email или пароль.")

            if not user.is_active:
                raise serializers.ValidationError("Этот аккаунт был удален (деактивирован).")
        else:
            raise serializers.ValidationError("Необходимо ввести email и пароль.")

        data['user'] = user
        return data


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'patronymic', 'email')
        # Email делаем read_only, если не хотим давать его менять,
        # или оставляем так, если смена email разрешена.
        extra_kwargs = {
            'email': {'required': False},
            'first_name': {'required': False},
            'last_name': {'required': False},
        }

    def validate_email(self, value):
        # Проверка на уникальность email при обновлении, исключая текущего пользователя
        user = self.context['request'].user
        if User.objects.exclude(pk=user.pk).filter(email=value).exists():
            raise serializers.ValidationError("Этот email уже занят другим пользователем.")
        return value

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = '__all__'

class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = '__all__'

class ActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Action
        fields = '__all__'

class PermissionSerializer(serializers.ModelSerializer):
    # Поля для удобного чтения JSON-ответа (не требуются при POST/PUT)
    role_name = serializers.ReadOnlyField(source='role.name')
    resource_name = serializers.ReadOnlyField(source='resource.name')
    action_name = serializers.ReadOnlyField(source='action.name')

    class Meta:
        model = Permission
        fields = ('id', 'role', 'role_name', 'resource', 'resource_name', 'action', 'action_name')