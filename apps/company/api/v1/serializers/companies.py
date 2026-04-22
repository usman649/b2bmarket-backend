from rest_framework import serializers


class RegionListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class CompanyListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    status = serializers.CharField()
    logo = serializers.FileField()
    region = RegionListSerializer(read_only=True)

    contacts = serializers.SerializerMethodField()

    def get_contacts(self, obj):
        return {
            "phone": obj.phone,
            "email": obj.email,
            "telegram": obj.telegram,
            "youtube": obj.youtube,
            "instagram": obj.instagram,
            "facebook": obj.facebook,
            "whatsapp": obj.whatsapp,
            "own_site": obj.own_site,
        }


class CompanyStatisticsSerializer(serializers.Serializer):
    companies = serializers.IntegerField()
    products = serializers.IntegerField()
    users = serializers.IntegerField()
