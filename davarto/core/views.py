from django.shortcuts import render
from  django.http import HttpResponse

# Create your views here.

def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Allow: /arbiter/",
        "Disallow: /admin/",
        "Disallow: /otp/",
        "Disallow: /otp/verify/",
        "Disallow: /register/",
        "Disallow: /token/refresh/",
        "Disallow: /forget/configration/",
        "Disallow: /forget/",
        "Disallow: /update/password",
        "Disallow: /core/",
        "Sitemap: https://yourdomain.com/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")