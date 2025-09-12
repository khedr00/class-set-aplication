
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status , permissions
from datetime import datetime, timedelta
from .models import HallImages, Offer, User ,Hall ,Reservation
from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import( HallImageUpdateSerializer, HallImagesSerializer, OfferSerializer, UserSignupSerializer , HallSignupSerializer ,UserSerializer,UserUpdateSerializer,
                          ReservationSerializer, HallSerializer,UserLoginSerializer,HallLoginSerializer,HallUpdateSerializer)
from collections import defaultdict
from rest_framework.generics import ListAPIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny ,IsAdminUser
from django.contrib.auth.hashers import make_password
from rest_framework.decorators import api_view, permission_classes
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_protect
from channels.layers import get_channel_layer
from .approval_store import create_request, list_pending, decide, get_status
from django.utils.dateparse import parse_date



#////////////////// UserSignup VIEW ///////////////////////////////////////////
class UserSignupView(APIView):
    def post(self, request):
        serializer = UserSignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken()
            refresh['user_id'] = user.id
            refresh['type'] = 'user'
            return Response({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#////////////////////// User Login View////////////////

class UserLoginView(APIView):
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#////////////////////////// User Update View //////////////////////////////

class UserUpdateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, user_id):
        if request.user.id != user_id:
            return Response({'error': 'Permission denied You are not authorized to update this user'}, status=status.HTTP_403_FORBIDDEN)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)

        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'User updated successfully'})
        return Response(serializer.errors, status=400)


    
# /////////////////////////// HallSignup VIEW ///////////////////////////////////////

class HallSignupView(APIView):
    def post(self, request):
        serializer = HallSignupSerializer(data=request.data)
        if serializer.is_valid():
            hall = serializer.save()
            refresh = RefreshToken()
            refresh['user_id'] = hall.id
            refresh['type'] = 'hall'
            return Response({
                "id": hall.id,
                "name": hall.name,
                "email": hall.email,
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#//////////////// Hall Login View ////////////////////

class HallLoginView(APIView):
    def post(self, request):
        serializer = HallLoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#//////////////////// Hall Update View ////////////////////

# class HallUpdateView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]

#     def put(self, request, hall_id):
#         try:
#             token = request.headers.get('Authorization').split()[1]
#             validated_token = JWTAuthentication().get_validated_token(token)
#             hall_id_from_token = validated_token.get('hall_id')
#         except Exception:
#             raise AuthenticationFailed('Invalid or missing token')

#         if hall_id != hall_id_from_token:
#             return Response({'error': 'Permission denied You are not authorized to update this hall'}, status=status.HTTP_403_FORBIDDEN)

#         try:
#             hall = Hall.objects.get(id=hall_id)
#         except Hall.DoesNotExist:
#             return Response({'error': 'Hall not found'}, status=404)

#         serializer = HallUpdateSerializer(hall, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({'message': 'Hall updated successfully'})
#         return Response(serializer.errors, status=400)

class HallUpdateView(APIView):
    permission_classes = [AllowAny]

    def put(self, request, hall_id):
        try:
            hall = Hall.objects.get(id=hall_id)
        except Hall.DoesNotExist:
            return Response({'error': 'Hall not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = HallUpdateSerializer(hall, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Hall updated successfully', "hall": serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#/////////////////// Reservation //////////////////////

class CreateReservationView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @transaction.atomic
    def post(self, request):
        
        user = request.user  
        data = request.data.copy()
        data['user'] = user.id 

        serializer = ReservationSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        hall = serializer.validated_data['hall']
        res_type = serializer.validated_data['type']
        date= serializer.validated_data['reservationDate']
        time = serializer.validated_data['reservationTime']
        seat_count = serializer.validated_data.get('seatCount', 0)
        
        today = date.today()
        days_diff = (date - today).days

        if res_type == 'seat':
            if not (0 <= days_diff <= 2):
                return Response({'error': 'Seat reservations can only be made for the next 3 days.'}, status=status.HTTP_400_BAD_REQUEST)
        elif res_type == 'hall':
            if not (3 <= days_diff <= 5):
                return Response({'error': 'Full hall reservations can only be made for days 4 to 6 from today.'}, status=status.HTTP_400_BAD_REQUEST)
            
        with transaction.atomic():
            existing_reservations = Reservation.objects.select_for_update().filter(
                hall=hall,
                reservationDate=date,
                reservationTime=time
            )

            if res_type == 'hall':
                if existing_reservations.exists():
                    return Response({'error': 'Hall already reserved at this time.'}, status=status.HTTP_400_BAD_REQUEST)
                reservation = serializer.save(user=user)
                return Response({'message': 'Hall reserved successfully'}, status=status.HTTP_201_CREATED)

            elif res_type == 'seat':
                total_reserved = sum(res.seatCount for res in existing_reservations if res.seatCount)
                available_seats = hall.seatCapicity - total_reserved

                if seat_count > available_seats:
                    return Response({'error': f'Only {available_seats} seats available at this time.'}, status=status.HTTP_400_BAD_REQUEST)

                reservation = serializer.save(user=user)
                return Response({'message': 'Seats reserved successfully'}, status=status.HTTP_201_CREATED)

        return Response({'error': 'Reservation failed unexpectedly'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
#////////////////////// Get User Info due to id /////////////////////////

class UserInfoView(APIView):
    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            return Response({'id': user.id, 'name': user.name})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


        
#/////////////////////////////  Get All Hall Info //////////////////

class AllHallsView(APIView):
    def get(self, request):
        halls = Hall.objects.all()
        serializer = HallSerializer(halls, many=True)
        return Response(serializer.data)
    

#/////////////////////// Get All Users View ////////////////////////////////

class AllUsersView(APIView):
    def get(self, request):
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
    
#////////////////////// User Profile View ////////////////////////////////

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    
#///////////////////////////// Get Reservation Seat Count per Hour /////////////////////////////////////

class ReservationSeatsByHourView(APIView):
    def get(self, request, hall_id, reservation_date):
        try:
            hall = Hall.objects.get(id=hall_id)
        except Hall.DoesNotExist:
            return Response({'error': 'Hall not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            date_obj = datetime.strptime(reservation_date, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD.'}, status=status.HTTP_400_BAD_REQUEST)

        
        opening_time = datetime.combine(date_obj, hall.opening_time)
        closing_time = datetime.combine(date_obj, hall.closing_time)

        hours = []
        current_time = opening_time
        while current_time < closing_time:
            hours.append(current_time.time())
            current_time += timedelta(hours=1)


        reservations = Reservation.objects.filter(
            hall=hall,
            reservationDate=date_obj
        )

        
        hourly_data = {}
        #for hour in hours:
        #   reserved_seats = sum(
        #        res.seatCount for res in reservations
        #        if res.reservationTime.hour == hour.hour and res.type == 'seat'
        #    )
           
        for hour in hours:
            reserved_seats = 0

            for res in reservations:
                if res.reservationTime.hour == hour.hour:
                    if res.type == 'seat':
                        reserved_seats += res.seatCount or 0
                    elif res.type == 'hall':
                        reserved_seats = hall.seatCapicity
                        break  # لأنه الصالة كلها محجوزة بهي الساعة
        
            hourly_data[hour.strftime('%H:%M')] = {
                'reserved': reserved_seats,
                'capacity': hall.seatCapicity
            }
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'hall_{hall.id}',
            {
                'type': 'send_reservation_update',
                'data': hourly_data
            }
        )

        return Response(hourly_data, status=status.HTTP_200_OK)

#///////////////////// AddSecondaryImageView ///////////////////////

class AddSecondaryHallImageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        hall_id = request.data.get('hall')
        if not hall_id:
            return Response({'error': 'hall id is required'}, status=status.HTTP_400_BAD_REQUEST)

        hall = get_object_or_404(Hall, id=hall_id)

        if hall.email != request.user.email:
            return Response({'error': 'Permission Denied'}, status=status.HTTP_403_FORBIDDEN)

        serializer = HallImagesSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Image Added successfully', 'data': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

#/////////////////////////////// UpdateSecondaryImageView /////////////////////////

class UpdateSecondaryHallImageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, image_id):
        image_instance = get_object_or_404(HallImages, id=image_id)

        if image_instance.hall.email != request.user.email:
            return Response({'error': 'Permission Denied '}, status=status.HTTP_403_FORBIDDEN)

        serializer = HallImagesSerializer(image_instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Image updated successfully', 'data': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

#/////////////////////////// DeleteSecondaryHallImage ////////////////////////////

class DeleteSecondaryHallImageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, image_id):
        image_instance = get_object_or_404(HallImages, id=image_id)

        if image_instance.hall.email != request.user.email:
            return Response({'error': 'Permission Denied '}, status=status.HTTP_403_FORBIDDEN)

        image_instance.delete()
        return Response({'message': 'Image Deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
    

#////////////////////////////////// UpdateMainHallImagesView ////////////////////////////////////////////////

class UpdateMainHallImagesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, hall_id):
        hall = get_object_or_404(Hall, id=hall_id)

        if hall.email != request.user.email:
            return Response({'error': 'Permission Denied '}, status=status.HTTP_403_FORBIDDEN)

        serializer = HallImageUpdateSerializer(hall, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Image Updated successfully', 'data': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

#////////////////////// AddOfferView //////////////////////////
class AddOfferView(APIView):
    parser_classes = [JSONParser]  
    permission_classes = []

    def post(self, request):
        serializer = OfferSerializer(data=request.data)
        if serializer.is_valid():
            offer = serializer.save()
            return Response({'success': True, 'offer': serializer.data}, status=status.HTTP_201_CREATED)
        return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

#//////////////////// GetAllOffers ////////////////////

class OfferListView(APIView):
    def get(self, request):
        offers = Offer.objects.all()
        serializer = OfferSerializer(offers, many=True)
        return Response(serializer.data)
    

#////////////////////////

class ChangePasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        new_password = request.data.get('new_password')

        if not email or not new_password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {'error': 'user to this email does not exist'},
                status=status.HTTP_404_NOT_FOUND
            )

        user.password = make_password(new_password)
        user.save()

        return Response({'message': 'Password has been changed successfuly'}, status=status.HTTP_200_OK)    
    

    # //////////////////////// HallChangePasswordView //////////////////////////////


class HallChangePasswordView(APIView):
    permission_classes = [AllowAny]  
    def post(self, request):
        email = request.data.get('email')
        new_password = request.data.get('new_password')

        if not email or not new_password:
            return Response(
                {'error': 'Email and new_password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            hall = Hall.objects.get(email__iexact=email)
        except Hall.DoesNotExist:
            return Response(
                {'error': 'Hall with this email does not exist'},
                status=status.HTTP_404_NOT_FOUND
            )

        hall.set_password(new_password)
        hall.save()

        return Response(
            {'message': 'Password has been changed successfully'},
            status=status.HTTP_200_OK
        )
#////////////////////////////// 




class ApprovalRequestView(APIView):
    permission_classes = [AllowAny]  # خفيف: أي حدا يطلب موافقة

    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "text is required"}, status=400)
        req_id = create_request(text)
        return Response({"request_id": req_id}, status=201)

class ApprovalStatusView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, request_id):
        data = get_status(request_id)
        if not data:
            return Response({"exists": False, "decided": False, "approved": None}, status=200)
        if data.get("status") == "done":
            return Response({"exists": True, "decided": True, "approved": data.get("result") == "true"}, status=200)
        return Response({"exists": True, "decided": False, "approved": None}, status=200)

class ApprovalDecideView(APIView):
    """
    Endpoint تستعمله صفحة الأدمن لتقرير الموافقة.
    مبني على سيشن الأدمن (مش JWT).
    """
    permission_classes = []  # محمي عبر staff_member_required

    # @method_decorator(staff_member_required)
    # @method_decorator(csrf_protect)
    def post(self, request, request_id):
        decision = request.POST.get("decision")
        if decision not in ("approve", "reject"):
            return Response({"error": "decision must be approve or reject"}, status=400)

        approved = (decision == "approve")
        ok = decide(str(request_id), approved)
        if not ok:
            return Response({"error": "request not found or expired"}, status=404)

        # ابعث إشعار لحظي عبر WebSocket (اختياري للفرونت)
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"approval_{request_id}",
            {"type": "approval_decided", "data": {"approved": approved}}
        )

        return Response({"ok": True, "approved": approved}, status=200)


@staff_member_required
def approval_queue_view(request):
    pending = list_pending()
    print("DEBUG - Pending requests:", pending)
    return render(request, "admin/approval_queue.html", {"pending": pending})

# //////////////////// HallUsersReservationsMapView /////////////////////////


class HallUsersReservationsMapView(APIView):
    def get(self, request, hall_id):
        date_str = request.query_params.get("date")
        if not date_str:
            return Response({"error": "date is required"}, status=status.HTTP_400_BAD_REQUEST)

        date = parse_date(date_str)
        if not date:
            return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            hall = Hall.objects.get(id=hall_id)
        except Hall.DoesNotExist:
            return Response({"error": "Hall not found"}, status=status.HTTP_404_NOT_FOUND)

        start_hour = hall.opening_time.hour
        end_hour = hall.closing_time.hour

        hours = [f"{h:02d}:00" for h in range(start_hour, end_hour)]

        reservations = Reservation.objects.filter(hall=hall, reservationDate=date)

       
        users_map = {}

        for res in reservations:
            user_id = res.user.id
            if user_id not in users_map:
                users_map[user_id] = {hour: 0 for hour in hours}

            time = res.reservationTime.strftime("%H:%M")
            if res.type == 'hall':  
                users_map[user_id][time] = hall.seatCapicity
            elif res.type == 'seat': 
                users_map[user_id][time] = res.seatCount

        return Response({"users": users_map}, status=status.HTTP_200_OK)