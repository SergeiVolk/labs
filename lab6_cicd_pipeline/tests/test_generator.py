import random
import unittest

from passgen import Policy, PolicyError, check_password, generate_password


class TestGeneratePassword(unittest.TestCase):
    def test_length_matches_policy(self):
        for length in (6, 12, 40, 128):
            with self.subTest(length=length):
                self.assertEqual(len(generate_password(Policy(length=length))), length)

    def test_always_satisfies_policy(self):
        policies = [
            Policy(),
            Policy(length=6),
            Policy(length=8, symbols=True),
            Policy(length=10, lower=False),
            Policy(length=10, upper=False, digits=False),
            Policy(length=6, lower=False, upper=False, digits=True, symbols=True),
        ]
        for policy in policies:
            for _ in range(200):
                self.assertTrue(check_password(generate_password(policy), policy), policy)

    def test_minimum_length_for_all_four_classes(self):
        policy = Policy(length=6, symbols=True)  # 4 класса, 6 символов
        for _ in range(200):
            self.assertTrue(check_password(generate_password(policy), policy))

    def test_deterministic_with_seeded_rng(self):
        a = generate_password(Policy(), rng=random.Random(42))
        b = generate_password(Policy(), rng=random.Random(42))
        self.assertEqual(a, b)

    def test_passwords_differ_between_calls(self):
        passwords = {generate_password(Policy(length=16)) for _ in range(50)}
        self.assertGreater(len(passwords), 45)

    def test_invalid_policy_raises(self):
        with self.assertRaises(PolicyError):
            generate_password(Policy(length=3))
        with self.assertRaises(PolicyError):
            generate_password(Policy(lower=False, upper=False, digits=False))

    def test_only_digits_policy(self):
        policy = Policy(length=8, lower=False, upper=False, digits=True)
        password = generate_password(policy)
        self.assertTrue(password.isdigit())


if __name__ == "__main__":
    unittest.main()
