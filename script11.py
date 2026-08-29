import re

text = """
Ali: 21 - ali@gmail.com - 0501234567
Murad: 19 - murad@mail.com - 0559876543
Aysel: 25 - aysel@yahoo.com - 0705554433
Nigar: 18 - nigar@test.az - 0511122334
"""


print(re.findall(r"^(\w+)", text, re.MULTILINE))

print(re.findall(r":\s*(\d+)", text, re.MULTILINE))

print(re.findall(r"[\d.:]+\d[\d.-]", text, re.MULTILINE))

print(re.findall(r"[\w.-]+@[\w.-]+.\w+ ", text, re.MULTILINE))

print(re.findall(r"[\w.-]+@[\w.-]+.com+", text, re.MULTILINE))

print(re.findall(r"[\w.-]+@gmail[\w.-]+.\w+", text, re.MULTILINE))


login = "Ali_123"
password = "Python123"
phone = "0501234567"
email = "ali@gmail.com"


login_1 = input("login: ")
password_1 = input("password: ")
phone_1 = input("phone: ")
email_1 = input("email: ")

if re.fullmatch(login_1, login):
    print("Dogrudur")
else:
    print("Yanlisdir")

if re.fullmatch(password_1, password):
    print("Dogrudur")
else:
    print("Yanlisdir")

if re.fullmatch(phone_1, phone):
    print("Dogrudur")
else:
    print("Yanlisdir")

if re.fullmatch(email_1, email):
    print("Dogrudur")
else:
    print("Yanlisdir")


print(re.sub(r"[\d.:]+\d[\d.-]", "**********" , text))

print(re.sub(r"@gmail[\w.-]+.\w+", "@mail.com", text))

print(re.split(r"-", text))