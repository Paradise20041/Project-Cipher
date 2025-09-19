import base64
import string
import random
from typing import Callable, Optional, List, Tuple

def caesar_cipher(text: str, shift: int, decrypt: bool = False) -> str:
    if decrypt:
        shift = -shift

    en_lower = "abcdefghijklmnopqrstuvwxyz"
    en_upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    ru_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

    result = []

    for char in text:
        if char in en_lower:
            idx = (en_lower.index(char) + shift) % 26
            result.append(en_lower[idx])
        elif char in en_upper:
            idx = (en_upper.index(char) + shift) % 26
            result.append(en_upper[idx])
        elif char in ru_lower:
            idx = (ru_lower.index(char) + shift) % 33
            result.append(ru_lower[idx])
        elif char in ru_upper:
            idx = (ru_upper.index(char) + shift) % 33
            result.append(ru_upper[idx])
        else:
            result.append(char)

    return ''.join(result)

def crack_caesar(text: str) -> List[Tuple[int, str]]:
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    ru_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    has_russian = any(char in ru_lower + ru_upper for char in text)

    max_shift = 32 if has_russian else 25
    alphabet_name = "русского" if has_russian else "английского"

    print(f"Обнаружен {alphabet_name} алфавит. Перебираю {max_shift} вариантов.")

    results = []
    for shift in range(1, max_shift + 1):
        decrypted = caesar_cipher(text, shift, decrypt=True)
        results.append((shift, decrypted))
    return results

def atbash_cipher(text: str) -> str:
    en_lower = "abcdefghijklmnopqrstuvwxyz"
    en_upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    ru_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

    en_rev_lower = en_lower[::-1]
    en_rev_upper = en_upper[::-1]
    ru_rev_lower = ru_lower[::-1]
    ru_rev_upper = ru_upper[::-1]

    trans = str.maketrans(
        en_lower + en_upper + ru_lower + ru_upper,
        en_rev_lower + en_rev_upper + ru_rev_lower + ru_rev_upper
    )
    return text.translate(trans)

def vigenere_cipher(text: str, key: str, decrypt: bool = False) -> str:
    en_lower = "abcdefghijklmnopqrstuvwxyz"
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"

    result = []
    key_index = 0

    for char in text:
        if char.lower() in en_lower:
            alphabet = en_lower
            base = ord('a') if char.islower() else ord('A')
            size = 26
        elif char.lower() in ru_lower:
            alphabet = ru_lower
            base = ord('а') if char.islower() else ord('А')
            size = 33
        else:
            result.append(char)
            continue

        key_char = key[key_index % len(key)].lower()
        if key_char in en_lower:
            shift = en_lower.index(key_char)
        elif key_char in ru_lower:
            shift = ru_lower.index(key_char)
        else:
            shift = 0

        if decrypt:
            shift = -shift

        idx = (ord(char) - base + shift) % size
        new_char = chr(idx + base)
        result.append(new_char)

        key_index += 1

    return ''.join(result)

def rot13(text: str) -> str:
    en_lower = "abcdefghijklmnopqrstuvwxyz"
    en_upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    trans = str.maketrans(
        en_lower + en_upper,
        en_lower[13:] + en_lower[:13] + en_upper[13:] + en_upper[:13]
    )
    return text.translate(trans)

def xor_cipher(text: str, key: str) -> str:
    key_bytes = key.encode('utf-8')
    text_bytes = text.encode('utf-8')
    result = bytearray()
    for i in range(len(text_bytes)):
        result.append(text_bytes[i] ^ key_bytes[i % len(key_bytes)])
    return result.decode('utf-8', errors='replace')

def base64_encode(text: str) -> str:
    return base64.b64encode(text.encode('utf-8')).decode('ascii')

def base64_decode(text: str) -> str:
    return base64.b64decode(text.encode('ascii')).decode('utf-8')

MORSE_CODE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..',
    'А': '.-', 'Б': '-...', 'В': '.--', 'Г': '--.', 'Д': '-..', 'Е': '.',
    'Ё': '.', 'Ж': '...-', 'З': '--..', 'И': '..', 'Й': '.---', 'К': '-.-',
    'Л': '.-..', 'М': '--', 'Н': '-.', 'О': '---', 'П': '.--.', 'Р': '.-.',
    'С': '...', 'Т': '-', 'У': '..-', 'Ф': '..-.', 'Х': '....', 'Ц': '-.-.',
    'Ч': '---.', 'Ш': '----', 'Щ': '--.-', 'Ъ': '.--.-.', 'Ы': '-.--',
    'Ь': '-..-', 'Э': '..-..', 'Ю': '..--', 'Я': '.-.-',
    '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....',
    '6': '-....', '7': '--...', '8': '---..', '9': '----.', '0': '-----',
    ',': '--..--', '.': '.-.-.-', '?': '..--..', '/': '-..-.', '-': '-....-',
    '(': '-.--.', ')': '-.--.-', ' ': '/'
}

REVERSE_MORSE = {v: k for k, v in MORSE_CODE_DICT.items()}

def text_to_morse(text: str) -> str:
    result = []
    for char in text.upper():
        code = MORSE_CODE_DICT.get(char, '')
        result.append(code)
    return ' '.join(result)

def morse_to_text(morse: str) -> str:
    result = []
    for code in morse.split(' '):
        char = REVERSE_MORSE.get(code, '')
        result.append(char)
    return ''.join(result)

try:
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

def generate_aes_key() -> bytes:
    return Fernet.generate_key()

def aes_encrypt(text: str, key: bytes) -> str:
    f = Fernet(key)
    return f.encrypt(text.encode('utf-8')).decode('ascii')

def aes_decrypt(text: str, key: bytes) -> str:
    f = Fernet(key)
    return f.decrypt(text.encode('ascii')).decode('utf-8')

def demo_rsa_keygen() -> tuple:
    p, q = 61, 53
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 17
    d = pow(e, -1, phi)
    return (e, n), (d, n)

def demo_rsa_encrypt(text: str, public_key: tuple) -> list[int]:
    e, n = public_key
    return [pow(ord(char), e, n) for char in text]

def demo_rsa_decrypt(cipher: list[int], private_key: tuple) -> str:
    d, n = private_key
    return ''.join(chr(pow(char, d, n)) for char in cipher)

ENIGMA_ROTORS = {
    1: "EKMFLGDQVZNTOWYHXUSPAIBRCJ",  # Rotor I
    2: "AJDKSIRUXBLHWTMCQGZNPYFVOE",  # Rotor II
    3: "BDFHJLCPRTXVZNYEIWGAKMUSQO",  # Rotor III
}

ENIGMA_REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"

class SimpleEnigma:
    def __init__(self, rotor_num: int, reflector_wiring: str, start_position: str = 'A'):
        if rotor_num not in ENIGMA_ROTORS:
            raise ValueError("Номер ротора должен быть 1, 2 или 3")
        self.rotor = ENIGMA_ROTORS[rotor_num].upper()
        self.reflector = reflector_wiring.upper()
        self.position = ord(start_position.upper()) - ord('A')
        self.initial_position = self.position

        if len(self.rotor) != 26 or len(self.reflector) != 26:
            raise ValueError("Ротор и отражатель должны быть длиной 26 букв")

    def _forward_rotor(self, char: str) -> str:
        idx = (ord(char.upper()) - ord('A') + self.position) % 26
        out_char = self.rotor[idx]
        return chr((ord(out_char) - ord('A') - self.position + 26) % 26 + ord('A'))

    def _backward_rotor(self, char: str) -> str:
        idx = (ord(char.upper()) - ord('A') + self.position) % 26
        pos = self.rotor.index(chr(idx + ord('A')))
        return chr((pos - self.position + 26) % 26 + ord('A'))

    def _reflector(self, char: str) -> str:
        idx = ord(char.upper()) - ord('A')
        return self.reflector[idx]

    def _step_rotor(self):
        self.position = (self.position + 1) % 26

    def reset(self):
        self.position = self.initial_position

    def process_text(self, text: str) -> str:
        result = []
        self.reset()
        for char in text:
            if not char.isalpha() or ord(char.upper()) < ord('A') or ord(char.upper()) > ord('Z'):
                result.append(char)
                continue

            c1 = self._forward_rotor(char)
            c2 = self._reflector(c1)
            c3 = self._backward_rotor(c2)

            result.append(c3 if char.isupper() else c3.lower())
            self._step_rotor()

        return ''.join(result)

def enigma_encrypt(text: str, key: str) -> str:
    parts = key.strip().split()
    if len(parts) != 2:
        raise ValueError("Ключ Энигмы должен быть: <номер ротора> <стартовая буква>, например: 2 B")
    rotor_num = int(parts[0])
    start_pos = parts[1]
    machine = SimpleEnigma(rotor_num, ENIGMA_REFLECTOR_B, start_pos)
    return machine.process_text(text)

def enigma_decrypt(text: str, key: str) -> str:
    return enigma_encrypt(text, key)

def generate_enigma_start():
    rotor = random.choice([1, 2, 3])
    pos = chr(random.randint(0, 25) + ord('A'))
    return f"{rotor} {pos}"

CIPHERS = {
    "caesar": {
        "name": "Шифр Цезаря",
        "encrypt": lambda t, k: caesar_cipher(t, int(k), False),
        "decrypt": lambda t, k: caesar_cipher(t, int(k), True),
        "key_required": True,
        "key_type": "число (сдвиг)"
    },
    "atbash": {
        "name": "Шифр Атбаш",
        "encrypt": atbash_cipher,
        "decrypt": atbash_cipher,
        "key_required": False
    },
    "vigenere": {
        "name": "Шифр Виженера",
        "encrypt": lambda t, k: vigenere_cipher(t, k, False),
        "decrypt": lambda t, k: vigenere_cipher(t, k, True),
        "key_required": True,
        "key_type": "строка-ключ"
    },
    "rot13": {
        "name": "ROT13",
        "encrypt": rot13,
        "decrypt": rot13,
        "key_required": False
    },
    "xor": {
        "name": "XOR шифр",
        "encrypt": xor_cipher,
        "decrypt": xor_cipher,
        "key_required": True,
        "key_type": "строка-ключ"
    },
    "base64": {
        "name": "Base64",
        "encrypt": base64_encode,
        "decrypt": base64_decode,
        "key_required": False
    },
    "morse": {
        "name": "Азбука Морзе",
        "encrypt": text_to_morse,
        "decrypt": morse_to_text,
        "key_required": False
    },
    "enigma": {
        "name": "Энигма",
        "encrypt": enigma_encrypt,
        "decrypt": enigma_decrypt,
        "key_required": True,
        "key_type": "номер ротора и стартовая буква, например: 2 B",
        "generate_key": generate_enigma_start
    }
}

if HAS_CRYPTO:
    CIPHERS["aes"] = {
        "name": "AES",
        "encrypt": lambda t, k: aes_encrypt(t, k.encode()),
        "decrypt": lambda t, k: aes_decrypt(t, k.encode()),
        "key_required": True,
        "key_type": "ключ Fernet (base64 строка)",
        "generate_key": generate_aes_key
    }

CIPHERS["rsa_demo"] = {
    "name": "RSA",
    "encrypt": lambda t, k: str(demo_rsa_encrypt(t, eval(k))),
    "decrypt": lambda t, k: demo_rsa_decrypt(eval(t), eval(k)),
    "key_required": True,
    "key_type": "публичный/приватный ключ как (e,n) или (d,n)",
    "generate_key": demo_rsa_keygen
}

def print_ciphers():
    print("\n=== Доступные шифры ===")
    for i, (key, info) in enumerate(CIPHERS.items(), 1):
        print(f"{i}. {info['name']}")

def get_cipher_choice() -> str:
    while True:
        choice = input("\nВыберите номер шифра: ").strip()
        try:
            index = int(choice) - 1
            if 0 <= index < len(CIPHERS):
                return list(CIPHERS.keys())[index]
            else:
                print("Неверный номер. Попробуйте снова.")
        except ValueError:
            print("Введите число.")

def get_mode(cipher_key: str) -> str:
    if cipher_key == "caesar":
        prompt = "Режим: [e] — зашифровать / [d] — расшифровать / [c] — взломать: "
        valid_modes = ['e', 'd', 'c']
    else:
        prompt = "Режим: [e] — зашифровать / [d] — расшифровать: "
        valid_modes = ['e', 'd']

    while True:
        mode = input(prompt).strip().lower()
        if mode in valid_modes:
            return mode
        print(f"Введите {' / '.join(valid_modes)}.")

def main():
    print("Универсальный шифратор и дешифратор")
    print_ciphers()

    cipher_key = get_cipher_choice()
    cipher = CIPHERS[cipher_key]
    mode = get_mode(cipher_key)

    key = None
    if cipher.get("generate_key"):
        if input("Сгенерировать новый ключ? (y/n): ").strip().lower() == 'y':
            key = cipher["generate_key"]()
            if isinstance(key, bytes):
                key = key.decode()
            elif isinstance(key, tuple):
                key = str(key)
            print(f"Сгенерированный ключ: {key}")
        else:
            key = input(f"Введите {cipher['key_type']}: ")
    elif cipher["key_required"] and mode in ['e', 'd']:
        key = input(f"Введите {cipher['key_type']}: ")

    text = input("Введите текст: ")

    try:
        if mode == 'e':
            result = cipher["encrypt"](text, key) if key else cipher["encrypt"](text)
            print(f"\nЗашифровано: {result}")
        elif mode == 'd':
            result = cipher["decrypt"](text, key) if key else cipher["decrypt"](text)
            print(f"\nРасшифровано: {result}")
        elif mode == 'c':
            print("\nПопытка взлома шифра Цезаря...")
            all_results = crack_caesar(text)
            print(f"\n=== Все возможные варианты ===")
            for shift, decrypted in all_results:
                print(f"[Сдвиг {shift:2}]: {decrypted}")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()