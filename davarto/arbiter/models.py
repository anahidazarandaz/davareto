from django.db import models
from authenticity.models import User,UserProfile
from core.models import SeoMixin
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from random import random
import datetime

# Create your models here.

 



class Specialty(SeoMixin,models.Model):  
    name = models.CharField(max_length=100, verbose_name="عنوان تخصص")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    soft_deleted = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')  


    def get_meta_seo_title(self):
        if self.seo_title:
            return self.seo_title
        return f"بهترین داوران در حوزه {self.name} | داورتو"    

        
    def get_meta_seo_description(self):
        if self.seo_description:
            return self.seo_description
        
        return f"مشاهده لیست، رزومه و سوابق بهترین داوران متخصص در حوزه {self.name}. انتخاب داور معتبر در سامانه داورتو."    
 
 
    def get_structured_data(self):
        return {
            "@context": "https://schema.org",
            "@type": "Service",
            "serviceType": f"داوری در حوزه {self.name}",
            "provider": {
                "@type": "Organization",
                "name": "داورتو"
            },
            "description": self.description or self.seo_description,
        }
    
     

    def __str__(self):
        return self.name

class Arbiter(SeoMixin,models.Model):
    RATING_CHOICES = [
        (0, 'مشخص نشده'),
        (1, 'پایه 1'),
        (2, 'پایه 2'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'در انتظار تایید'),
        ('verified', 'تایید شده'),
        ('rejected', 'رد شده'),
        ('suspended', 'تعلیق شده'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='arbiter')
    specialties= models.ForeignKey(Specialty, on_delete=models.SET_NULL, related_name='arbiters', null=True, blank=True)  


    license_number = models.CharField(max_length=20, unique=True)
    license_image = models.ImageField(upload_to='documnets/arbiter/licenses/',null=True,blank=True)
    
    national_card_front = models.ImageField(upload_to='documnets/arbiter/national_card_front/',null=True,blank=True)
    national_card_back = models.ImageField(upload_to='documnets/arbiter/national_card_back/',null=True,blank=True)

    sulg=models.SlugField(unique=True,null=False)
    
    rating = models.SmallIntegerField(choices=RATING_CHOICES, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    resume_file = models.FileField(upload_to='documents/arbiter/resumes/', null=True, blank=True, verbose_name="فایل رزومه")
 
    soft_deleted = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')  
    slot_duration = models.PositiveSmallIntegerField(default=30)


    auto_create_schema = True 
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.license_number})"
    
    def get_meta_seo_title(self):
        if self.seo_title:
            return self.seo_title
        spec_name = self.specialties.name if self.specialties else "حقوقی"
        full_name = self.user.get_full_name() or "داور ناشناس"
        return f"داور {spec_name} | {full_name} | داورتو"

        
    def get_meta_seo_description(self):
        if self.seo_description:
            return self.seo_description
        
        return  "حل کلیه مسائل حقوقی با داورتو هر ایرانی یک مشاور هر ایرانی یک راهنما"
    
     
    def get_structured_data(self):
        spec_name = self.specialties.name if self.specialties else "حقوقی"

        return {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": f"{self.user.first_name} {self.user.last_name}",  
            "jobTitle": f"داور {spec_name}",
            "description": self.seo_description or self.user.profile.bio[:160],  
            "image": self.user.profile.avatar_url if self.user.profile.avatar_url else None,
            # "aggregateRating": {
            #     "@type": "AggregateRating",
            #     "ratingValue": self.average_rating,  
            #     "reviewCount": self.comments_count   
            # }
        }
    

    def get_canonical_url(self):
        specialty = self.specialties.name
        city = self.user.profile.city

        return f"https://davareto.ir/arbiters/{self.user.id}/{slugify(specialty.name if specialty else '')}/{slugify(city.name if city else '')}/{slugify(self.slug or self.user.get_full_name())}"

    




 

class ArbiterProfile(models.Model):
    profile = models.OneToOneField(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='arbiter_profile'
    )
    office_address = models.TextField()
    years_of_experience = models.IntegerField(null=True)
    visit_price = models.BigIntegerField(default=0)
    postal_code = models.CharField(max_length=10, null=True, blank=True)

    soft_deleted = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')  


    def __str__(self):
        return f"{self.profile.user.username} arbiter profile"
 

  


class ArbiterConfigration(models.Model):
    STATUSE=[
        (0, "تایید نشده"),
        (1,   "تایید شده"),
    ]
    number=models.CharField(unique=True,null=False)
    first_name=models.CharField(max_length=200,null=False)
    last_name=models.CharField(max_length=200,null=False)

    natinal_id=models.CharField(max_length=10)

    license_number=models.CharField(max_length=10 ,null=False,unique=True)
    licendse_image=models.ImageField(null=True,blank=True,upload_to='documnets/configration/licenses/')
    national_card_front_image = models.ImageField(
    upload_to='documnets/configration/national_cards/front/',
    verbose_name='تصویر روی کارت ملی'
    )
    national_card_back_image = models.ImageField(
    upload_to='documnets/configration/national_card/front/',
    verbose_name='تصویر پشت کارت ملی'
    )
    status=models.SmallIntegerField(choices=STATUSE,default=0)




class ArbiterSchadule(models.Model):
    WEEK_CHOICES=[
        ( 0 ,'شنبه'),
        ( 1, 'یکشنبه'),
        ( 2, 'دوشنبه'),
        ( 3,'سه شنبه'),
        ( 4, "چهارشنبه"),
        ( 5, "پنج شنبه"),
        ( 6,"جمعه"),
    ]
    day_of_week =models.IntegerField(choices=WEEK_CHOICES)
    strat_time=models.TimeField(verbose_name='زمان شروع',null=False)
    end_time=models.TimeField(verbose_name='زمان پایان',null=False)
    arbiter=models.ForeignKey(Arbiter,on_delete=models.CASCADE,related_name='working_hours',null=False)


    class Meta:
        unique_together = ('arbiter', 'day_of_week')




class Reseveration(models.Model):
    STATUSES=[
        ('booked', 'رزرو شده'),
        ('leave', 'مرخصی/تعطیلات'),
        ('meeting', 'جلسه کاری'),
        ('undeclared', 'مشخص نشده'),
    ]

    arbiter=models.ForeignKey(Arbiter,on_delete=models.CASCADE,related_name='reseve_time')
    strat_time=models.TimeField(verbose_name='زمان شروع',null=False)
    date=models.DateField(verbose_name='تاریخ',null=False)
    status=models.CharField(choices=STATUSES,default='undeclared',    max_length=20)

    def get_reservation_hour(self):
        start_dt = datetime.combine(self.date, self.strat_time)
        end_dt = start_dt + self.arbiter.slot_duration
        return (start_dt.time(), end_dt.time())
    
    class Meta:
        unique_together = ('arbiter', 'date', 'strat_time')


class UserReseveration(models.Model):
    STATUSES=[
        (0,'notheld'),
        (1,'held')
        (2,'canceled')

    ]
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='Consultation_time')
    reserve=models.ForeignKey(Reseveration,on_delete=models.CASCADE,related_name='Consultation_ detail')
    case=models.FileField()
    status=models.SmallIntegerField (choices=STATUSES,default=0)




# class ArbiterUnavailability(models.Model):
#     STATUSES=[
#         ('booked', 'رزرو شده'),
#         ('leave', 'مرخصی/تعطیلات'),
#         ('meeting', 'جلسه کاری'),
#         ('undeclared', 'مشخص نشده'),
#     ]
#     date=models.DateField(verbose_name='تاریخ',null=False)
#     start_time=models.TimeField(verbose_name='زمان شروع',null=False,blank=True)
#     end_time=models.TimeField(verbose_name='زمان پایان',null=False,blank=True)
#     arbiter=models.ForeignKey(Arbiter,on_delete=models.CASCADE,related_name='unavailabilities',null=False)
#     reason = models.CharField(max_length=255, blank=True, null=True, verbose_name='علت (مرخصی، جلسه و ...)')
#     status=models.CharField(choices=STATUSES,default='undeclared',    max_length=20,)
#     soft_deleted=models.BooleanField(default=False)
#     all_day=models.BooleanField(default=True)

#     class Meta:
#         unique_together = ('arbiter', 'date', 'start_time', 'end_time')

#     def clean(self):
#         if self.all_day:
#             self.start_time = None
#             self.end_time = None
#         else:
#             if not self.start_time or not self.end_time:
#                 raise ValidationError("برای مرخصی ساعتی، زمان شروع و پایان الزامی است.")
#             if self.end_time <= self.start_time:
#                 raise ValidationError("زمان پایان باید بعد از زمان شروع باشد.")


#     def save(self, *args, **kwargs):
#         if not self.all_day:
#             if self.end_time <= self.start_time:
#                 raise ValidationError("زمان پایان باید بعد از زمان شروع باشد.")
        
#         overLaps=ArbiterUnavailability.objects.filter(
#             date=self.date,
#             start_time__lt=self.end_time,
#             end_time__gt=self.start_time,
#             arbiter=self.arbiter,
#             soft_deleted=False
#         ).exclude(id=self.id)


#         if(overLaps.exists()):
#             raise ValueError("این بازه زمانی قبلاً ثبت شده است یا با رکورد دیگری هم‌پوشانی دارد.")
        
#         super().save(*args, **kwargs)
 
