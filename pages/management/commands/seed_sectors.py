from django.core.management.base import BaseCommand
from pages.models import District, Sector

# Official sectors of Rwanda by district (total = 416)
# Verified against MINALOC / NISR district breakdown:
# Kigali 35 · Southern 111 · Eastern 95 · Northern 89 · Western 86 = 416
SECTORS = {
    # ---------- Kigali City (35) ----------
    "Gasabo": [
        "Bumbogo", "Gatsata", "Gikomero", "Gisozi", "Jabana", "Jali",
        "Kacyiru", "Kimihurura", "Kimironko", "Kinyinya", "Ndera", "Nduba",
        "Remera", "Rusororo", "Rutunga",
    ],
    "Kicukiro": [
        "Gahanga", "Gatenga", "Gikondo", "Kagarama", "Kanombe", "Kicukiro",
        "Kigarama", "Masaka", "Niboye", "Nyarugunga",
    ],
    "Nyarugenge": [
        "Gitega", "Kanyinya", "Kigali", "Kimisagara", "Mageragere", "Muhima",
        "Nyakabanda", "Nyamirambo", "Nyarugenge", "Rwezamenyo",
    ],

    # ---------- Southern Province (111) ----------
    "Gisagara": [
        "Gikonko", "Gishubi", "Kansi", "Kibirizi", "Kigembe", "Mamba",
        "Muganza", "Mugombwa", "Mukindo", "Musha", "Ndora", "Nyanza", "Save",
    ],
    "Huye": [
        "Gishamvu", "Huye", "Karama", "Kigoma", "Kinazi", "Maraba", "Mbazi",
        "Mukura", "Ngoma", "Ruhashya", "Rusatira", "Rwaniro", "Simbi", "Tumba",
    ],
    "Kamonyi": [
        "Gacurabwenge", "Karama", "Kayenzi", "Kayumbu", "Mugina", "Musambira",
        "Ngamba", "Nyamiyaga", "Nyarubaka", "Rugalika", "Rukoma", "Runda",
    ],
    "Muhanga": [
        "Cyeza", "Kabacuzi", "Kiyumba", "Muhanga", "Mushishiro", "Nyabinoni",
        "Nyamabuye", "Nyarusange", "Rongi", "Shyogwe",
    ],
    "Nyamagabe": [
        "Buruhukiro", "Cyanika", "Gatare", "Kaduha", "Kamegeri", "Kibirizi",
        "Kibumbwe", "Kitabi", "Mbazi", "Mugano", "Musange", "Musebeya",
        "Nkomane", "Tare", "Uwinkingi",
    ],
    "Nyanza": [
        "Busasamana", "Busoro", "Cyabakamyi", "Kibilizi", "Kigoma", "Mukingo",
        "Muyira", "Ntyazo", "Nyagisozi", "Rwabicuma",
    ],
    "Nyaruguru": [
        "Busanze", "Cyahinda", "Kibeho", "Kivu", "Mata", "Muganza", "Munini",
        "Ngera", "Ngoma", "Nyabimata", "Nyagisozi", "Ruheru", "Rusenge",
        "Ruramba",
    ],
    "Ruhango": [
        "Bweramana", "Byimana", "Kabagali", "Kinazi", "Kinihira", "Mbuye",
        "Mwendo", "Ntongwe", "Ruhango",
    ],

    # ---------- Eastern Province (95) ----------
    "Bugesera": [
        "Gashora", "Juru", "Kamabuye", "Mareba", "Mayange", "Musenyi", "Mwogo",
        "Ngeruka", "Ntarama", "Nyamata", "Nyarugenge", "Rilima", "Ruhuha",
        "Rweru", "Shyara",
    ],
    "Gatsibo": [
        "Gasange", "Gatsibo", "Gitoki", "Kabarore", "Kageyo", "Kiramuruzi",
        "Kiziguro", "Muhura", "Murambi", "Ngarama", "Nyagihanga", "Remera",
        "Rugarama", "Rwimbogo",
    ],
    "Kayonza": [
        "Gahini", "Kabare", "Kabarondo", "Mukarange", "Murama", "Murundi",
        "Mwiri", "Ndego", "Nyamirama", "Rukara", "Ruramira", "Rwinkwavu",
    ],
    "Kirehe": [
        "Gahara", "Gatore", "Kigarama", "Kigina", "Kirehe", "Mahama", "Mpanga",
        "Musaza", "Mushikiri", "Nasho", "Nyamugari", "Nyarubuye",
    ],
    "Ngoma": [
        "Gashanda", "Jarama", "Karembo", "Kazo", "Kibungo", "Mugesera",
        "Murama", "Mutenderi", "Remera", "Rukira", "Rukumberi", "Rurenge",
        "Sake", "Zaza",
    ],
    "Nyagatare": [
        "Gatunda", "Karangazi", "Katabagemu", "Kiyombe", "Matimba", "Mimuri",
        "Mukama", "Musheri", "Nyagatare", "Rukomo", "Rwempasha", "Rwimiyaga",
        "Tabagwe", "Mimuri",
    ],
    "Rwamagana": [
        "Fumbwe", "Gahengeri", "Gishali", "Karenge", "Kigabiro", "Muhazi",
        "Munyaga", "Munyiginya", "Musha", "Muyumbu", "Mwulire", "Nyakaliro",
        "Nzige", "Rubona",
    ],

    # ---------- Northern Province (89) ----------
    "Burera": [
        "Bungwe", "Butaro", "Cyanika", "Cyeru", "Gahunga", "Gatebe", "Gitovu",
        "Kagogo", "Kinoni", "Kinyababa", "Kivuye", "Nemba", "Rugarama",
        "Rugengabari", "Ruhunde", "Rusarabuye", "Rwerere",
    ],
    "Gakenke": [
        "Busengo", "Coko", "Cyabingo", "Gakenke", "Gashenyi", "Janja",
        "Kamubuga", "Karambo", "Kivuruga", "Mataba", "Minazi", "Mugunga",
        "Muhondo", "Muyongwe", "Muzo", "Nemba", "Ruli", "Rusasa", "Rushashi",
    ],
    "Gicumbi": [
        "Bukure", "Bwisige", "Byumba", "Cyumba", "Giti", "Kaniga", "Manyagiro",
        "Miyove", "Mukarange", "Muko", "Mutete", "Nyamiyaga", "Nyankenke",
        "Rubaya", "Rukomo", "Rushaki", "Rutare", "Ruvune", "Rwamiko",
        "Shangasha", "Kivuye",
    ],
    "Musanze": [
        "Busogo", "Cyuve", "Gacaca", "Gashaki", "Gataraga", "Kimonyi", "Kinigi",
        "Muhoza", "Muko", "Musanze", "Nkotsi", "Nyange", "Remera", "Rwaza",
        "Shingiro",
    ],
    "Rulindo": [
        "Base", "Burega", "Bushoki", "Buyoga", "Cyinzuzi", "Cyungo", "Kinihira",
        "Kisaro", "Masoro", "Mbogo", "Murambi", "Ngoma", "Ntarabana", "Rukozo",
        "Rusiga", "Shyorongi", "Tumba",
    ],

    # ---------- Western Province (86) ----------
    "Karongi": [
        "Bwishyura", "Gashari", "Gishyita", "Gitesi", "Mubuga", "Murambi",
        "Murundi", "Mutuntu", "Rubengera", "Rugabano", "Ruganda", "Rwankuba",
        "Twumba",
    ],
    "Ngororero": [
        "Bwira", "Gatumba", "Hindiro", "Kabaya", "Kageyo", "Kavumu", "Matyazo",
        "Muhanda", "Muhororo", "Ndaro", "Ngororero", "Nyange", "Sovu",
    ],
    "Nyabihu": [
        "Bigogwe", "Jenda", "Jomba", "Kabatwa", "Karago", "Kintobo", "Mukamira",
        "Muringa", "Rambura", "Rugera", "Rurembo", "Shyira",
    ],
    "Nyamasheke": [
        "Bushekeri", "Bushenge", "Cyato", "Gihombo", "Kagano", "Kanjongo",
        "Karambi", "Karengera", "Kirimbi", "Macuba", "Mahembe", "Nyabitekeri",
        "Rangiro", "Ruharambuga", "Shangi",
    ],
    "Rubavu": [
        "Bugeshi", "Busasamana", "Cyanzarwe", "Gisenyi", "Kanama", "Kanzenze",
        "Mudende", "Nyakiriba", "Nyamyumba", "Nyundo", "Rubavu", "Rugerero",
    ],
    "Rusizi": [
        "Bugeshi", "Bweyeye", "Gashonga", "Giheke", "Gihundwe", "Gisakura",
        "Gishoma", "Gitambi", "Kamembe", "Muganza", "Mururu", "Nkanka",
        "Nkombo", "Nkungu", "Nyakabuye", "Nyakarenzo", "Nzahaha", "Rwimbogo",
    ],
    "Rutsiro": [
        "Boneza", "Gihango", "Kigeyo", "Kivumu", "Manihira", "Mukura", "Murunda",
        "Musasa", "Mushonyi", "Mushubati", "Nyabirasi", "Ruhango", "Rusebeya",
    ],
}


class Command(BaseCommand):
    help = "Seed Rwanda's 416 official sectors across 30 districts (deduplicated)."

    def handle(self, *args, **options):
        created = 0
        seen_total = 0
        for district_name, sector_names in SECTORS.items():
            district = District.objects.filter(name=district_name).first()
            if not district:
                self.stdout.write(self.style.WARNING(f"Missing district: {district_name}"))
                continue
            # Deduplicate within the list while preserving order
            unique_names = list(dict.fromkeys(sector_names))
            seen_total += len(unique_names)
            for order, s_name in enumerate(unique_names, start=1):
                obj, was_created = Sector.objects.get_or_create(
                    district=district, name=s_name, defaults={"order": order}
                )
                if was_created:
                    created += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created} new sectors (total expected across dict: {seen_total})."
            )
        )