sifarisler = []

zal_qiymetleri = {
    "Standart": 5,
    "Vip": 10,
    "IMAX": 15
}

def create_ticket(name, filmname, *seats, hall = "Standart", **services):
    if hall in zal_qiymetleri:
        oturacaq_qiymeti = zal_qiymetleri[hall]
    else:
        oturacaq_qiymeti = 5

    oturacaq_sayi = len(seats)

    total_mebleg = oturacaq_qiymeti * oturacaq_sayi

    yeni_sifaris = {
        "ad": name,
        "filmin adi": filmname,
        "oturacaq": seats,
        "zal": hall,
        "servisler": services,
        "mebleg": total_mebleg,
    }
    sifarisler.append(yeni_sifaris)

    print("Yeni sifarisiniz ugurla yaradildi")


def sifaris_yarat():
    name = input("Adinizi daxil edin: ")
    filmname = input("Filmin adini daxil edin: ")
    hall = input("Zal secin: ")
    if hall == "":
        hall = "Standart"
    seat_sayi = input("Oturacaq sayini daxil edin: ")
    seat_sayi = int(seat_sayi)
    seats = []
    i = 1
    while i <= seat_sayi:
        yer = input(f"{i}-ci oturacaq")
        seats.append(yer)
        i = i + 1
    print(seats)
    services = {}
    drink = input("Secdiyniz ickini daxil edin: ").strip()
    if drink != "":
        services["drink"] = drink
    popcorn = input("Popcorn (True/False): ").strip().lower()
    services["popcorn"] = popcorn == "true"

    create_ticket(name, filmname, *seats, hall=hall, **services)

def sifaris_et():
    if not sifarisler:
        print("Heç bir sifariş yoxdur.")
        return

    for order in sifarisler:
        print("------ Sifariş ------")
        print(f"Müştəri        : {order['ad']}")
        print(f"Film           : {order['filmin adi']}")
        print(f"Zal            : {order['zal']}")
        print(f"Oturacaqlar    : {order['oturacaq']}")
        print(f"Əlavə xidmətlər: {order['servisler']}")
        print(f"Yekun məbləğ   : {order['mebleg']} AZN")
        print("---------------------")


def menyu_gorset():
    print("===== Cinema Ticket Booking =====")
    print("1. Yeni sifariş yarat")
    print("2. Bütün sifarişləri göstər")
    print("3. Çıxış")


def main():
    while True:
        menyu_gorset()
        secim = input("Seçiminiz: ").strip()

        if secim == "1":
            sifaris_yarat()
        elif secim == "2":
            sifaris_et()
        elif secim == "3":
            print("bye")
            break
        else:
            print("Zəhmət olmasa 1-3 arasında rəqəm seçin.\n")


if __name__ == "__main__":
    main()






