# İstifadəçidən N ədədini daxil etməsini istəyirik
N = int(input("N ədədini daxil edin: "))

cem = 0
i = 1  # Dövrü 1-dən başlayırıq

# i dəyişəni N-ə çatana qədər dövr davam edir
while i <= N:
    if i % 2 == 0:  # Əgər i cütdürsə
        cem += i    # Onu cəmin üzərinə gəl
    i += 1          # Sayğacı 1 vahid artır (növbəti ədədə keç)

# Nəticəni ekrana çıxarırıq
print(f"Cəm: {cem}")