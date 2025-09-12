
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager


#---- user----

class CustomUserManager(BaseUserManager):
    def create_user(self, name, email=None, password=None, **extra_fields):
        if not name:
            raise ValueError('The Name must be set')
        user = self.model(name=name, email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, name, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(name, email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    name = models.CharField(max_length=150, unique=True)
    email = models.EmailField(blank=True, null=True)
    profile = models.URLField(blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'name'
    REQUIRED_FIELDS = ['email']  

    def __str__(self):
        return self.name


#----Hall----

class Hall (models.Model):
    name=models.CharField(max_length=150,unique=True)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=128,null=True)
    opening_time=models.TimeField()
    closing_time=models.TimeField()
    seatPricePerHour=models.DecimalField(max_digits=6,decimal_places=2)
    fullHallPricePerHour=models.DecimalField(max_digits=6,decimal_places=2)
    latitude=models.DecimalField(max_digits=9, decimal_places=6,null=False)
    longitude=models.DecimalField(max_digits=9, decimal_places=6,null=False)
    location=models.CharField(max_length=225)
    description = models.TextField(blank=True, null=True)
    seatCapicity=models.PositiveBigIntegerField(null=False)
    primaryHallImage=models.ImageField(upload_to='hal_images/main', default='hall_images/default.jpg')
    logoImage=models.ImageField(upload_to='hall_images/logo/', default='hall_images/default.jpg')
    privateRoomService=models.BooleanField(default=False)
    lightingService=models.BooleanField(default=False)
    wifiServices=models.BooleanField(default=False)
    cameraService=models.BooleanField(default=False)
    calmnessService=models.BooleanField(default=False)


    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.name
                                    



#----  HallImages ----
class HallImages(models.Model):
     hall=models.ForeignKey(Hall,on_delete=models.CASCADE,related_name='images')
     image=models.ImageField(upload_to='hall_images/secondary', default='hall_images/default.jpg')
     def __str__(self):
          return f"Image for {self.hall.name}"

#---- Resevation ----

class Reservation (models.Model):
    RESERVATION_TYPE_CHOICES=[
            ('seat','Seat'),
            ('hall','Hall'),
        ]
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    hall=models.ForeignKey(Hall,on_delete=models.CASCADE)
    type=models.CharField(max_length=10,choices=RESERVATION_TYPE_CHOICES)
    reservationDate=models.DateField()
    reservationTime=models.TimeField()
    seatCount=models.PositiveIntegerField(null=True,blank=True)
    def __str__(self):
        return f"{self.user.name} - {self.hall.name} - {self.reservationDate} @ {self.reservationTime}"

    
#//////////////////////// OFFERS /////////////////////////

class Offer(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='offers')
    hall_name = models.CharField(max_length=100)
    description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    hall_image = models.URLField()
    hall_icon = models.URLField()

    def __str__(self):
        return f"{self.hall_name} - {self.description[:20]} From {self.start_date} To {self.end_date}"


