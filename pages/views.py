from django.db.models import Max
from django.shortcuts import render
from learning.models import Course
from .models import Statistic, Distribution, Province, District, Sector, ReferralService

def _stats():
    """Return the landing-page statistic cards as a list."""
    out = []
    for s in Statistic.objects.all():
        # Format: 50,236 → "50,236" ; 97 → "97%" ; label passes through
        if s.suffix == "%":
            display = f"{int(s.value)}%"
        elif s.value >= 1000:
            display = f"{int(s.value):,}"
        else:
            display = f"{int(s.value)}"
        out.append({
            "key": s.key,
            "display": display,
            "label": s.label,
        })
    return out


def home(request):
    return render(request, "pages/home.html", {
        "stats": _stats()[:3],   # the three headline numbers
    })


def about(request):
    return render(request, "pages/about.html")


def how_it_works(request):
    return render(request, "pages/how.html")


def resources(request):
    faqs = [
        ("What is Article 156?",
         "As reported, couples separating before completing five years of living together "
         "may not share property equally; courts can consider each party’s contribution."),
        ("Which matrimonial regimes exist?",
         "Community of property, limited community and separation of property."),
        ("What are Abunzi?",
         "Community mediators who help families settle disputes early."),
        ("Is bondU legal advice?",
         "No. It is legal education. For your case, consult a legal professional."),
    ]
    glossary = [
        ("Community of property", "Spouses hold assets acquired in marriage jointly."),
        ("CRVS", "Civil Registration and Vital Statistics."),
        ("MIGEPROF", "Ministry of Gender and Family Promotion."),
        ("MINIJUST", "Ministry of Justice."),
        ("Abunzi", "Community mediators recognised under Rwandan law."),
    ]
    return render(request, "pages/resources.html", {
        "faqs": faqs,
        "glossary": glossary,
    })


def contact(request):
    return render(request, "pages/contact.html")


def referral(request):
    provinces = Province.objects.all()
    province_code = request.GET.get("p")
    if not province_code and provinces:
        province_code = provinces[0].code

    districts = District.objects.filter(province__code=province_code) if province_code else []
    district_id = request.GET.get("d")
    if not district_id and districts:
        district_id = str(districts[0].pk)

    district = District.objects.filter(pk=district_id).select_related("province").first() if district_id else None
    sectors = district.sectors.all() if district else []
    services = ReferralService.objects.filter(district=district).select_related("sector") if district else []

    return render(request, "pages/referral.html", {
        "provinces": provinces,
        "province_code": province_code,
        "districts": districts,
        "district": district,
        "sectors": sectors,
        "services": services,
    })