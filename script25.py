import unittest


class ShoppingCart:

    def __init__(self, total=0):
        if total < 0:
            raise ValueError("total mənfi ola bilməz")
        self.total = total

    def ammmount(self, addproduct):
        if addproduct <= 0:
            raise ValueError("Məbləğ müsbət olmalıdır")
        self.total += addproduct
        return self.total

    def removeproduct(self, removee):
        if removee <= 0:
            raise ValueError("Məbləğ müsbət olmalıdır")
        if removee > self.total:
            raise ValueError("Balansda kifayət qədər vəsaait yoxdur")
        self.total -= removee
        return self.total

    def get_balance(self):
        return self.total


class TestShoppingCart(unittest.TestCase):
    def setUp(self):
        self.account = ShoppingCart(100)

    def test_initial_balance(self):
        self.assertEqual(self.account.get_balance(), 100)

    def test_add(self):
        self.account.ammmount(50)
        self.assertEqual(self.account.get_balance(), 150)

    def test_remove(self):
        with self.assertRaises(ValueError):
            self.account.removeproduct(-10)


if __name__ == "__main__":
    unittest.main()