from functools import reduce


students = ["Ali","Aysel","Murad","Nigar","Leyla"]
scores = [85,42,91,67,39]


def student_zip():
    for student, score in zip(students, scores):
        print(f"{student} - {score}")


def kecenler_list():
    sagirdler = zip(students,scores)
    kecenler = list(map(lambda x: x[0], filter(lambda x: x[1] > 50, sagirdler)))
    for student in kecenler:
        print(f"{student}")


def faiz_yukseltmek():
    faizle_yukseltmek = map(lambda x: x * 1.1 , scores)
    for s in faizle_yukseltmek:
        print(f"{s}")


cemleri = reduce(lambda x, y: x + y, scores)
def cemler():
    cemleri = reduce(lambda x, y: x + y, scores)
    print(cemleri)


def orta_bal():
    orta_bal = cemleri / len(scores)
    print(orta_bal)


def telebe_elave_et():
    telebenin_adi = input("Telebenin adini daxil edin: ")
    telebenin_bali = int(input("Telebenin balini daxil edin: "))

    students.append(telebenin_adi)
    scores.append(telebenin_bali)


def main():
    print("==== Student Score Analyzer ====")
    student_zip()
    print("\nKecen Telebeler")
    kecenler_list()
    print("\n10% Artirilmis ballar")
    faiz_yukseltmek()
    print("\nCem bal")
    cemler()
    print("\nOrta Bal")
    orta_bal()
    secim = int(input("Secim: "))
    while True:
        if secim == 1:
            telebe_elave_et()
            cemler()
            orta_bal()
            secim = int(input("Secim: "))
        elif secim == 0:
            print("bye")
            break
        else:
            print("1 ve ya 0 arasinda secim edin")


if __name__ == "__main__":
    main()