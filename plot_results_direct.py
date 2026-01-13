import matplotlib.pyplot as plt

# Import your benchmark functions
from tests.benchmark import benchmark_hashing, benchmark_encryption


OUTPUT_FILE = "wykres_rysunek_5_3.png"


def main():
    # Run benchmarks (same as in your benchmark.py)
    hashing_results = benchmark_hashing(iterations=1000)
    encryption_results = benchmark_encryption(iterations=100, data_sizes=[10])

    # Hashing in ms
    sha_ms = hashing_results["sha256"] * 1000
    md5_ms = hashing_results["md5"] * 1000

    # Encryption totals (enc+dec) for 10 bytes in ms
    size = 10
    aes_total = (encryption_results["aes"][f"encrypt_{size}"] + encryption_results["aes"][f"decrypt_{size}"]) * 1000

    rsa_total = None
    if f"encrypt_{size}" in encryption_results["rsa"] and f"decrypt_{size}" in encryption_results["rsa"]:
        rsa_total = (encryption_results["rsa"][f"encrypt_{size}"] + encryption_results["rsa"][f"decrypt_{size}"]) * 1000

    labels = ["SHA-256 (hash)", "MD5 (hash)", f"AES-256 (enc+dec, {size}B)"]
    values = [sha_ms, md5_ms, aes_total]

    if rsa_total is not None:
        labels.append(f"RSA-2048 (enc+dec, {size}B)")
        values.append(rsa_total)

    plt.figure(figsize=(10, 5))
    plt.bar(labels, values)
    plt.yscale("log")
    plt.ylabel("Czas [ms] (skala logarytmiczna)")
    plt.title("Porównanie czasu wykonania algorytmów kryptograficznych")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()

    plt.savefig(OUTPUT_FILE, dpi=200)
    plt.show()
    print(f"Zapisano wykres do pliku: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
