def show_balance(current_balance):
    print(f"Cari Balans: {current_balance} AZN")
    return current_balance


def deposit_balance(current_balance, amount):
    if amount < 0:
        print("Səhv Məbləğ Daxil etdiniz")
        return current_balance
    current_balance = current_balance + amount
    print(f"Balansa {amount} Məbləğində AZN yatırıldı")
    return current_balance


def withdraw_balance(current_balance, amount):
    if amount < 0:
        print("Səhv məbləğ daxil etdiniz")
        return current_balance
    if amount > current_balance:
        print("Balansda yetərincə məbləğ yoxdur")
        return current_balance
    current_balance = current_balance - amount
    print(f"Balansdan {amount} Məbləğində AZN çıxarıldı")
    return current_balance


def transfer_balance(current_balance, reciever, amount, *qeydler, currency="AZN", **kwargs):
    if amount < 0:
        print("Səhv məbləğ daxil etdiniz")
        return current_balance
    if amount > current_balance:
        print("Balansda yetərincə məbləğ yoxdur")
        return current_balance

    current_balance = current_balance - amount
    print("Pul Köçürüldü")
    print(f"Alıcı: {reciever}")
    print(f"Məbləğ: {amount}")
    print(f"Valyuta: {currency}")

    print("Qeydlər")
    for qeyd in qeydler:
        print(f"- {qeyd}")

    print("Əlavə seçimlər")
    print(kwargs)

    return current_balance


def transfer_menyu(current_balance):
    reciever = input("Alıcı: ").strip()
    amount = int(input("Məbləğ: "))
    currency = input("Valyuta: (AZN valyutası üçün boş buraxın): ")
    if currency.strip() == "":
        currency = "AZN"

    qeydler_sayi = int(input("Qeyd Sayı: "))
    qeydler = []
    for i in range(qeydler_sayi):
        qeyd = input(f"{i + 1}-ci qeyd: ")
        qeydler.append(qeyd)

    sms = input("SMS (True/False): ").strip().lower() == "true"
    urgent = input("Təcili (True/False): ").strip().lower() == "true"

    return transfer_balance(
        current_balance,
        reciever,
        amount,
        *qeydler,
        currency=currency,
        sms=sms,
        urgent=urgent,
        reciept=True
    )


def main():
    balance = 1000

    while True:
        print("=-=" * 10)
        print("         ATM SYSTEM")
        print("=-=" * 10)
        print("1. Balansa bax")
        print("2. Pul yatır")
        print("3. Pul çıxar")
        print("4. Pul köçür")
        print("0. Çıxış")
        print("=" * 30)

        choice = input("Seçiminiz: ")

        if choice == "1":
            balance = show_balance(balance)

        elif choice == "2":
            amount = int(input("Yatırılacaq məbləğ: "))
            balance = deposit_balance(balance, amount)

        elif choice == "3":
            amount = int(input("Çıxarılacaq məbləğ: "))
            balance = withdraw_balance(balance, amount)

        elif choice == "4":
            balance = transfer_menyu(balance)

        elif choice == "0":
            print("Sistemdən çıxılır. Sağ olun!")
            break

        else:
            print("Yanlış seçim, yenidən cəhd edin!")


if __name__ == "__main__":
    main()