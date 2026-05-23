from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
import json
from rest_framework.decorators import api_view,permission_classes
from .models import Specialty 
from authenticity.models import User
from .permissions import IsArbiterOwner
from django.shortcuts import get_object_or_404
from .models import Arbiter
import django.contrib.auth.password_validation as validator
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from .utils  import GetDayNumber,generate_hours,isHoliday
from arbiter.models import ArbiterSchadule,Reseveration,UserReseveration
from authenticity.permissions import IsClient
from django.db import transaction
from datetime import datetime, timedelta
 


@api_view(['POST'])
def ContactUsEmail(request):
 
    try:
        data = json.loads(request.body)
    except:
        data = request.POST.dict()
    
    name = data.get('name')
    company_name = data.get('company_name')
    email = data.get('email')
    number = data.get('number')
    subject = data.get('subject')
    message = data.get('message')
    
    if not all([name, email, number, message]):
        return Response(
            {'errors': 'لطفاً تمام فیلدهای نام، ایمیل، شماره تماس، متن پیام را پر کنید'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
   
    html_content = render_to_string('arbiter/daari_request_email.html', {
        'name': name,
        'company': company_name,
        'email': email,
        'unumber': number,
        'subject': subject,
        'message': message,
    })
     
    email_obj = EmailMessage(
        subject="درخواست ارتباط با ما",
        body=html_content,
        from_email=settings.EMAIL_HOST_USER,
        to=['davartoadmin@gmail.com'],
        reply_to=[email],
    )
    email_obj.content_subtype = 'html'
    email_obj.send(fail_silently=False)
    
    return Response({'message': 'ایمیل با موفقیت ارسال شد.'}, status=status.HTTP_200_OK)




@api_view(['GET'])
@permission_classes([IsArbiterOwner])
def arbiter_full_profile(request,id):
    user=get_object_or_404(User,id=id)
    try:
        profile=user.profile
        arbiter=user.arbiter
        arbiter_info=profile.arbiter_profile
        profetional=Specialty.objects.get()
        data={
            'number':user.number,
            'status':user.status,
            'specialties':arbiter.specialties.name,
            'national_id':profile.national_id,
            'license_number':arbiter.license_number,
            'rating':arbiter.rating,'profile':profile.gender,
            'address':profile.address,'bio':profile.bio,
            'birthday':profile.birthday,
            'office_address':arbiter_info.office_address,
            'visit_price':arbiter_info.visit_price,
            'postal_code':arbiter_info.postal_code,
        }

        return Response({'data':data},status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'errors':'اطلاعات پروفایل داور هنوز کامل نشده'},status=status.HTTP_404_NOT_FOUND)
    


 
    



    
    

@api_view(['GET'])
def ShowArbiterDetail(request,id):
    user=get_object_or_404(User.objects.select_related(
        "profile",
        "arbiter",
        "arbiter__specialties",
        "profile__arbiter_profile"
    ),id=id)


    if not hasattr(user, "arbiter") or not hasattr(user, "profile") or not user:
        return Response(
            {"error": "اطلاعات داور کامل نیست"},
            status=status.HTTP_404_NOT_FOUND
        )
    try:
        profile=user.profile
        arbiter=user.arbiter
        arbiter.canonical = arbiter.get_canonical_url()
        arbiter_info=profile.arbiter_profile
     

        data={
            'number':user.number,
            'status':user.status,
            'specialties':arbiter.specialties.name,
            'national_id':profile.national_id,
            'license_number':arbiter.license_number,
            'rating':arbiter.rating,'profile':profile.gender,
            'address':profile.address,'bio':profile.bio,
            'birthday':profile.birthday,
            'office_address':arbiter_info.office_address,
            'visit_price':arbiter_info.visit_price,
            'postal_code':arbiter_info.postal_code,
            'seo':arbiter.get_seo_data(),
            'structured_data':arbiter.get_structured_data()
        }
      

        return Response({'data':data},status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'errors':'اطلاعات پروفایل داور هنوز کامل نشده'},status=status.HTTP_404_NOT_FOUND)
    


@api_view('GET')
def GetArbiterSchadule(request,id,date):
    try:
        arbiter = Arbiter.objects.get(id=id)
    except Arbiter.DoesNotExist:
        return Response("داور مورد نظر پیدا نشد", status=status.HTTP_404_NOT_FOUND)
    

    try:
        converted_date = jdatetime.datetime.strptime(date, '%Y/%m/%d').togregorian().date()
    except ValueError:
        return Response(  {"detail":"فرمت تاریخ معتبر نیست"}, status=status.HTTP_400_BAD_REQUEST)
    
    slots=[]
    day_number=GetDayNumber(date)

    if(isHoliday(date)):
        return Response( {"detail": "این تاریخ تعطیل است"},status=status.HTTP_404_NOT_FOUND)

    try:
        arbiter_schedule = ArbiterSchadule.objects.get(
            day_of_week=day_number,
            arbiter=arbiter
        )
    except ArbiterSchadule.DoesNotExist:
        return Response(
            {"detail": "در این روز از هفته داور حضور ندارد"},
            status=404
        )
    

    
 
    slots=generate_hours(arbiter_schedule.strat_time,arbiter_schedule.end_time,arbiter.slot_duration)

    reserved_times = set(
    Reseveration.objects.filter(
        arbiter=arbiter,
        date=converted_date,
        ).values_list('strat_time', flat=True)
    )
    if(len(reserved_times)==len(slots)):
        return Response({"detail":'وقتی برای امروز وجود ندارد'},status=status.HTTP_404_NOT_FOUND)

    selected_slots=[]
    for start,end in slots:
        if start in reserved_times:
            selected_slots.append({
                "start": start.strftime('%H:%M'),
                "end": end.strftime('%H:%M'),
                "status": "not_free"
            })
        else:
            selected_slots.append({
               "start": start.strftime('%H:%M'),
                "end": end.strftime('%H:%M'),
                "status": "free"
            })


    return Response(selected_slots, status=status.HTTP_200_OK)

 

@api_view('POST')
@permission_classes([IsClient])
def GetReseveration(request,id):  
    date=request.data.get('date')
    strat_time=request.data.get('start_time')
 
    try:
        arbiter = Arbiter.objects.get(id=id)
    except Arbiter.DoesNotExist:
        return Response("داور مورد نظر پیدا نشد", status=status.HTTP_404_NOT_FOUND)
    

    try:
        converted_date = jdatetime.datetime.strptime(date, '%Y/%m/%d').togregorian().date()
    except ValueError:
        return Response(  {"detail":"فرمت تاریخ معتبر نیست"}, status=status.HTTP_400_BAD_REQUEST)
    
    slots=[]
    day_number=GetDayNumber(date)

    if(isHoliday(date)):
        return Response( {"detail": "این تاریخ تعطیل است"},status=status.HTTP_404_NOT_FOUND)

    try:
        arbiter_schedule = ArbiterSchadule.objects.get(
            day_of_week=day_number,
            arbiter=arbiter
        )
    except ArbiterSchadule.DoesNotExist:
        return Response(
            {"detail": "در این روز از هفته داور حضور ندارد"},
            status=404
        )
    

    
 
    slots=generate_hours(arbiter_schedule.strat_time,arbiter_schedule.end_time,arbiter.slot_duration)

    reserved_times = set(
    Reseveration.objects.filter(
        arbiter=arbiter,
        date=converted_date,
        ).values_list('strat_time', flat=True)
    )
    if(len(reserved_times)==len(slots)):
        return Response({"detail":'وقتی برای امروز وجود ندارد'},status=status.HTTP_404_NOT_FOUND)

    selected_slots=[]
    for start,end in slots:
        if start not in reserved_times:
            selected_slots.append({
                "start": start.strftime('%H:%M'),
                "end": end.strftime('%H:%M'),
                "status": "not_free"
            })
    
    is_valid_slot = any(s[0] == converted_date for s in slots)
    if not is_valid_slot:
        return Response({"detail": "این زمان در ساعات کاری داور نیست"}, status=status.HTTP_400_BAD_REQUEST)
    

    try:
        with transaction.atomic():
            reserve=Reseveration.objects.create(arbiter=arbiter,strat_time=strat_time,date=converted_date,status='booked')

            user_reserve=UserReseveration.objects.create(user=request.user,reserve=reserve)


            return Response({'detail':'وقت مشاوره شما با موقیت ثبت شد'})
    except Exception:
        return Response({'error':"خطا  سرور لطفن بعدن دوباره امتحان کنید"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    