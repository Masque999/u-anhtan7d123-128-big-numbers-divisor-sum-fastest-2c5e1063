import os
from math import gcd, isqrt

# Deterministic Miller-Rabin bases for every integer below 2**64.
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit + 1:step] = b"\x00" * ((limit - start) // step + 1)
    return [i for i in range(limit + 1) if sieve[i]]


PRIMES = small_primes()


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    """One nontrivial factor of composite n, by Brent's Pollard rho."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = c + 1
        r = 1
        q = 1
        g = 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = m if m < r - k else r - k
                for _ in range(take):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def collect(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        collect(root, out)
        collect(root, out)
        return
    d = rho(n)
    collect(d, out)
    collect(n // d, out)


def sigma(x):
    factors = []
    n = x
    for p in PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            factors.append(p)
            n //= p
        if n == 1:
            break
    if n > 1:
        collect(n, factors)
    factors.sort()
    total = 1
    i = 0
    while i < len(factors):
        p = factors[i]
        term = 1
        power = 1
        while i < len(factors) and factors[i] == p:
            power *= p
            term += power
            i += 1
        total *= term
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    cache = {}
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as handle:
            numbers = [int(tok) for tok in handle.read().split()]
        count = numbers[0] if numbers else 0
        lines = []
        for value in numbers[1:1 + count]:
            answer = cache.get(value)
            if answer is None:
                answer = str(sigma(value))
                cache[value] = answer
            lines.append(answer)
        text = "\n".join(lines) + ("\n" if lines else "")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w", encoding="ascii", newline="\n") as handle:
            handle.write(text)
        with open(out_path, "r", encoding="ascii") as handle:
            if handle.read() != text:
                raise RuntimeError("output read-back mismatch")


if __name__ == "__main__":
    main()
