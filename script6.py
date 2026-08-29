"""
EV TAPŞIRIĞI – STRING OBJECT INSPECTOR
String mövzusu üzrə praktiki tətbiq proqramı.
"""


def string_analizi():
    """1. String analizi"""
    mətn = input("\nMətn daxil edin: ")

    böyük = mətn.upper()
    kiçik = mətn.lower()

    print(f"\nMətn          : {mətn}")
    print(f"Simvol sayı   : {len(mətn)}")

    if len(mətn) > 0:
        print(f"İlk simvol    : {mətn[0]}")
        print(f"Son simvol    : {mətn[-1]}")
    else:
        print("İlk simvol    : (boş mətn)")
        print("Son simvol    : (boş mətn)")

    print(f"Böyük hərflərlə: {böyük}")
    print(f"Kiçik hərflərlə: {kiçik}")
    print(f"id()          : {id(mətn)}")


def string_deyisiklik_testi():
    """2. String dəyişiklik testi"""
    mətn = input("\nMətn daxil edin: ")

    print(f"\nİlkin mətn : {mətn}")
    print(f"İlkin id() : {id(mətn)}")

    əməliyyatlar = ["upper", "lower", "replace", "capitalize"]

    cari = mətn
    for əməliyyat in əməliyyatlar:
        əvvəlki_id = id(cari)

        if əməliyyat == "upper":
            nəticə = cari.upper()
        elif əməliyyat == "lower":
            nəticə = cari.lower()
        elif əməliyyat == "replace":
            if len(cari) > 0:
                nəticə = cari.replace(cari[0], "*")
            else:
                nəticə = cari
        else:  # capitalize
            nəticə = cari.capitalize()

        sonrakı_id = id(nəticə)

        print(f"\n--- {əməliyyat}() ---")
        print(f"Əvvəlki dəyər : {cari}   | id(): {əvvəlki_id}")
        print(f"Sonrakı dəyər : {nəticə} | id(): {sonrakı_id}")

        if əvvəlki_id == sonrakı_id:
            print("id() dəyişmədi.")
        else:
            print("id() dəyişdi -> yeni obyekt yaradıldı.")

        cari = nəticə

    print(
        "\nİzah: String-lər immutable (dəyişməz) olduğu üçün hər metod "
        "(upper, lower, replace, capitalize) köhnə string-i dəyişmir, "
        "əksinə yaddaşda YENİ bir string obyekti yaradır. Buna görə də "
        "hər əməliyyatdan sonra id() dəyəri fərqlidir."
    )


def equality_vs_identity():
    """3. == və is müqayisəsi"""
    söz1 = input("\nBirinci sözü daxil edin: ")
    söz2 = input("İkinci sözü daxil edin: ")

    id1 = id(söz1)
    id2 = id(söz2)
    bərabərdir = söz1 == söz2
    eynidir = söz1 is söz2

    print(f"\nSöz 1   : {söz1}  | id(): {id1}")
    print(f"Söz 2   : {söz2}  | id(): {id2}")
    print(f"söz1 == söz2 -> {bərabərdir}")
    print(f"söz1 is söz2 -> {eynidir}")

    if bərabərdir and eynidir:
        print("İzah: Sözlər həm məzmunca bərabərdir, həm də yaddaşda "
              "eyni obyektə işarə edir (Python-un string interning xüsusiyyəti).")
    elif bərabərdir and not eynidir:
        print("İzah: Sözlər məzmunca bərabərdir (==), lakin yaddaşda "
              "iki ayrı obyektdirlər (is False), ona görə id() dəyərləri fərqlidir.")
    else:
        print("İzah: Sözlər həm məzmunca fərqlidir, həm də yaddaşda ayrı obyektlərdir.")


def unicode_analizi():
    """4. Unicode analizi"""
    simvol = input("\nBir simvol daxil edin: ")

    if len(simvol) != 1:
        print("Xəta: Zəhmət olmasa YALNIZ bir simvol daxil edin.")
        return

    kod = ord(simvol)
    hex_kod = hex(kod)
    bayt = simvol.encode("utf-8")

    print(f"\nSimvol           : {simvol}")
    print(f"ord()            : {kod}")
    print(f"hex(ord())       : {hex_kod}")
    print(f"encode('utf-8')  : {bayt}")
    print(f"UTF-8 bayt sayı  : {len(bayt)}")


def analiz_suallari():
    suallar_cavablar = {
        "1. String niyə immutable-dir?":
            "Python-da string-lər dəyişməz (immutable) dizayn edilib, çünki bu "
            "yaddaş idarəetməsini sadələşdirir, string-ləri təhlükəsiz şəkildə "
            "hash etməyə (dict/set açarı kimi istifadəyə) və paylaşmağa imkan verir.",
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

    print("\n=== ANALİZ SUALLARI VƏ CAVABLAR ===")
    for sual, cavab in suallar_cavablar.items():
        print(f"\n{sual}\n-> {cavab}")


def menyu_göstər():
    print("\n" + "=" * 40)
    print("STRING OBJECT INSPECTOR")
    print("=" * 40)
    print("1. String analizi")
    print("2. String dəyişiklik testi")
    print("3. == və is müqayisəsi")
    print("4. Unicode analizi")
    print("5. Analiz sualları və cavablar")
    print("0. Çıxış")


def main():
    while True:
        menyu_göstər()
        seçim = input("Seçiminizi daxil edin: ")

        if seçim == "1":
            string_analizi()
        elif seçim == "2":
            string_deyisiklik_testi()
        elif seçim == "3":
            equality_vs_identity()
        elif seçim == "4":
            unicode_analizi()
        elif seçim == "5":
            analiz_suallari()
        elif seçim == "0":
            print("\nProqramdan çıxılır. Sağ olun!")
            break
        else:
            print("\nXəta: Yanlış seçim, zəhmət olmasa 0-5 arasında bir rəqəm daxil edin.")


if __name__ == "__main__":
    main()