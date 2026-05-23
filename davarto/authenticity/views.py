from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view,permission_classes
from .models import MobileRegister
from random import randint
from django.utils.timezone import now
from kavenegar import *
from .models import User,UserProfile
from django.contrib.auth.hashers import make_password
import django.contrib.auth.password_validation as validator
from django.core.exceptions import ValidationError
from django.db import transaction
import logging
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import ArbiterSerializer
from arbiter.models import Arbiter,ArbiterProfile,ArbiterConfigration
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .permissions import IsAdmin 
import re
from arbiter.models import Specialty
from arbiter.utils import generate_uniqe_slug



 
logger = logging.getLogger(__name__)

# Create your views here.

 
@api_view(['POST'])
def createMobileOtp(request):

    phone_number = request.data.get('number')

    if not phone_number:
        return Response({'errors':'شماره موبایل الزامی است'},status=status.HTTP_400_BAD_REQUEST)

    if not re.match(r'^09\d{9}$', phone_number):
        return Response(
            {'errors':'فرمت شماره موبایل اشتباه است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(number=phone_number).exists():
        return Response(
            {'errors':"شما قبلاً ثبت نام کرده‌اید"},
            status=status.HTTP_409_CONFLICT
        )

    last_otp = MobileRegister.objects.filter(
        number=phone_number
    ).order_by('-created_at').first()

    if last_otp and not last_otp.is_expired():
        return Response(
            {'errors':"لطفاً ۲ دقیقه صبر کنید"},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )

    code = str(randint(100000,999999))

    otp = MobileRegister.objects.create(
        number=phone_number,
        register_code=code,
        purpose='signup'
    )
    try:
        api = KavenegarAPI('5A45304C7A4F6C484C35314D4F67494871786179676972462F6B316B7458534D354E7A4D6E76547A4561303D')
        params = { 'sender' : '2000660110', 'receptor': phone_number , 'message' : f"کاربر عزیز داور تو سلام \n {otp.register_code} کد تایید شما  \n\n  لطفن این کد را در اختیار دیگران قرار ندهید" }
        response = api.sms_send(params)
    except Exception as e:
         return Response({'errors': 'خطا در ارسال پیامک'}, status=500)
    return Response(
        {
            'message': 'کد تایید برای بازیابی رمز عبور ارسال شد',
            'number': phone_number,
            'otp_id': otp.register_code,
        },
        status=status.HTTP_201_CREATED
    )

 
@api_view(['POST'])
def OtpConfirmation(request):
    number = request.data.get('number')
    code = request.data.get('code')

    if not number or not code:
        return Response(
            {'errors': 'شماره موبایل و کد تایید الزامی است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    otp = MobileRegister.objects.filter(number=number,purpose='signup').order_by('-created_at').first()

    if not otp:
        return Response(
            {'errors': "ابتدا درخواست کد تایید بدهید"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.is_used:
        return Response(
            {'errors': "این کد قبلاً استفاده شده است"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.is_expired():
        return Response(
            {'errors': "کد تایید منقضی شده است (۵ دقیقه)"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.attempts >= 5:
        return Response(
            {'errors': "تعداد تلاش بیش از حد مجاز است. دوباره کد بگیرید"},
            status=status.HTTP_403_FORBIDDEN
        )

    if otp.register_code == code:
        otp.is_used = True
        otp.save(update_fields=["is_used"])

        return Response({'message': 'کد تایید شد ✅'})

    otp.attempts += 1
    otp.save(update_fields=["attempts"])

    remaining = 5 - otp.attempts

    return Response(
        {'errors': f"کد اشتباه است. {remaining} تلاش باقی مانده"},
        status=status.HTTP_400_BAD_REQUEST
    )


    


 
@api_view(['POST'])
def SignUp(request):
    number=request.data.get('number')
    username=request.data.get('username')
    password=request.data.get('password')
    password_confirm = request.data.get('password_confirm')
    national_id=request.data.get('national_id')
    
    
    if User.objects.filter(number=number).exists():
        return Response({'errors': "شما قبلاً ثبت نام کرده‌اید"}, status=status.HTTP_409_CONFLICT)

    if (not all([number,username,password,password_confirm])):
        return Response({"errors": "لطفاً تمام فیلدها را پر کنید"},status=status.HTTP_400_BAD_REQUEST)
    
    otp_recorde=MobileRegister.objects.filter(number=number,is_used=True).last()
    if (not otp_recorde):
        return Response({"errors":'ابتدا درخواست کد تایید دهید'},status=status.HTTP_400_BAD_REQUEST)
    
    if otp_recorde.is_expired():
        return Response({"errors":"کد تایید شما منقصی شده است"},status=status.HTTP_400_BAD_REQUEST)

    if(password!=password_confirm):
        return Response({'errors': "رمز عبور با تکرار آن مطابقت ندارد" },status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=username).exists():
        return Response({'errors':  "این نام کاربری قبلاً انتخاب شده است" },status=status.HTTP_409_CONFLICT)

    try:
        validator.validate_password(password)
    except ValidationError as e:
        return Response({'errors':list(e.messages)},status.HTTP_400_BAD_REQUEST)
    

  
    try:
        with transaction.atomic():
            user=User.objects.create(username=username,number=number,password=make_password(password) ,status="active")
            user_profile=UserProfile.objects.create(user=user,national_id=national_id)

        return Response({"message": "ثبت‌ نام با موفقیت انجام شد"}, status=status.HTTP_201_CREATED)
    except Exception as e:
        logger.error(f"SignUp error for number {number}: {e}", exc_info=True)
        return Response({'errors':"خطایی در هنگام ثبت نام کاربر رخ داده است "},status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['POST'])
def register_arbiter(request):
        number=request.POST.get('number')
        first_name=request.POST.get('first_name')
        last_name=request.POST.get('last_name')
        national_id=request.POST.get('national_id')
        license_number=request.data.get('license_number')
        license_image=request.FILES.get('license_image')
        national_card_front_image=request.FILES.get('national_card_front_image')
        national_card_back_image=request.FILES.get('national_card_back_image')
        
        if (not all([number,first_name,last_name,national_id,license_number,license_image,national_card_back_image,national_card_front_image])):
            return Response({"errors": "لطفاً تمام فیلدها را پر کنید"},status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(number=number).exists() or UserProfile.objects.filter(national_id=national_id).exists() :
            return Response({'errors': "شما قبلاً ثبت نام کرده‌اید"}, status=status.HTTP_409_CONFLICT)


        if Arbiter.objects.filter('license_number').exists():
            return Response({'errors':  "کاربری با این شماره داوری قبلن ثبت نام کرده "}, status=status.HTTP_409_CONFLICT)


        
        otp_recorde=MobileRegister.objects.filter(number=number,is_used=True).last()
        if (not otp_recorde):
            return Response({"errors":'ابتدا درخواست کد تایید دهید'},status=status.HTTP_400_BAD_REQUEST)
        
        try:
            arbiterConfigration=ArbiterConfigration.objects.create(number=number,first_name=first_name,last_name=last_name,
            natinal_id=national_id,license_number=license_number,licendse_image=license_image,national_card_front_image=national_card_front_image,
            national_card_back_image=national_card_back_image,status=0)
            return Response({"message":" بارگذاری شد"+last_name+"  "+first_name+"مدارک وکیل "},status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error("رخ داده"+number+"خطایی در باگذاری مدارک  داور با شماره ", exc_info=True)
            return Response({'errors':f"خطایی در هنگام بارگذاری مدارک  {str(e)}"},status.HTTP_500_INTERNAL_SERVER_ERROR)
    


@api_view(['POST'])
@permission_classes([IsAdmin])
def arbiter_license_configration(request,id):

    try:
        arbiter_configration = ArbiterConfigration.objects.get(id=id)
    except ArbiterConfigration.DoesNotExist:
        return Response({'errors':'مدرک مورد نظر وجود ندارد'})

    if arbiter_configration.status == 1:
        return Response({'errors':'این داور قبلا تایید شده است'})

    try:
        with transaction.atomic():

        
            user = User.objects.create(
                username=arbiter_configration.number,
                number=arbiter_configration.number,
                password=make_password(arbiter_configration.natinal_id),
                role='arbiter',
                first_name=arbiter_configration.first_name,
                last_name=arbiter_configration.last_name,
            )

            ArbiterProfile.objects.create(
                user=user,
                national_id=arbiter_configration.natinal_id
            )

           

            serializer = ArbiterSerializer(
                data={
                    "license_number": arbiter_configration.license_number,
                    "license_image": arbiter_configration.licendse_image,
                    'national_card_back':arbiter_configration.national_card_front_image,
                    'national_card_front':arbiter_configration.national_card_back_image,
                    "rating":0,
                    'slug':generate_uniqe_slug(user.get_full_name())
                }
            )


            serializer.is_valid(raise_exception=True)
            serializer.save(user=user)
          
            arbiter_configration.status = 1
            arbiter_configration.save()
            return Response(
                    {"message": "ثبت‌نام با موفقیت انجام شد"},
                    status=status.HTTP_201_CREATED
                )

    except Exception as e:
        logger.error(
            f"Arbiter signUp error for number {arbiter_configration.number}: {e}",
            exc_info=True
        )
      
        return Response(
            {'errors':f"خطایی در هنگام ثبت نام کاربر رخ داده است  {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )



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
    
   
    html_content = render_to_string('contactus/daari_request_email.html', {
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
        to=['davartoadmin@gmail.com','azarandaz1@gmail.com'],
        reply_to=[email],
    )
    email_obj.content_subtype = 'html'
    email_obj.send(fail_silently=False)
    
    return Response({'message': 'ایمیل با موفقیت ارسال شد.'}, status=status.HTTP_200_OK)



 
 
@api_view(['POST'])
def forgetPassword(request):
    number = request.data.get('number')

    if not number:
        return Response(
            {'errors': 'شماره موبایل الزامی است'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not re.match(r'^09\d{9}$', number):
        return Response(
            {'errors':'فرمت شماره موبایل اشتباه است'},
            status=status.HTTP_400_BAD_REQUEST
        )


    try:
        user = User.objects.get(number=number)
    except User.DoesNotExist:
        return Response(
            {'errors': 'شما با این شماره در سایت ثبت نام نکرده‌اید'},
            status=status.HTTP_404_NOT_FOUND
        )

    otp = MobileRegister.objects.create(
        number=number,
        register_code=str(randint(100000, 999999)),
        purpose='reset_password'
    )
    try:
        api = KavenegarAPI('5A45304C7A4F6C484C35314D4F67494871786179676972462F6B316B7458534D354E7A4D6E76547A4561303D')
        params = { 'sender' : '2000660110', 'receptor': number , 'message' : f"کاربر عزیز داور تو سلام \n {otp.register_code} کد تایید شما  \n\n  لطفن این کد را در اختیار دیگران قرار ندهید" }
        response = api.sms_send(params)
    except Exception as e:
         return Response({'errors': 'خطا در ارسال پیامک'}, status=500)
    return Response(
        {
            'message': 'کد تایید برای بازیابی رمز عبور ارسال شد',
            'number': number,
            'otp': otp.register_code,
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
def ForgetPasswordOtpConfirmation(request):
    number = request.data.get('number')
    code = request.data.get('code')

    if not number or not code:
        return Response(
            {'errors': 'شماره موبایل و کد تایید الزامی است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    otp = MobileRegister.objects.filter(
        number=number,
        purpose='reset_password'
    ).order_by('-created_at').first()

    if not otp:
        return Response(
            {'errors': 'ابتدا درخواست کد تایید بدهید'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.is_used:
        return Response(
            {'errors': 'این کد قبلاً استفاده شده است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.is_expired():
        return Response(
            {'errors': 'کد تایید منقضی شده است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if otp.attempts >= 5:
        return Response(
            {'errors': 'تعداد تلاش بیش از حد مجاز است. دوباره کد بگیرید'},
            status=status.HTTP_403_FORBIDDEN
        )

    if otp.register_code == str(code):
        otp.is_used = True
        otp.save(update_fields=['is_used'])

        return Response(
            {'message': 'کد تایید شد ✅'},
            status=status.HTTP_200_OK
        )

    otp.attempts += 1
    otp.save(update_fields=['attempts'])

    remaining = 5 - otp.attempts

    return Response(
        {'errors': f'کد اشتباه است. {remaining} تلاش باقی مانده'},
        status=status.HTTP_400_BAD_REQUEST
    )





 
@api_view(['POST'])
def UserUpdatePassword(request):
    number = request.data.get('number')
    password = request.data.get('password')
    confirm_password = request.data.get('confirm_password')

    if not number or not password or not confirm_password:
        return Response(
            {'errors': 'شماره موبایل، رمز عبور و تکرار رمز عبور الزامی است'},
            status=status.HTTP_400_BAD_REQUEST
        )

    otp = MobileRegister.objects.filter(
        number=number,
        purpose='reset_password',
        is_used=True
    ).order_by('-created_at').first()

    if not otp:
        return Response(
            {'error': 'ابتدا کد تایید را تأیید کنید'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # if otp.is_expired():
    #     return Response(
    #         {'error': 'مهلت استفاده از کد تایید به پایان رسیده است'},
    #         status=status.HTTP_400_BAD_REQUEST
    #     )

    try:
        user = User.objects.get(number=number)
    except User.DoesNotExist:
        return Response(
            {'error': 'شما ثبت نام نکرده‌اید'},
            status=status.HTTP_404_NOT_FOUeND
        )

    if password != confirm_password:
        return Response(
            {'error': 'رمز عبور با تکرار آن مطابقت ندارد'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        validator.validate_password(password, user=user)
        user.password = make_password(password)
        user.save(update_fields=['password'])

        return Response(
            {'message': 'رمز عبور با موفقیت به‌روزرسانی شد'},
            status=status.HTTP_200_OK
        )

    except ValidationError as e:
        return Response(
            {'errors': list(e.messages)},
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception:
        return Response(
            {'errors': 'خطا در به‌روزرسانی رمز عبور کاربر'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )






@api_view(['POST'])
 
def ArbiterUpdatePassword(request,id):
    number = request.data.get('number')
    password = request.data.get('password')
    confirm_password = request.data.get('confirm_password')

    user=User.objects.get(id=id)

    if(user.DoesNotExist):
        return Response({'error':'کاربر مرود نظر یافت نشد'},status=status.HTTP_404_NOT_FOUND)
  
    if(password!=confirm_password):
        return Response({'error':"پسورد ها مطابقت ندارند "},status=status.HTTP_400)


    


# api = KavenegarAPI('4A6E4A47376A76395A6C36754F7477327262755050546D59474963487877645067526D627777453834384D3D')
# params = { 'sender' : '2000660110', 'receptor': '09132417217', 'message' :'.وب سرویس پیام کوتاه کاوه نگار' }
# response = api.sms_send(params)
 


 