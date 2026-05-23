from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static
from .views import *
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


urlpatterns=[
    path('otp/',createMobileOtp ,name='create_mobile_otp'),
    path('otp/verify/',OtpConfirmation ,name='mobile-otp-configration'),
    path('register/',register_arbiter,name='register_arbiter'),
    path('email/',ContactUsEmail,name="ContactUsEmail"),
    path('confirm/<int:id>/',arbiter_license_configration,name='arbiter_license_configration'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('forget/',forgetPassword,name="forgetPassword"),
    path('forget/configration',ForgetPasswordOtpConfirmation,name="ForgetPasswordOtpConfirmation"),
    path('update/password',UserUpdatePassword,name='UserUpdatePassword')

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)