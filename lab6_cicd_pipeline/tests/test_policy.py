import unittest

from passgen import Policy, PolicyError, check_password


class TestPolicyValidation(unittest.TestCase):
    def test_default_policy_is_valid(self):
        Policy().validate()

    def test_length_below_minimum_rejected(self):
        with self.assertRaises(PolicyError):
            Policy(length=5).validate()

    def test_length_above_maximum_rejected(self):
        with self.assertRaises(PolicyError):
            Policy(length=129).validate()

    def test_boundary_lengths_accepted(self):
        Policy(length=6).validate()
        Policy(length=128, symbols=True).validate()

    def test_no_classes_rejected(self):
        with self.assertRaises(PolicyError):
            Policy(lower=False, upper=False, digits=False, symbols=False).validate()

    def test_non_integer_length_rejected(self):
        for bad in (12.5, "12", True, None):
            with self.subTest(length=bad):
                with self.assertRaises(PolicyError):
                    Policy(length=bad).validate()

    def test_classes_order_and_content(self):
        self.assertEqual(len(Policy(symbols=True).classes()), 4)
        self.assertEqual(len(Policy(lower=False, upper=False).classes()), 1)


class TestCheckPassword(unittest.TestCase):
    def test_valid_password_passes(self):
        self.assertTrue(check_password("Abcdef123456", Policy()))

    def test_wrong_length_fails(self):
        self.assertFalse(check_password("Abc123", Policy()))

    def test_missing_required_class_fails(self):
        self.assertFalse(check_password("abcdefgh1234", Policy()))   # нет заглавных
        self.assertFalse(check_password("ABCDEFGH1234", Policy()))   # нет строчных
        self.assertFalse(check_password("Abcdefghijkl", Policy()))   # нет цифр

    def test_forbidden_class_fails(self):
        self.assertFalse(check_password("Abcdef12345!", Policy(symbols=False)))

    def test_required_symbols(self):
        self.assertTrue(check_password("Abcdef1234!@", Policy(symbols=True)))
        self.assertFalse(check_password("Abcdef123456", Policy(symbols=True)))

    def test_foreign_characters_fail(self):
        self.assertFalse(check_password("Abcdef12345ы", Policy()))

    def test_invalid_policy_raises(self):
        with self.assertRaises(PolicyError):
            check_password("whatever", Policy(length=1))


if __name__ == "__main__":
    unittest.main()
