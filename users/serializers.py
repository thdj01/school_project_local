from dj_rest_auth.serializers import TokenSerializer, LoginSerializer
from rest_framework import serializers
from rest_framework.authtoken.models import Token

from .models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data: dict) -> CustomUser:
        user = CustomUser.objects.create_user(**validated_data)
        return user


class CustomTokenSerializer(TokenSerializer):
    domains = serializers.SerializerMethodField()

    class Meta(TokenSerializer.Meta):
        fields = TokenSerializer.Meta.fields + ('domains',)

    def get_domains(self, obj: Token) -> list[str]:
        # 'obj' here is a Token instance, so we access the user from it
        user = obj.user
        user_tenants = user.tenants.all()
        domains = []
        for tenant in user_tenants:
            tenant_domains = tenant.domains.all()
            for domain in tenant_domains:
                domains.append(domain.domain)
        return domains


class CustomLoginSerializer(LoginSerializer):
    def validate(self, attrs):
        # Run the default validation first
        attrs = super().validate(attrs)

        # Get the authenticated user from the validated attributes
        user = attrs.get('user')
        request = self.context.get('request')

        # Check if the user exists and is active
        if user and user.is_active:
            # Check if the user is a member of the current tenant
            if not user.tenants.filter(pk=request.tenant.pk).exists():
                raise serializers.ValidationError("This user does not belong to this school.")

        return attrs
