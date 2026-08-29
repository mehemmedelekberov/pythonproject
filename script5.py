def string_analizi():
    metn = input("\nmetn daxil edin: ")

    boyuk = metn.upper()
    kicik = metn.lower()

    print(f"\nMetn: {metn}")
    print(f"simvol sayi: {len(metn)}")
    if len(metn) > 0:
        print(f"ilk simvol: {metn[0]}")
        print(f"son simvol: {metn[-1]}")
    else:
        print(f"ilk simvol: (YOXDUR)")
        print(f"son simvol: (YOXDUR")
    print(f"Boyuk herflerle: {boyuk}")
    print(f"Kicik herflerle: {kicik}")
    print(f"id(): {id(metn)}")


def string_deyisiklik_testi():
    metn = input("\nmetn daxil edin: ")
    print(f"\nilkin metn: {metn}")
    print(f"ilkin id: {id(metn)}")

    emeliyyatlar = ("upper, lower, replace, capitalize")

    cari = metn

    for emeliyyat in emeliyyatlar:
        evvelki_id = id(cari)

        if emeliyyat == "upper":
            netice = cari.upper()
        elif emeliyyat == "lower":
            netice = cari.lower()
        elif emeliyyat == "replace":
            if len(cari) > 0:
                netice = cari.replace(cari[0], "0")
            else:
                netice = cari
        else:
            netice = cari.capitalize()

        sonraki_id = id(netice)

        print(f"\n~~~ {emeliyyat}() ~~~")
        print(f"evvelki deyer: {cari},  id: {id(evvelki_id)}")
        print(f"son deyer: {netice},  id: {id(sonraki_id)}")

        if evvelki_id == sonraki_id:
            print("id deyismedi")
        else:
            ("id deyisdi yeni obyekt yaradildi")

        cari = netice
        print("\n izah : stringler immutable oldugu ucun her emeliyyat"
              "kohne stringi deyismir eksine yeni bir obyekt yaradir buna"
              "gorede her emeliyyatdan sonra id ferqli olur"
              )

def equality_and_identity():
    soz1 = input("\nilk sozu daxil edin: ")
    soz2 = input("ikinci sozu daxil edin: ")
    id1 = id(soz1)
    id2 = id(soz2)
    beraberdir = soz1 == soz2
    eynidir = id1 is id2
    print(f"ilk soz: {soz1}")
    print(f"ikinci soz: {soz2}")
    print(f"soz1 == soz2: {beraberdir}")
    print(f"soz1 is soz2: {eynidir}")
    if beraberdir and eynidir:
        print("sozlerin mezmunu ve id'leri eynidir")
    elif beraberdir and not eynidir:
        print("sozler mezmunca eynidir ancaq id'leri eyni deyil")
    else:
        print("sozlerin mezmunu ve id'leri eyni deyil")
def unicode_analizi():
    simvol = input("\nsimvol daxil edin: ")

    ord_netice = ord(simvol)
    print(f"\nord cevirende alinan cavab: {ord_netice}")

    hex_netice = hex(ord(simvol))
    print(f"hex ord cevirende alinan cavab: {hex_netice}")

    encode_netice = simvol.encode()
    print(f"encode cevirende alinan cavab: {encode_netice}")

    utf8_netice = len(encode_netice)
    print(f"utf8 cevirende alinan cavab: {utf8_netice}")

def analiz_suallari():
    suallar_cavablar = {
        "1. String niyə immutable-dir?":
            "Python-da string-lər immutable-dir, çünki"
            " yaradıldıqdan sonra onların məzmununu dəyişmək mümkün deyil"
            "yalnız yeni string yaratmaq mümkündür",
        "2. upper() metodundan sonra id() niyə dəyişir?":
            "upper() köhnə string-i dəyişmir, yeni bir string yaradıb onu qaytarır. "
            "Yeni obyekt yaddaşda fərqli ünvanda saxlanılır, ona görə id() fərqlənir.",
        "3. == ilə is arasındakı fərq nədir?":
            "== iki obyektin DƏYƏRİNİN (məzmununun) bərabər olub-olmadığını yoxlayır. "
            "is isə iki dəyişənin yaddaşda EYNİ obyektə işarə edib-etmədiyini yoxlayır.",
        "4. Reference anlayışı nədir?":
            "Reference – dəyişənin özündə dəyəri saxlamayıb, yaddaşdakı müəyyən "
            "obyektin ünvanına (referensinə) işarə etməsidir. Python-da dəyişənlər "
            "obyektlərə istinad (reference) saxlayır.",
        "5. UTF-8 nə üçün istifadə olunur?":
            "UTF-8 Unicode simvollarını dəyişən uzunluqlu baytlarla (1-4 bayt) "
            "kodlaşdıran universal kodlaşdırma standartıdır; ASCII ilə uyğundur "
            "və müxtəlif dillərin simvollarını effektiv şəkildə saxlamağa imkan verir.",
    }

    print("\n~~~ ANALİZ SUALLARI VƏ CAVABLAR ~~~")
    for sual, cavab in suallar_cavablar.items():
        print(f"\n{sual}\n-> {cavab}")

def menyu_goster():
    print("\n" + "-" * 40)
    print("       STRING OBJECT INSPECTOR")
    print("-" * 40)
    print("1. String analizi")
    print("2. String deyisiklik testi")
    print("3. Equality and identity")
    print("4. Unicode analizi")
    print("5. Analiz suallarinin cavablari")
    print("0. Cixis")

def main():
    while True:
        menyu_goster()
        secim = int(input("Seciminizi daxil edin: "))
        if secim == 1:
            string_analizi()
        elif secim == 2:
            string_deyisiklik_testi()
        elif secim == 3:
            equality_and_identity()
        elif secim == 4:
            unicode_analizi()
        elif secim == 5:
            analiz_suallari()
        elif secim == 0:
            print("\nproqramdan cixilir")
            break
        else:
            print("\nyanlis secim zehmet olmasa 0-5 arasinda bir reqem daxil edin")

if __name__ == "__main__":
    main()












