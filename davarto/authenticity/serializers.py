
from rest_framework import serializers
from arbiter.models import Arbiter

class ArbiterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arbiter
        fields = [
            'id',
            'license_number',  
            'rating',
            'license_image' ,
            'national_card_front',
            'national_card_back',
            'sulg'
        ]
        read_only_fields = ['user']