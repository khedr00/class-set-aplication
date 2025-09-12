from django.urls import path
from .views import (
    AddOfferView, AddSecondaryHallImageView, DeleteSecondaryHallImageView, 
    HallChangePasswordView, OfferListView, UpdateMainHallImagesView, 
    UpdateSecondaryHallImageView, UserSignupView, HallSignupView, 
    UserLoginView, HallLoginView, AllUsersView, UserInfoView, 
    UserProfileView, AllHallsView, CreateReservationView, 
    UserUpdateView, HallUpdateView, ReservationSeatsByHourView, 
    ChangePasswordView, ApprovalRequestView, ApprovalStatusView, 
    ApprovalDecideView,
    HallUsersReservationsMapView
)

urlpatterns = [
    # Auth
    path('signup/user/', UserSignupView.as_view()),
    path('signup/hall/', HallSignupView.as_view()),
    path('login/user/', UserLoginView.as_view()),
    path('login/hall/', HallLoginView.as_view()),

    # Users / Halls
    path('user/<int:user_id>/', UserInfoView.as_view()),
    path('users/', AllUsersView.as_view()),
    path('halls/', AllHallsView.as_view()),
    path('user/<int:user_id>/update/', UserUpdateView.as_view()),
    path('hall/<int:hall_id>/update/', HallUpdateView.as_view()),
    path('user/profile/', UserProfileView.as_view()),

    # Reservations
    path('reserve/', CreateReservationView.as_view()),
    path('reserved-seats/<int:hall_id>/<str:reservation_date>/', ReservationSeatsByHourView.as_view()),

    # Images
    path('hall-images/add/', AddSecondaryHallImageView.as_view()),
    path('hall-images/<int:image_id>/update/', UpdateSecondaryHallImageView.as_view()),
    path('hall-images/<int:image_id>/delete/', DeleteSecondaryHallImageView.as_view()),
    path('hall/<int:hall_id>/update-images/', UpdateMainHallImagesView.as_view()),

    # Offers
    path('offer/add/', AddOfferView.as_view()),
    path('offer/list/', OfferListView.as_view()),

    # Passwords
    path('change-password/', ChangePasswordView.as_view()),
    path('hall/change-password/', HallChangePasswordView.as_view()),

    # Approval API
    path('approval/request/', ApprovalRequestView.as_view()),
    path('approval/status/<uuid:request_id>/', ApprovalStatusView.as_view()),
    path('approval/decide/<uuid:request_id>/', ApprovalDecideView.as_view() ,name="approval_decide"),

    # Reservations by user id 
    path('halls/<int:hall_id>/users-reservations-map/', HallUsersReservationsMapView.as_view()),

]
