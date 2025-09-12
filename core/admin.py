from django.contrib import admin
from .models import Offer, User,Hall,HallImages,Reservation

class HallImagesInline(admin.TabularInline):
    model=HallImages
    extra=2

#//////////   user  ///////////////

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display=('name','email')
    search_fields=('name','email')

# /////////////// hall  //////////////////

@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display=('name','email','password','opening_time','closing_time','seatCapicity')
    search_fields=('name','email','location')
    list_filter=('privateRoomService','lightingService','wifiServices','cameraService','calmnessService')
    inlines=[HallImagesInline]
    list_per_page=25
    fieldsets=(

        ('General information',{'fields':('name','email','description','location')}),
        ('Time and Location',{'fields':('opening_time','closing_time','longitude','latitude')}),
        ('Price and Capicity',{'fields':('seatPricePerHour','fullHallPricePerHour','seatCapicity')}),
        ('Services',{'fields':('privateRoomService','lightingService','wifiServices','cameraService','calmnessService')}),
        ('Images',{'fields':('logoImage','primaryHallImage')}),
   
    )

#//////////////////////// reservation //////////////////////////////////


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display=('user','hall','type','reservationDate','reservationTime','seatCount')
    search_fields=('user__name','hall__name')
    list_filter=('type','reservationDate')


#////////////// hall images ////////////////

admin.site.register(HallImages)

#///////////// Offer ////////////

admin.site.register(Offer)

