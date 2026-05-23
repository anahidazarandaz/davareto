from django.utils.text import slugify
import jdatetime
from datetime import datetime, time, timedelta
from core.models import IranHodyady
 

def generate_uniqe_slug(model,value):
    slug=slugify(value)

    unique_slug=slug
    num=1
    while model.objects.filter(slug=unique_slug).exists():
        unique_slug = f"{slug}-{num}"
        num+=1
    return unique_slug


def generate_hours(start_time, end_time, minutes, date):
    slots = []

    start = datetime.combine(date, start_time)
    end = datetime.combine(date, end_time)

    while start < end:
        new_start = start + timedelta(minutes=minutes)
        if new_start <= end:
            slots.append((start.time(), new_start.time()))
        start = new_start

    return slots
             
 
def  get_next_jalali_days(i=7):
    today = jdatetime.date.today()

    next_7_day=[]

    for i in range(i):
        future_date = today + timedelta(days=i)

        if(IranHodyady.objects.get(date=future_date).DoesNotExist):
            next_7_day.append(
                {
                    'date_obj': future_date,                    
                    'formatted': future_date.strftime("%Y/%m/%d"),  
                    'day_name': future_date.strftime("%A"), 
                    'day_number': future_date.day               
                }
            )

    return next_7_day



def genrate_ours(start_time,end_time,minutes):
    hour_list=[]

    if end_time<start_time:
        raise ValueError('زمان پایان از زمان شروع کمتر است')
    
    
    start = timedelta(hours=start_time)   
    end = timedelta(hours=end_time)

    while start<end:
        new_start=start+timedelta(minutes=minutes) 
        hour_list.append(((start,new_start),'free'))
        start=new_start

    return hour_list




def GetDayNumber(g_date):
    return (g_date.weekday() + 2) % 7


def isHoliday(g_date):
    return IranHodyady.objects.filter(date=g_date).exists()


     