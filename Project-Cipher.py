import base64
import string
import random
from typing import Callable, Optional, List, Tuple
import numpy as np
import os
import binascii

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives import padding
    from cryptography.hazmat.backends import default_backend
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False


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


def rot13(text: str) -> str:
    return caesar_cipher(text, 13)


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

        while key_index < len(key) and key[key_index].lower() not in alphabet:
            key_index += 1

        if key_index >= len(key):
            key_index = 0
            while key_index < len(key) and key[key_index].lower() not in alphabet:
                key_index += 1

        if key_index >= len(key):
            shift = 0
        else:
            key_char = key[key_index % len(key)].lower()
            shift = alphabet.index(key_char)
            key_index += 1

        if decrypt:
            shift = -shift

        idx = (ord(char) - base + shift) % size
        new_char = chr(idx + base)
        result.append(new_char)

    return ''.join(result)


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
    try:
        return base64.b64decode(text.encode('ascii')).decode('utf-8')
    except Exception as e:
        raise ValueError("Invalid Base64 format") from e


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
        if code:
            result.append(code)
        else:
            result.append('?')
    return ' '.join(result)


def morse_to_text(morse: str) -> str:
    result = []
    for code in morse.split(' '):
        char = REVERSE_MORSE.get(code, '?')
        result.append(char)
    return ''.join(result)


if HAS_CRYPTO:

    def generate_aes_key() -> str:
        return Fernet.generate_key().decode('ascii')

    def aes_encrypt(text: str, key: str) -> str:
        f = Fernet(key.encode('ascii'))
        return f.encrypt(text.encode('utf-8')).decode('ascii')

    def aes_decrypt(text: str, key: str) -> str:
        f = Fernet(key.encode('ascii'))
        return f.decrypt(text.encode('ascii')).decode('utf-8')


def aes256_cbc_encrypt(text: str, key: str, iv: str = None) -> str:
    if len(key) == 64:
        key_bytes = bytes.fromhex(key)
    else:
        key_bytes = key.encode('utf-8')
        if len(key_bytes) != 32:
            key_bytes = key_bytes.ljust(32, b'\0')[:32]

    if iv:
        if len(iv) == 32:
            iv_bytes = bytes.fromhex(iv)
        else:
            iv_bytes = iv.encode('utf-8').ljust(16, b'\0')[:16]
    else:
        iv_bytes = os.urandom(16)

    if len(iv_bytes) != 16:
        raise ValueError("IV must be 16 bytes")

    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(text.encode('utf-8')) + padder.finalize()

    cipher = Cipher(algorithms.AES(key_bytes), modes.CBC(iv_bytes), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_data) + encryptor.finalize()

    result = iv_bytes + ciphertext
    return base64.b64encode(result).decode('ascii')


def aes256_cbc_decrypt(text: str, key: str) -> str:
    data = base64.b64decode(text)
    if len(data) < 16:
        raise ValueError("Data too short")

    iv_bytes = data[:16]
    ciphertext = data[16:]

    if len(key) == 64:
        key_bytes = bytes.fromhex(key)
    else:
        key_bytes = key.encode('utf-8').ljust(32, b'\0')[:32]

    cipher = Cipher(algorithms.AES(key_bytes), modes.CBC(iv_bytes), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()

    return plaintext.decode('utf-8')


def generate_aes256_key() -> str:
    return binascii.hexlify(os.urandom(32)).decode('ascii')


def generate_aes256_key_base64() -> str:
    return base64.b64encode(os.urandom(32)).decode('ascii')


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
    1: "EKMFLGDQVZNTOWYHXUSPAIBRCJ",
    2: "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    3: "BDFHJLCPRTXVZNYEIWGAKMUSQO",
}

ENIGMA_REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"


class SimpleEnigma:
    def __init__(self, rotor_num: int, reflector_wiring: str, start_position: str = 'A'):
        if rotor_num not in ENIGMA_ROTORS:
            raise ValueError("Rotor number must be 1, 2, or 3")
        self.rotor = ENIGMA_ROTORS[rotor_num].upper()
        self.reflector = reflector_wiring.upper()
        self.position = ord(start_position.upper()) - ord('A')
        self.initial_position = self.position

        if len(self.rotor) != 26 or len(self.reflector) != 26:
            raise ValueError("Rotor and reflector must be 26 characters long")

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
        raise ValueError("Enigma key must be: <rotor number> <start letter>, e.g.: 2 B")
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


def bacon_encrypt(text: str) -> str:
    bacon_dict = {
        'A': 'AAAAA', 'B': 'AAAAB', 'C': 'AAABA', 'D': 'AAABB', 'E': 'AABAA',
        'F': 'AABAB', 'G': 'AABBA', 'H': 'AABBB', 'I': 'ABAAA', 'K': 'ABAAB',
        'L': 'ABABA', 'M': 'ABABB', 'N': 'ABBAA', 'O': 'ABBAB', 'P': 'ABBBA',
        'Q': 'ABBBB', 'R': 'BAAAA', 'S': 'BAAAB', 'T': 'BAABA', 'U': 'BAABB',
        'W': 'BABAA', 'X': 'BABAB', 'Y': 'BABBA', 'Z': 'BABBB'
    }
    text = text.upper().replace('J', 'I').replace('V', 'U')
    result = []
    for char in text:
        if char in bacon_dict:
            result.append(bacon_dict[char])
        else:
            continue
    return ''.join(result)


def bacon_decrypt(cipher: str) -> str:
    reverse_bacon = {
        'AAAAA': 'A', 'AAAAB': 'B', 'AAABA': 'C', 'AAABB': 'D', 'AABAA': 'E',
        'AABAB': 'F', 'AABBA': 'G', 'AABBB': 'H', 'ABAAA': 'I', 'ABAAB': 'K',
        'ABABA': 'L', 'ABABB': 'M', 'ABBAA': 'N', 'ABBAB': 'O', 'ABBBA': 'P',
        'ABBBB': 'Q', 'BAAAA': 'R', 'BAAAB': 'S', 'BAABA': 'T', 'BAABB': 'U',
        'BABAA': 'W', 'BABAB': 'X', 'BABBA': 'Y', 'BABBB': 'Z'
    }
    groups = [cipher[i:i+5] for i in range(0, len(cipher), 5) if len(cipher[i:i+5]) == 5]
    result = []
    for group in groups:
        result.append(reverse_bacon.get(group, '?'))
    return ''.join(result)


def bacon_hide(message: str, cover_text: str) -> str:
    cipher = bacon_encrypt(message)
    if len(cipher) > len(cover_text):
        raise ValueError("Cover text is too short to hide the message")
    result = []
    ci = 0
    for char in cover_text:
        if ci >= len(cipher):
            result.append(char)
            continue
        if char.isalpha():
            if cipher[ci] == 'A':
                result.append(char.lower())
            else:
                result.append(char.upper())
            ci += 1
        else:
            result.append(char)
    return ''.join(result)


def bacon_reveal(stego_text: str) -> str:
    bacon_seq = []
    for char in stego_text:
        if char.isalpha():
            if char.islower():
                bacon_seq.append('A')
            else:
                bacon_seq.append('B')
    return bacon_decrypt(''.join(bacon_seq))


def generate_playfair_key_square(key: str) -> List[List[str]]:
    key = key.upper().replace('J', 'I')
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    used = set()
    square = []

    for char in key:
        if char in alphabet and char not in used:
            used.add(char)
            square.append(char)

    for char in alphabet:
        if char not in used:
            used.add(char)
            square.append(char)

    return [square[i:i+5] for i in range(0, 25, 5)]


def playfair_encrypt(text: str, key: str) -> str:
    square = generate_playfair_key_square(key)
    pos = {}
    for i, row in enumerate(square):
        for j, char in enumerate(row):
            pos[char] = (i, j)

    text = text.upper().replace('J', 'I')
    prepared = []
    i = 0
    while i < len(text):
        a = text[i]
        if not a.isalpha():
            i += 1
            continue
        if i + 1 >= len(text):
            b = 'X'
        else:
            b = text[i+1]
            if not b.isalpha():
                prepared.append(a + 'X')
                i += 1
                continue
        if a == b:
            prepared.append(a + 'X')
            i += 1
        else:
            prepared.append(a + b)
            i += 2
    if len(prepared) > 0 and len(prepared[-1]) == 1:
        prepared[-1] += 'X'

    result = []
    for digraph in prepared:
        a, b = digraph[0], digraph[1]
        row_a, col_a = pos[a]
        row_b, col_b = pos[b]

        if row_a == row_b:
            new_a = square[row_a][(col_a + 1) % 5]
            new_b = square[row_b][(col_b + 1) % 5]
        elif col_a == col_b:
            new_a = square[(row_a + 1) % 5][col_a]
            new_b = square[(row_b + 1) % 5][col_b]
        else:
            new_a = square[row_a][col_b]
            new_b = square[row_b][col_a]

        result.append(new_a + new_b)

    return ''.join(result)


def playfair_decrypt(text: str, key: str) -> str:
    square = generate_playfair_key_square(key)
    pos = {}
    for i, row in enumerate(square):
        for j, char in enumerate(row):
            pos[char] = (i, j)

    text = text.upper().replace('J', 'I')
    if len(text) % 2 != 0:
        raise ValueError("Encrypted text must have even length")

    digraphs = [text[i:i+2] for i in range(0, len(text), 2)]
    result = []

    for digraph in digraphs:
        a, b = digraph[0], digraph[1]
        row_a, col_a = pos[a]
        row_b, col_b = pos[b]

        if row_a == row_b:
            new_a = square[row_a][(col_a - 1) % 5]
            new_b = square[row_b][(col_b - 1) % 5]
        elif col_a == col_b:
            new_a = square[(row_a - 1) % 5][col_a]
            new_b = square[(row_b - 1) % 5][col_b]
        else:
            new_a = square[row_a][col_b]
            new_b = square[row_b][col_a]

        result.append(new_a + new_b)

    final = []
    res_str = ''.join(result)
    i = 0
    while i < len(res_str):
        if i < len(res_str) - 2 and res_str[i] == res_str[i+2] and res_str[i+1] == 'X':
            final.append(res_str[i])
            i += 2
        else:
            final.append(res_str[i])
            i += 1

    return ''.join(final).rstrip('X')


def mod_inverse(a, m):
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None


def hill_encrypt(text: str, key: str) -> str:
    nums = list(map(int, key.split()))
    if len(nums) != 4:
        raise ValueError("Key must be 4 numbers: a b c d")
    a, b, c, d = nums
    det = (a * d - b * c) % 26
    if det == 0 or mod_inverse(det, 26) is None:
        raise ValueError("Matrix is not invertible modulo 26")

    text = text.upper().replace(' ', '')
    if len(text) % 2 != 0:
        text += 'X'

    result = []
    for i in range(0, len(text), 2):
        x = ord(text[i]) - ord('A')
        y = ord(text[i+1]) - ord('A')
        x2 = (a * x + b * y) % 26
        y2 = (c * x + d * y) % 26
        result.append(chr(x2 + ord('A')))
        result.append(chr(y2 + ord('A')))

    return ''.join(result)


def hill_decrypt(text: str, key: str) -> str:
    nums = list(map(int, key.split()))
    if len(nums) != 4:
        raise ValueError("Key must be 4 numbers: a b c d")
    a, b, c, d = nums
    det = (a * d - b * c) % 26
    det_inv = mod_inverse(det, 26)
    if det_inv is None:
        raise ValueError("Matrix is not invertible")

    a_inv = (d * det_inv) % 26
    b_inv = (-b * det_inv) % 26
    c_inv = (-c * det_inv) % 26
    d_inv = (a * det_inv) % 26

    result = []
    for i in range(0, len(text), 2):
        x = ord(text[i]) - ord('A')
        y = ord(text[i+1]) - ord('A')
        x2 = (a_inv * x + b_inv * y) % 26
        y2 = (c_inv * x + d_inv * y) % 26
        result.append(chr(x2 + ord('A')))
        result.append(chr(y2 + ord('A')))

    return ''.join(result).rstrip('X')


def generate_random_key(length: int) -> str:
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(length))


def vernam_encrypt(text: str, key: str) -> str:
    text = text.upper().replace(' ', '')
    if len(key) < len(text):
        raise ValueError("Key must be at least as long as the text")
    result = []
    for i, char in enumerate(text):
        if not char.isalpha():
            result.append(char)
            continue
        t = ord(char) - ord('A')
        k = ord(key[i].upper()) - ord('A')
        c = (t ^ k) % 26
        result.append(chr(c + ord('A')))
    return ''.join(result)


def vernam_decrypt(text: str, key: str) -> str:
    return vernam_encrypt(text, key)


POLYBIUS_SQUARE = [
    ['A', 'B', 'C', 'D', 'E'],
    ['F', 'G', 'H', 'I', 'K'],
    ['L', 'M', 'N', 'O', 'P'],
    ['Q', 'R', 'S', 'T', 'U'],
    ['V', 'W', 'X', 'Y', 'Z']
]

POLYBIUS_COORDS = {}
for i, row in enumerate(POLYBIUS_SQUARE):
    for j, char in enumerate(row):
        POLYBIUS_COORDS[char] = f"{i+1}{j+1}"


def polybius_encrypt(text: str) -> str:
    text = text.upper().replace('J', 'I')
    result = []
    for char in text:
        if char in POLYBIUS_COORDS:
            result.append(POLYBIUS_COORDS[char])
        else:
            result.append(char)
    return ' '.join(result)


def polybius_decrypt(text: str) -> str:
    reverse = {v: k for k, v in POLYBIUS_COORDS.items()}
    groups = text.split()
    result = []
    for group in groups:
        if len(group) == 2 and group.isdigit():
            result.append(reverse.get(group, '?'))
        else:
            result.append(group)
    return ''.join(result)


def columnar_encrypt(text: str, key: str) -> str:
    key = key.upper()
    key_order = sorted(range(len(key)), key=lambda x: key[x])
    text = text.replace(' ', '').upper()
    cols = len(key)
    rows = (len(text) + cols - 1) // cols
    grid = [['' for _ in range(cols)] for _ in range(rows)]

    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx < len(text):
                grid[r][c] = text[idx]
                idx += 1
            else:
                grid[r][c] = 'X'

    result = []
    for c in key_order:
        for r in range(rows):
            result.append(grid[r][c])

    return ''.join(result)


def columnar_decrypt(text: str, key: str) -> str:
    key = key.upper()
    key_order = sorted(range(len(key)), key=lambda x: key[x])
    cols = len(key)
    rows = len(text) // cols
    grid = [['' for _ in range(cols)] for _ in range(rows)]

    idx = 0
    for c in key_order:
        for r in range(rows):
            grid[r][c] = text[idx]
            idx += 1

    result = []
    for r in range(rows):
        for c in range(cols):
            result.append(grid[r][c])

    return ''.join(result).rstrip('X')


ADFGX_SQUARE = [
    ['P', 'H', 'Q', 'G', 'M'],
    ['E', 'A', 'Y', 'N', 'O'],
    ['F', 'D', 'X', 'B', 'K'],
    ['R', 'C', 'V', 'S', 'Z'],
    ['W', 'L', 'U', 'T', 'I']
]

ADFGX_COORDS = {}
adfgx_labels = "ADFGX"
for i in range(5):
    for j in range(5):
        char = ADFGX_SQUARE[i][j]
        ADFGX_COORDS[char] = adfgx_labels[i] + adfgx_labels[j]


def rail_fence_encrypt(text: str, key: str) -> str:
    rails = int(key)
    if rails <= 1:
        return text

    fence = [''] * rails
    rail = 0
    direction = 1

    for char in text:
        fence[rail] += char
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction

    return ''.join(fence)


def rail_fence_decrypt(text: str, key: str) -> str:
    rails = int(key)
    if rails <= 1:
        return text

    fence = [['' for _ in range(len(text))] for _ in range(rails)]
    rail = 0
    direction = 1
    for i in range(len(text)):
        fence[rail][i] = '*'
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction

    index = 0
    for i in range(rails):
        for j in range(len(text)):
            if fence[i][j] == '*':
                fence[i][j] = text[index]
                index += 1

    result = []
    rail = 0
    direction = 1
    for i in range(len(text)):
        result.append(fence[rail][i])
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction

    return ''.join(result)


def mod_inverse(a: int, m: int) -> Optional[int]:
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None


def affine_encrypt(text: str, key: str) -> str:
    try:
        a, b = map(int, key.split())
    except ValueError:
        raise ValueError("Key must be two integers: 'a b'")

    en_lower = "abcdefghijklmnopqrstuvwxyz"
    en_upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    ru_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

    result = []

    for char in text:
        if char in en_lower:
            m = 26
            if mod_inverse(a, m) is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            x = en_lower.index(char)
            y = (a * x + b) % m
            result.append(en_lower[y])
        elif char in en_upper:
            m = 26
            if mod_inverse(a, m) is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            x = en_upper.index(char)
            y = (a * x + b) % m
            result.append(en_upper[y])
        elif char in ru_lower:
            m = 33
            if mod_inverse(a, m) is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            x = ru_lower.index(char)
            y = (a * x + b) % m
            result.append(ru_lower[y])
        elif char in ru_upper:
            m = 33
            if mod_inverse(a, m) is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            x = ru_upper.index(char)
            y = (a * x + b) % m
            result.append(ru_upper[y])
        else:
            result.append(char)

    return ''.join(result)


def affine_decrypt(text: str, key: str) -> str:
    try:
        a, b = map(int, key.split())
    except ValueError:
        raise ValueError("Key must be two integers: 'a b'")

    en_lower = "abcdefghijklmnopqrstuvwxyz"
    en_upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    ru_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

    result = []

    for char in text:
        if char in en_lower:
            m = 26
            a_inv = mod_inverse(a, m)
            if a_inv is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            y = en_lower.index(char)
            x = (a_inv * (y - b)) % m
            result.append(en_lower[x])
        elif char in en_upper:
            m = 26
            a_inv = mod_inverse(a, m)
            if a_inv is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            y = en_upper.index(char)
            x = (a_inv * (y - b)) % m
            result.append(en_upper[x])
        elif char in ru_lower:
            m = 33
            a_inv = mod_inverse(a, m)
            if a_inv is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            y = ru_lower.index(char)
            x = (a_inv * (y - b)) % m
            result.append(ru_lower[x])
        elif char in ru_upper:
            m = 33
            a_inv = mod_inverse(a, m)
            if a_inv is None:
                raise ValueError(f"'a'={a} must be coprime with {m}")
            y = ru_upper.index(char)
            x = (a_inv * (y - b)) % m
            result.append(ru_upper[x])
        else:
            result.append(char)

    return ''.join(result)


def generate_affine_key() -> str:
    a_options = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    a = random.choice(a_options)
    b = random.randint(0, 25)
    return f"{a} {b}"


def adfgx_encrypt(text: str, key: str = None) -> str:
    text = text.upper().replace('J', 'I')
    result = []
    for char in text:
        if char in ADFGX_COORDS:
            result.append(ADFGX_COORDS[char])
        else:
            result.append('??')
    return ' '.join(result)


def adfgx_decrypt(text: str, key: str = None) -> str:
    reverse = {v: k for k, v in ADFGX_COORDS.items()}
    pairs = text.split()
    result = []
    for pair in pairs:
        if len(pair) == 2 and pair in reverse:
            result.append(reverse[pair])
        else:
            result.append('?')
    return ''.join(result)


COMMON_WORDS = {
    'en': ['the', 'and', 'that', 'have', 'for', 'not', 'with', 'you', 'this', 'but', 'his', 'her', 'are', 'was'],
    'ru': ['что', 'это', 'его', 'нее', 'был', 'была', 'как', 'все', 'она', 'они', 'мы', 'он', 'она', 'было']
}

FREQ_EN = {
    'e': 0.127, 't': 0.091, 'a': 0.082, 'o': 0.075, 'i': 0.070, 'n': 0.067, 's': 0.063,
    'h': 0.061, 'r': 0.060, 'd': 0.043, 'l': 0.040, 'c': 0.028, 'u': 0.028, 'm': 0.024,
    'w': 0.024, 'f': 0.022, 'g': 0.020, 'y': 0.020, 'p': 0.019, 'b': 0.015, 'v': 0.0098,
    'k': 0.0077, 'j': 0.0015, 'x': 0.0015, 'q': 0.00095, 'z': 0.00074
}

FREQ_RU = {
    'о': 0.11, 'е': 0.085, 'а': 0.079, 'и': 0.073, 'н': 0.067, 'т': 0.063, 'с': 0.055,
    'р': 0.047, 'в': 0.045, 'л': 0.042, 'к': 0.035, 'м': 0.030, 'д': 0.029, 'п': 0.026,
    'у': 0.025, 'я': 0.021, 'ы': 0.018, 'з': 0.017, 'ь': 0.016, 'ъ': 0.0004, 'б': 0.016,
    'г': 0.015, 'ч': 0.013, 'й': 0.011, 'х': 0.009, 'ж': 0.008, 'ю': 0.007, 'ш': 0.007,
    'щ': 0.003, 'ц': 0.004, 'э': 0.003, 'ф': 0.002
}


def score_text(text: str) -> Tuple[float, str]:
    text_lower = text.lower()
    score_en = 0.0
    score_ru = 0.0

    total_chars = 0
    freq = {}
    for char in text_lower:
        if char.isalpha():
            freq[char] = freq.get(char, 0) + 1
            total_chars += 1

    if total_chars == 0:
        return 0.0, 'unknown'

    for char, count in freq.items():
        ratio = count / total_chars
        if char in FREQ_EN:
            score_en += (1 - abs(FREQ_EN[char] - ratio)) * 2
        if char in FREQ_RU:
            score_ru += (1 - abs(FREQ_RU[char] - ratio)) * 2

    for word in COMMON_WORDS['en']:
        if word in text_lower:
            score_en += 3
    for word in COMMON_WORDS['ru']:
        if word in text_lower:
            score_ru += 3

    if score_en > score_ru:
        return score_en, 'en'
    else:
        return score_ru, 'ru'


def crack_caesar(text: str) -> List[Tuple[int, str, float, str]]:
    ru_lower = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    has_russian = any(char in ru_lower or char.upper() in ru_lower.upper() for char in text)

    max_shift = 32 if has_russian else 25
    alphabet_name = "Russian" if has_russian else "English"

    results = []
    for shift in range(1, max_shift + 1):
        decrypted = caesar_cipher(text, shift, decrypt=True)
        score, lang = score_text(decrypted)
        results.append((shift, decrypted, score, lang))

    results.sort(key=lambda x: x[2], reverse=True)
    return results


# ============= НОВЫЕ ШИФРЫ =============

def beaufort_cipher(text: str, key: str, decrypt: bool = False) -> str:
    """Beaufort Cipher — инверсия Vigenère: E(x) = (key - x) mod 26"""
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

        while key_index < len(key) and key[key_index].lower() not in alphabet:
            key_index += 1

        if key_index >= len(key):
            key_index = 0
            while key_index < len(key) and key[key_index].lower() not in alphabet:
                key_index += 1

        if key_index >= len(key):
            shift = 0
        else:
            key_char = key[key_index % len(key)].lower()
            shift = alphabet.index(key_char)
            key_index += 1

        idx = (shift - (ord(char) - base)) % size
        new_char = chr(idx + base)
        result.append(new_char)

    return ''.join(result)


def porta_cipher(text: str, key: str) -> str:
    """Porta Cipher — многоалфавитный шифр с 13 алфавитами"""
    if not all(c.isalpha() for c in key):
        raise ValueError("Key must contain only letters")

    key = key.upper()
    text = text.upper()
    result = []

    porta_table = {
        'A': 'NOPQRSTUVWXYZABCDEFGHIJKLM',
        'B': 'NOPQRSTUVWXYZABCDEFGHIJKLM',
        'C': 'OPQRSTUVWXYZABCDEFGHIJKLMN',
        'D': 'OPQRSTUVWXYZABCDEFGHIJKLMN',
        'E': 'PQRSTUVWXYZABCDEFGHIJKLMNO',
        'F': 'PQRSTUVWXYZABCDEFGHIJKLMNO',
        'G': 'QRSTUVWXYZABCDEFGHIJKLMNOP',
        'H': 'QRSTUVWXYZABCDEFGHIJKLMNOP',
        'I': 'RSTUVWXYZABCDEFGHIJKLMNOPQ',
        'J': 'RSTUVWXYZABCDEFGHIJKLMNOPQ',
        'K': 'STUVWXYZABCDEFGHIJKLMNOPQR',
        'L': 'STUVWXYZABCDEFGHIJKLMNOPQR',
        'M': 'TUVWXYZABCDEFGHIJKLMNOPQRS',
        'N': 'TUVWXYZABCDEFGHIJKLMNOPQRS',
        'O': 'UVWXYZABCDEFGHIJKLMNOPQRST',
        'P': 'UVWXYZABCDEFGHIJKLMNOPQRST',
        'Q': 'VWXYZABCDEFGHIJKLMNOPQRSTU',
        'R': 'VWXYZABCDEFGHIJKLMNOPQRSTU',
        'S': 'WXYZABCDEFGHIJKLMNOPQRSTUV',
        'T': 'WXYZABCDEFGHIJKLMNOPQRSTUV',
        'U': 'XYZABCDEFGHIJKLMNOPQRSTUVW',
        'V': 'XYZABCDEFGHIJKLMNOPQRSTUVW',
        'W': 'YZABCDEFGHIJKLMNOPQRSTUVWX',
        'X': 'YZABCDEFGHIJKLMNOPQRSTUVWX',
        'Y': 'ZABCDEFGHIJKLMNOPQRSTUVWXY',
        'Z': 'ZABCDEFGHIJKLMNOPQRSTUVWXY',
    }

    key_index = 0
    for char in text:
        if not char.isalpha():
            result.append(char)
            continue

        key_char = key[key_index % len(key)]
        cipher_alphabet = porta_table[key_char]
        plain_alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        pos = plain_alphabet.index(char)
        encrypted_char = cipher_alphabet[pos]
        result.append(encrypted_char)

        key_index += 1

    return ''.join(result)


def bifid_cipher(text: str, key: str, decrypt: bool = False) -> str:
    """Bifid Cipher — Polybius + Columnar Transposition"""
    key = key.upper().replace('J', 'I')
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    square = []
    used = set()

    for char in key:
        if char in alphabet and char not in used:
            used.add(char)
            square.append(char)

    for char in alphabet:
        if char not in used:
            used.add(char)
            square.append(char)

    coords = {}
    for i in range(5):
        for j in range(5):
            char = square[i*5 + j]
            coords[char] = (i, j)

    text = text.upper().replace('J', 'I')
    text = ''.join(c for c in text if c in coords)

    if decrypt:
        rows = []
        cols = []
        for char in text:
            r, c = coords[char]
            rows.append(r)
            cols.append(c)

        combined = rows + cols
        decrypted = []
        for i in range(0, len(combined), 2):
            if i+1 < len(combined):
                r, c = combined[i], combined[i+1]
                decrypted.append(square[r*5 + c])
        return ''.join(decrypted)

    else:
        rows = []
        cols = []
        for char in text:
            r, c = coords[char]
            rows.append(r)
            cols.append(c)

        combined = rows + cols
        encrypted = []
        for i in range(0, len(combined), 2):
            if i+1 < len(combined):
                r, c = combined[i], combined[i+1]
                encrypted.append(square[r*5 + c])
        return ''.join(encrypted)


# ================= СЛОВАРЬ ШИФРОВ =================

CIPHERS = {
    "caesar": {
        "name": "Caesar Cipher",
        "encrypt": lambda t, k: caesar_cipher(t, int(k), False),
        "decrypt": lambda t, k: caesar_cipher(t, int(k), True),
        "key_required": True,
        "key_type": "number (shift 1-25 for English, 1-32 for Russian)",
        "generate_key": lambda: str(random.randint(1, 25)),
        "description": {
            "en": "Shifts each letter by fixed positions. Simple substitution.",
            "ru": "Сдвигает каждую букву на фиксированное количество позиций."
        },
        "example_key": "3"
    },
    "rot13": {
        "name": "ROT13",
        "encrypt": rot13,
        "decrypt": rot13,
        "key_required": False,
        "description": {
            "en": "Shift by 13 — self-inverse. Common in forums.",
            "ru": "Сдвиг на 13 — самопротивоположный. Часто используется на форумах."
        }
    },
    "atbash": {
        "name": "Atbash Cipher",
        "encrypt": atbash_cipher,
        "decrypt": atbash_cipher,
        "key_required": False,
        "description": {
            "en": "Reverses alphabet: A↔Z, B↔Y, etc.",
            "ru": "Инвертирует алфавит: А↔Я, Б↔Ю и т.д."
        }
    },
    "vigenere": {
        "name": "Vigenere Cipher",
        "encrypt": lambda t, k: vigenere_cipher(t, k, False),
        "decrypt": lambda t, k: vigenere_cipher(t, k, True),
        "key_required": True,
        "key_type": "keyword (letters only)",
        "generate_key": lambda: ''.join(random.choices(string.ascii_uppercase, k=random.randint(5, 12))),
        "description": {
            "en": "Uses repeating keyword to shift letters. Poly-alphabetic.",
            "ru": "Использует повторяющееся ключевое слово для сдвига букв."
        },
        "example_key": "KEYWORD"
    },
    "xor": {
        "name": "XOR Cipher",
        "encrypt": xor_cipher,
        "decrypt": xor_cipher,
        "key_required": True,
        "key_type": "any string key",
        "generate_key": lambda: ''.join(random.choices(string.printable[:-5], k=random.randint(8, 16))),
        "description": {
            "en": "Bitwise XOR with key. Reversible if key is known.",
            "ru": "Побитовое XOR с ключом. Обратимо при известном ключе."
        },
        "example_key": "secret123"
    },
    "base64": {
        "name": "Base64",
        "encrypt": base64_encode,
        "decrypt": base64_decode,
        "key_required": False,
        "description": {
            "en": "Encodes binary data into ASCII string.",
            "ru": "Кодирует бинарные данные в ASCII-строку."
        }
    },
    "morse": {
        "name": "Morse Code",
        "encrypt": text_to_morse,
        "decrypt": morse_to_text,
        "key_required": False,
        "description": {
            "en": "Encodes text into dots and dashes.",
            "ru": "Кодирует текст в точки и тире."
        }
    },
    "enigma": {
        "name": "Enigma Machine",
        "encrypt": enigma_encrypt,
        "decrypt": enigma_decrypt,
        "key_required": True,
        "key_type": "rotor number and start letter, e.g.: 2 B",
        "generate_key": generate_enigma_start,
        "description": {
            "en": "WWII German cipher machine simulation.",
            "ru": "Симуляция немецкой шифровальной машины времён ВОВ."
        },
        "example_key": "2 B"
    }
}

if HAS_CRYPTO:
    CIPHERS["aes"] = {
        "name": "AES (Fernet)",
        "encrypt": aes_encrypt,
        "decrypt": aes_decrypt,
        "key_required": True,
        "key_type": "Fernet key (base64 string)",
        "generate_key": generate_aes_key,
        "description": {
            "en": "Modern symmetric encryption (128-bit).",
            "ru": "Современное симметричное шифрование (128-бит)."
        }
    }

    CIPHERS["aes256"] = {
        "name": "AES-256-CBC",
        "encrypt": lambda t, k: aes256_cbc_encrypt(t, k),
        "decrypt": lambda t, k: aes256_cbc_decrypt(t, k),
        "key_required": True,
        "key_type": "32-byte key (64 hex chars or any string)",
        "generate_key": generate_aes256_key,
        "description": {
            "en": "Real AES-256 in CBC mode. IV generated automatically.",
            "ru": "Настоящий AES-256 в режиме CBC. IV генерируется автоматически."
        }
    }

CIPHERS["rail_fence"] = {
    "name": "Rail Fence Cipher",
    "encrypt": rail_fence_encrypt,
    "decrypt": rail_fence_decrypt,
    "key_required": True,
    "key_type": "number of rails (integer > 1)",
    "description": {
        "en": "Writes text in zigzag pattern across rails, then reads row by row.",
        "ru": "Пишет текст зигзагом по рельсам, затем считывает построчно."
    },
    "example_key": "3"
}

CIPHERS["affine"] = {
    "name": "Affine Cipher",
    "encrypt": affine_encrypt,
    "decrypt": affine_decrypt,
    "key_required": True,
    "key_type": "two integers: 'a b' (a must be coprime with alphabet size)",
    "generate_key": generate_affine_key,
    "description": {
        "en": "Uses formula E(x) = (a*x + b) mod m. Supports English & Russian.",
        "ru": "Использует формулу E(x) = (a*x + b) mod m. Поддерживает русский и английский."
    },
    "example_key": "5 8"
}

CIPHERS["rsa_demo"] = {
    "name": "RSA (Demo)",
    "encrypt": lambda t, k: str(demo_rsa_encrypt(t, eval(k))),
    "decrypt": lambda t, k: demo_rsa_decrypt(eval(t), eval(k)),
    "key_required": True,
    "key_type": "public/private key as (e,n) or (d,n)",
    "generate_key": demo_rsa_keygen,
    "description": {
        "en": "Simplified RSA for educational purposes.",
        "ru": "Упрощённый RSA для образовательных целей."
    }
}

CIPHERS["bacon"] = {
    "name": "Bacon Cipher",
    "encrypt": lambda t, k: bacon_hide(t, k) if k else bacon_encrypt(t),
    "decrypt": lambda t, k: bacon_reveal(t) if k else bacon_decrypt(t),
    "key_required": False,
    "key_type": "optional: cover text for steganography",
    "description": {
        "en": "Hides message using uppercase/lowercase letters in cover text.",
        "ru": "Скрывает сообщение с помощью заглавных/строчных букв в тексте-контейнере."
    }
}

CIPHERS["playfair"] = {
    "name": "Playfair Cipher",
    "encrypt": playfair_encrypt,
    "decrypt": playfair_decrypt,
    "key_required": True,
    "key_type": "keyword (no J)",
    "description": {
        "en": "Encrypts pairs of letters using 5x5 grid.",
        "ru": "Шифрует пары букв с использованием сетки 5x5."
    },
    "example_key": "SECRET"
}

CIPHERS["hill"] = {
    "name": "Hill Cipher (2x2)",
    "encrypt": hill_encrypt,
    "decrypt": hill_decrypt,
    "key_required": True,
    "key_type": "4 numbers: a b c d (2x2 matrix, invertible mod 26)",
    "description": {
        "en": "Matrix-based cipher. Requires invertible key matrix.",
        "ru": "Матричный шифр. Требует обратимую ключевую матрицу."
    },
    "example_key": "5 8 17 3"
}

CIPHERS["vernam"] = {
    "name": "Vernam Cipher (One-Time Pad)",
    "encrypt": vernam_encrypt,
    "decrypt": vernam_decrypt,
    "key_required": True,
    "key_type": "key of same length (A-Z letters)",
    "generate_key": lambda: generate_random_key(20),
    "description": {
        "en": "Theoretically unbreakable if key is truly random and used once.",
        "ru": "Теоретически неразрушим, если ключ случаен и используется однократно."
    },
    "example_key": "RANDOMKEYTWENTYCHR"
}

CIPHERS["polybius"] = {
    "name": "Polybius Square",
    "encrypt": polybius_encrypt,
    "decrypt": polybius_decrypt,
    "key_required": False,
    "description": {
        "en": "Replaces letters with coordinates in 5x5 grid.",
        "ru": "Заменяет буквы координатами в сетке 5x5."
    }
}

CIPHERS["columnar"] = {
    "name": "Columnar Transposition Cipher",
    "encrypt": columnar_encrypt,
    "decrypt": columnar_decrypt,
    "key_required": True,
    "key_type": "keyword (defines column order)",
    "description": {
        "en": "Rearranges columns based on keyword order.",
        "ru": "Переставляет столбцы в порядке ключевого слова."
    },
    "example_key": "CRYPTO"
}

CIPHERS["adfgx"] = {
    "name": "ADFGX Cipher (no transposition)",
    "encrypt": adfgx_encrypt,
    "decrypt": adfgx_decrypt,
    "key_required": False,
    "description": {
        "en": "Historical WWI cipher (simplified version).",
        "ru": "Исторический шифр времён Первой мировой (упрощённая версия)."
    }
}

CIPHERS["beaufort"] = {
    "name": "Beaufort Cipher",
    "encrypt": lambda t, k: beaufort_cipher(t, k, False),
    "decrypt": lambda t, k: beaufort_cipher(t, k, True),
    "key_required": True,
    "key_type": "keyword (letters only)",
    "generate_key": lambda: ''.join(random.choices(string.ascii_uppercase, k=random.randint(5, 10))),
    "description": {
        "en": "Inverse of Vigenère. Formula: (key - char) mod 26.",
        "ru": "Инверсия Виженера. Формула: (ключ - символ) mod 26."
    },
    "example_key": "KEYWORD"
}

CIPHERS["porta"] = {
    "name": "Porta Cipher",
    "encrypt": porta_cipher,
    "decrypt": porta_cipher,
    "key_required": True,
    "key_type": "keyword (letters only)",
    "generate_key": lambda: ''.join(random.choices(string.ascii_uppercase, k=random.randint(4, 8))),
    "description": {
        "en": "Polyalphabetic cipher with 13 alphabets. Symmetric.",
        "ru": "Многоалфавитный шифр с 13 алфавитами. Самопротивоположный."
    },
    "example_key": "PORTA"
}

CIPHERS["bifid"] = {
    "name": "Bifid Cipher",
    "encrypt": lambda t, k: bifid_cipher(t, k, False),
    "decrypt": lambda t, k: bifid_cipher(t, k, True),
    "key_required": True,
    "key_type": "keyword (no J)",
    "generate_key": lambda: ''.join(random.choices("ABCDEFGHIKLMNOPQRSTUVWXYZ", k=random.randint(6, 10))),
    "description": {
        "en": "Combines Polybius square and transposition.",
        "ru": "Комбинирует квадрат Полибия и транспозицию."
    },
    "example_key": "CRYPTO"
}