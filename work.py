books = {}
borrowed = set()


def add_book():
    book_id = input("Əlavə etmək istədiyiniz kitabın ID sini daxil edin: ").strip()
    if book_id == "":
        print("Boş ola bilməz")
        return

    if book_id in books:
        print("Bu ID artıq daxil edilib")
        return
    title = input("Kitabın adını daxil edin: ")
    author = input("Kitabın yazıçısını daxil edin: ")
    if title == "" or author == "":
        print("Kitabın adı və ya kitabın yazıçısı boş ola bilməz")
        return

    year_o = input("Kitabın ilini daxil edin: ")
    if year_o == "":
        print("Bos ola bilmez")
        return
    year = int(year_o)

    books[book_id] = (title,author,year)

def kitab_goturmek():
    secimm = input("Goturmek istedeyiniz kitabin ID-sini daxil edin: ")
    if secimm == "":
        print("Bos ola bilmez")
        return
    if secimm in borrowed:
        print(f"Bu {secimm}-li kitab goturulub")
        return
    if secimm not in borrowed:
        print("Bu kitabi goture bilersiz")
        borrowed.add(secimm)

def giveback_book():
    backbook = input("Qaytarmaq istediyiniz kitabi daxil edin: ")
    if backbook == "":
        print("Bos ola bilmez")
        return
    if backbook not in borrowed:
        print("Bu kitab goturulmeyib")
        return
    if backbook in borrowed:
        borrowed.remove(backbook)
        print("Bu kitabi qaytardiz")
def kitablari_qaytar():
    for k,v in books.items():
        if k not in borrowed:
            print(k,v)

def goturulmus_kitablar():
    print(f"Götürülmüş kitablar {borrowed}")

def kitab_axtar():
    axtarilmis_id = input("Kitabın ID-sini daxil edin: ")
    if axtarilmis_id == "":
        print("Bos ola bilmez")
        return
    if axtarilmis_id in books:
        print(books[axtarilmis_id])
def saylar():
    print(f"kitab sayi {len(books)}")
    print(f"Goturulmus kitab sayi {len(borrowed)}")

def menyu_goster():
        print("1.Kitab əlavə et")
        print("2.Kitabı götür")
        print("3.Kitabı geri qaytar")
        print("4.Mövcud kitabları göstər")
        print("5.Götürülmüş kitablar")
        print("6.ID-yə görə kitab axtar")
        print("7.Saylar")
        print("0.Çıxış")

def menyu():
    while True:
        menyu_goster()
        secmm = int(input("Seciminizi daxil edin: "))
        if secmm == 1:
            add_book()
        elif secmm == 2:
            kitab_goturmek()
        elif secmm == 3:
            giveback_book()
        elif secmm == 4:
            kitablari_qaytar()
        elif secmm == 5:
            goturulmus_kitablar()
        elif secmm == 6:
            kitab_axtar()
        elif secmm == 7:
            saylar()
        elif secmm == 0:
            print("Bye")
            break

def main():
    menyu()
if __name__ == "__main__":
    main()