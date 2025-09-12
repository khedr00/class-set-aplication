from rest_framework import serializers
from .models import Offer, User ,Hall ,Reservation ,HallImages
from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.tokens import RefreshToken

#///// USER   /////

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'profile']


#////// HALL //////

class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model= Hall
        exclude = ['email', 'password']

#///////// HALL IMAGES /////

class HallImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model=HallImages
        fields=['id', 'hall', 'image']

#/////// RESERVATIONS /////////

class ReservationSerializer(serializers.ModelSerializer):
    class Meta :
        model= Reservation
        fields= '__all__' 

# //////// USER SIGNUP ///////

class UserSignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'password', 'profile']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    
#/////////////////// UserLoginSerializer /////////////////////


class UserLoginSerializer(serializers.Serializer):
    name = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        name = data['name']
        password = data['password']
        try:
            user = User.objects.get(name=name)
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this username does not exist")

        if not user.check_password(password):
            raise serializers.ValidationError("Incorrect password")

        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        }


#////////////////////// UserUpdateSerializer ///////////////////////

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['name', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        password = validated_data.get('password')
        if password:
            instance.set_password(password)
        instance.save()
        return instance


# //////////////  HallSignupSerializer ///////////


class HallSignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = ['id', 'name', 'email', 'password', 'opening_time', 'closing_time',  
                  'seatPricePerHour', 'fullHallPricePerHour', 'latitude', 'longitude', 'seatCapicity','description',
                  'location', 'privateRoomService', 'lightingService', 'wifiServices', 'cameraService', 'calmnessService',
                  'logoImage', 'primaryHallImage']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        hall = Hall(
            name=validated_data['name'],
            email=validated_data['email'],
            opening_time=validated_data['opening_time'],
            closing_time=validated_data['closing_time'],
            seatPricePerHour=validated_data['seatPricePerHour'],
            fullHallPricePerHour=validated_data['fullHallPricePerHour'],
            latitude=validated_data['latitude'],
            longitude=validated_data['longitude'],
            seatCapicity=validated_data['seatCapicity'],
            description=validated_data['description'],
            location=validated_data['location'],
            privateRoomService=validated_data['privateRoomService'],
            lightingService=validated_data['lightingService'],
            wifiServices=validated_data['wifiServices'],
            cameraService=validated_data['cameraService'],
            calmnessService=validated_data['calmnessService'],
            logoImage=validated_data.get('logoImage'),
            primaryHallImage=validated_data.get('primaryHallImage'),

        )
        hall.set_password(validated_data['password'])
        hall.save()
        return hall


 #/////////////////  HallloginSerializer ///////////

class HallLoginSerializer(serializers.Serializer):
    name = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        name = data['name']
        password = data['password']
        try:
            hall = Hall.objects.get(name=name)
        except Hall.DoesNotExist:
            raise serializers.ValidationError("Hall with this name does not exist")

        if not hall.check_password(password):
            raise serializers.ValidationError("Incorrect password")

        
        refresh = RefreshToken()
        refresh['hall_id'] = hall.id
        refresh['name'] = hall.name
        refresh['email'] = hall.email

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'hall': {
                'id': hall.id,
                'name': hall.name,
                'email': hall.email
            }
        }

#//////////////////// HallUpdateSerializer //////////////////////

class HallUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        exclude = ['password', 'email'] 

#///////////////////// HallImageUpdateSerializer ////////////////////////

class HallImageUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = ['primaryHallImage', 'logoImage']



#////////////////// OfferSerializer /////////////////////
class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = ['hall', 'hall_name', 'description', 'start_date', 'end_date']

# class OfferSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Offer
#         fields = ['id','hall_name' ,'description', 'start_date', 'end_date', 'hall_image', 'hall_icon']
    
#     def create(self, validated_data):
#         request = self.context['request']
#         hall = request.user  
#         return Offer.objects.create(hall=hall, **validated_data)
