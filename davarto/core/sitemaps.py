from django.contrib.sitemaps import Sitemap
from arbiter.models import Arbiter



class ArbiterSiteMap(Sitemap):

    changefreq = "weekly"
    priority = 0.9



    def items(self):
        return Arbiter.objects.filter(status='verified')
    def lastmod(self,obj):
        return obj.updated_at
    def location(self, obj):
        return  obj.get_canonical_url()