import re
from traceback import print_tb

students = []

def telebe_elave_et():
    ad = input("ad: ").strip()
    while not re.fullmatch("[A-Za-zƏəÖöÜüĞğçÇŞşıI]+", ad):
        print("Ad yanlız hərflərdən ibarət olmalıdır")
        ad = input("ad: ").strip()

    soyad = input("soyad: ").strip()
    while not re.fullmatch("[A-Za-zƏəÖöÜüĞğçÇŞşıI]+", soyad):
        print("Soyad yanlız hərflərdən ibarət olmalıdır")
        soyad = input("soyad: ").strip()

    yas = input("yaş: ").strip()
    while not re.fullmatch(r"\d+", yas):
        print("Yaş yanlız rəqəmlərdən ibarət olmalıdır")
        yas = input("yas: ").strip()
    yas = int(yas)

    telefon = input("telefon: ").strip()
    while not re.fullmatch(r"\+994\d{9}", telefon):
        print("Telefon yanlız doğru şəkildə yazılmalıdır")
        telefon = input("telefon: ").strip()
    students.append([ad, soyad, yas, telefon])
    print(f"{ad} {soyad} Əlavə edildi")

def telebeleri_goster():
    if not students:
        print("hec bir telebe yoxdur.")
        return

    for i, telebe in enumerate(students, 1):
        ad, soyad, yas, telefon = telebe
        print(f"{i}")
        print(f"ad: {ad}")
        print(f"soyad: {soyad}")
        print(f"yas: {yas}")
        print(f"telefon: {telefon}")
        print()

def telebeleri_axtar():
    axtar = input("Axdarmaq istədiyiniz tələbənin adını daxil edin: ").strip()
    tapildi = False

    for i, telebe in enumerate(students, 1):
        ad, soyad, yas, telefon = telebe
        if axtar == ad:
            print(f"ad: {ad}")
            print(f"soyad: {soyad}")
            print(f"yas: {yas}")
            print(f"telefon: {telefon}")
            print()
            tapildi = True
    if not tapildi:
        print("bu adda telebe tapilmadi")

def telebeleri_sil():
    telebenin_adi = input(("Telebenin adini daxil edin:")).strip()
    for telebe in students:
        tapildi = True
        ad, soyad, yas, telefon = telebe
        if telebenin_adi == ad:
            students.remove(telebe)
            print(f"ad: {ad}, soyad: {soyad} silindi")
            tapildi = False
            break
        if not tapildi:
            print("bu adda telebe tapilmadi")

def telebeler_statistika():
    if not students:
        print("hec bir telebe yoxdur.")
        return

    print(f"Umumi telebe sayi:, {len(students)}")
    adlar = [telebe[0] for telebe in students]
    en_uzun = max(adlar, key=len)
    en_qisa = min(adlar, key=len)
    print(f"en uzun: {en_uzun}")
    print(f"en qisa: {en_qisa}")
    boyukler = [telebe for telebe in students if telebe[2] > 18]
    print(f"18 yasdan boyuk telebe sayi: {len(boyukler)}")


def matrix_goster():
    if not students:
        print("hec bir telebe yoxdur.")
        return

    matrix = [[telebe[0], telebe[1], telebe[2]] for telebe in students]

    print("Matrix formasında tələbələr:")
    for line in matrix:
        for _ in line:
            print(f"{_}\t", end="")
        print()

def soz_regex():
    metn = input("metn daxil edin: ").strip()
    digits = re.findall(r"\d", metn)
    print(len(digits))
    nondigits = re.findall(r"\D", metn)
    print(len(nondigits))
    letters = re.findall(r"\w", metn)
    print(len(letters))
    nonletters = re.findall(r"\W", metn)
    print(len(nonletters))
    spaces = re.findall(r"\s", metn)
    print(len(spaces))
    nonspaces = re.findall(r"\S", metn)
    print(len(nonspaces))


def menyu_gorset():
    print("=" * 50)
    print("                TELEBE MENYUSU")
    print("=" * 50)
    print("1. Telebe elave et.")
    print("2. Telebeleri gorset.")
    print("3. Telebeler axtar.")
    print("4. Telebeler sil.")
    print("5. Telebeler statistika.")
    print("6. Telebeler Matrix.")
    print("7. Regex.")
    print("0. Cixis.")

def menyu():
    while True:
        menyu_gorset()
        secim = input("seciminizi edin: ")
        if secim == "1":
            telebe_elave_et()
        elif secim == "2":
            telebeleri_goster()
        elif secim == "3":
            telebeleri_axtar()
        elif secim == "4":
            telebeleri_sil()
        elif secim == "5":
            telebeler_statistika()
        elif secim == "6":
            matrix_goster()
        elif secim == "7":
            soz_regex()
        elif secim == "0":
            print("bye")
            break
        else:
            print("0-8 arasinda reqem secin")

def main():
    menyu()
if __name__ == "__main__":
    main()


