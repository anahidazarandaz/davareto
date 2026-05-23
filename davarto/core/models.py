from django.db import models

# Create your models here.


class SeoMixin(models.Model):
    ROBOTS_CHOICES = [
        ("index, follow", "Index & Follow"),
        ("noindex, follow", "No-Index & Follow"),
        ("noindex, nofollow", "No-Index & No-Follow")
    ]
   
    seo_title = models.CharField(max_length=100, blank=True, null=True, verbose_name="عنوان سئو")
    seo_description=models.TextField(max_length=300, blank=True, null=True)
    canonical=models.TextField( blank=True, null=True)
    robots=models.CharField(choices=ROBOTS_CHOICES, default="index, follow")
    og_title=models.CharField(max_length=100, blank=True, null=True)
    og_description=models.TextField( blank=True, null=True)
    og_image = models.ImageField(
    upload_to='seo/og/',
    null=True,
    blank=True
    )
    keywords=models.CharField(max_length=100, blank=True, null=True)


    def get_meta_og_title(self):
        return self.og_title or self.seo_title

    def get_meta_og_description(self):
        if self.og_description:
            return self.og_description
        if(self.seo_description):
            return self.seo_description

    class Meta:
        abstract = True


    def get_seo_data(self):
        return    {
        "title": self.seo_title,
        "description":  self.seo_description,
        "canonical":self.canonical,
        "robots":  self.robots,
        "og_title": self.og_title,
        "og_description": self.og_description,
        "og_image":  self.og_image,
        }
    




class IranHodyady(models.Model):
    WEEK_CHOICES=[
        ( 0 ,'شنبه'),
        ( 1, 'یکشنبه'),
        ( 2, 'دوشنبه'),
        ( 3,'سه شنبه'),
        ( 4, "چهارشنبه"),
        ( 5, "پنج شنبه"),
        ( 6,"جمعه"),
    ]
    date=models.DateField(unique=True)
    # date=models.jDateField(unique=True)
    week_of_day=models.SmallIntegerField(choices=WEEK_CHOICES,null=True,blank=True)
    resson=models.CharField(null=True,blank=True)