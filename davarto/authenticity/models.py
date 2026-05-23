from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta
from django.core.validators import RegexValidator
import re


# Create your models here.

 
    

class User(AbstractUser):
    STATUS_CHOICES = [
        ('active', 'فعال'),
        ('deactive', 'غیرفعال'),
        ('pending','در حال برسی')
    ]
    
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('arbiter', 'Arbiter'),
        ('client', 'Client'),
    )

    number = models.CharField(
        max_length=11, 
        verbose_name='شماره موبایل', 
        unique=True,
        help_text='شماره موبایل باید ۱۱ رقم باشد (مثلا ۰۹۱۲۳۴۵۶۷۸۹)'
    )  
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active', verbose_name='وضعیت')    
    soft_deleted = models.BooleanField(default=False) 
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')  
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='client'
    )
 
    def __str__(self):
        return self.username
    
    def phone_number_clean(self):
       return re.match(r'^09\d{9}$', self.number)
    
    def get_full_name(self):

        return self.first_name+" " +self.last_name if (self.first_name or self.last_name) else ""



class MobileRegister(models.Model):
    
    PURPOSE_CHOICES = (
        ('signup','signup'),
        ('reset_password','reset_password')
    )


    number=models.CharField(max_length=11,verbose_name='شماره موبایل',null=False,unique=False)
    register_code = models.CharField(max_length=6, verbose_name='کد تایید')
    attempts=models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    purpose = models.CharField(
        max_length=20,
        choices=PURPOSE_CHOICES,
        default='signup'
    )

    def is_valid_format(self):
        return self.number.startswith('09') and len(self.number)==11
    def __str__(self):
        return f"{self.number} - {self.register_code}"
    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=2)


class UserProfile(models.Model):
    GENDER_CHOICES=(
        ('0','male'),
        ('1','female')
    )
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        null=True,blank=True
    )

    national_id = models.CharField(max_length=10, unique=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='0')
    address = models.TextField(null=True, blank=True)
    city = models.CharField(max_length=200,null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    birthday = models.DateField(null=True, blank=True)
    avatar_url=models.ImageField(
    upload_to='documnets/arbiter/profile/',
    verbose_name="عکس پروفایل داور",
    null=True
    )
    soft_deleted = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')  


    def __str__(self):
        return f"{self.user.username} profile"

