def menyu_göstər():
    print("\n" + "=" * 40)
    print("       STRING OBJECT INSPECTOR")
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