"""
Benchmark script for measuring cryptographic operation performance.

This script measures and compares the performance of:
- Password hashing: SHA-256 vs MD5
- Data encryption: AES vs RSA

Results are printed to console and can be saved for plotting with matplotlib.
This script is designed for academic thesis analysis.

Usage:
    python tests/benchmark.py
"""

import time
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import crypto_hash
import crypto_encrypt


def benchmark_hashing(iterations: int = 1000, password: str = "TestPassword123!@#"):
    """
    Benchmark password hashing algorithms (SHA-256 vs MD5).
    
    Args:
        iterations: Number of iterations to run
        password: Password to hash
    
    Returns:
        dict: Results with average times for each algorithm
    """
    print(f"\n{'='*60}")
    print(f"BENCHMARK: Password Hashing ({iterations} iterations)")
    print(f"{'='*60}")
    
    results = {}
    
    # Benchmark SHA-256
    print(f"\nTesting SHA-256...")
    start_time = time.perf_counter()
    for _ in range(iterations):
        crypto_hash.hash_password_sha256(password)
    end_time = time.perf_counter()
    sha256_time = (end_time - start_time) / iterations
    results['sha256'] = sha256_time
    print(f"Average time per hash: {sha256_time*1000:.4f} ms")
    print(f"Total time: {(end_time - start_time)*1000:.2f} ms")
    
    # Benchmark MD5
    print(f"\nTesting MD5...")
    start_time = time.perf_counter()
    for _ in range(iterations):
        crypto_hash.hash_password_md5(password)
    end_time = time.perf_counter()
    md5_time = (end_time - start_time) / iterations
    results['md5'] = md5_time
    print(f"Average time per hash: {md5_time*1000:.4f} ms")
    print(f"Total time: {(end_time - start_time)*1000:.2f} ms")
    
    # Compare results
    print(f"\n{'='*60}")
    print("COMPARISON:")
    print(f"{'='*60}")
    if md5_time > 0:
        speedup = sha256_time / md5_time
        print(f"SHA-256 is {speedup:.2f}x {'slower' if speedup > 1 else 'faster'} than MD5")
    print(f"\nNote: MD5 is cryptographically broken and should not be used in production.")
    print(f"      SHA-256 is recommended for password hashing.")
    
    return results


def benchmark_encryption(iterations: int = 100, data_sizes: list = None):
    """
    Benchmark data encryption algorithms (AES vs RSA).
    
    Args:
        iterations: Number of iterations to run for each data size
        data_sizes: List of data sizes in bytes to test (default: [10, 100, 1000])
    
    Returns:
        dict: Results with average times for each algorithm and data size
    """
    if data_sizes is None:
        data_sizes = [10, 100, 1000]  # Small sizes suitable for RSA
    
    print(f"\n{'='*60}")
    print(f"BENCHMARK: Data Encryption ({iterations} iterations per size)")
    print(f"{'='*60}")
    
    results = {'aes': {}, 'rsa': {}}
    
    for size in data_sizes:
        # Generate test data
        test_data = "A" * size
        
        print(f"\n{'='*60}")
        print(f"Data size: {size} bytes")
        print(f"{'='*60}")
        
        # Benchmark AES
        print(f"\nTesting AES-256...")
        encrypted_aes = None
        start_time = time.perf_counter()
        for _ in range(iterations):
            encrypted_aes = crypto_encrypt.encrypt_aes(test_data)
        end_time = time.perf_counter()
        aes_encrypt_time = (end_time - start_time) / iterations
        results['aes'][f'encrypt_{size}'] = aes_encrypt_time
        print(f"Average encryption time: {aes_encrypt_time*1000:.4f} ms")
        
        start_time = time.perf_counter()
        for _ in range(iterations):
            crypto_encrypt.decrypt_aes(encrypted_aes)
        end_time = time.perf_counter()
        aes_decrypt_time = (end_time - start_time) / iterations
        results['aes'][f'decrypt_{size}'] = aes_decrypt_time
        print(f"Average decryption time: {aes_decrypt_time*1000:.4f} ms")
        print(f"Total (encrypt+decrypt): {(aes_encrypt_time + aes_decrypt_time)*1000:.4f} ms")
        
        # Benchmark RSA (only for small data)
        if size <= 245:  # RSA limit for 2048-bit key
            print(f"\nTesting RSA-2048...")
            try:
                encrypted_rsa = None
                start_time = time.perf_counter()
                for _ in range(iterations):
                    encrypted_rsa = crypto_encrypt.encrypt_rsa(test_data)
                end_time = time.perf_counter()
                rsa_encrypt_time = (end_time - start_time) / iterations
                results['rsa'][f'encrypt_{size}'] = rsa_encrypt_time
                print(f"Average encryption time: {rsa_encrypt_time*1000:.4f} ms")
                
                start_time = time.perf_counter()
                for _ in range(iterations):
                    crypto_encrypt.decrypt_rsa(encrypted_rsa)
                end_time = time.perf_counter()
                rsa_decrypt_time = (end_time - start_time) / iterations
                results['rsa'][f'decrypt_{size}'] = rsa_decrypt_time
                print(f"Average decryption time: {rsa_decrypt_time*1000:.4f} ms")
                print(f"Total (encrypt+decrypt): {(rsa_encrypt_time + rsa_decrypt_time)*1000:.4f} ms")
                
                # Compare
                if rsa_encrypt_time > 0:
                    speedup_encrypt = rsa_encrypt_time / aes_encrypt_time
                    speedup_decrypt = rsa_decrypt_time / aes_decrypt_time
                    print(f"\nRSA encryption is {speedup_encrypt:.2f}x slower than AES")
                    print(f"RSA decryption is {speedup_decrypt:.2f}x slower than AES")
            except Exception as e:
                print(f"RSA encryption failed: {e}")
        else:
            print(f"\nSkipping RSA for {size} bytes (data too large for RSA)")
            print(f"RSA maximum size: ~245 bytes for 2048-bit key")
    
    print(f"\n{'='*60}")
    print("SUMMARY:")
    print(f"{'='*60}")
    print("AES is significantly faster than RSA for data encryption.")
    print("RSA is typically used for encrypting keys or small data.")
    print("AES is recommended for encrypting user data (bulk encryption).")
    
    return results


def save_results_to_file(hashing_results: dict, encryption_results: dict, filename: str = "benchmark_results.txt"):
    """
    Save benchmark results to a text file for later analysis.
    
    Args:
        hashing_results: Results from hashing benchmark
        encryption_results: Results from encryption benchmark
        filename: Output filename
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_path = os.path.join(project_root, filename)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("BENCHMARK RESULTS\n")
        f.write("=" * 60 + "\n\n")

        f.write("PASSWORD HASHING:\n")
        f.write("-" * 60 + "\n")
        if "sha256" in hashing_results:
            f.write(f"SHA256: {hashing_results['sha256']*1000:.6f} ms per hash\n")
        if "md5" in hashing_results:
            f.write(f"MD5: {hashing_results['md5']*1000:.6f} ms per hash\n")

        f.write("\n\nDATA ENCRYPTION:\n")
        f.write("-" * 60 + "\n")

        for algo in ["aes", "rsa"]:
            if algo in encryption_results and encryption_results[algo]:
                f.write(f"\n{algo.upper()}:\n")
                for key, time_perf in encryption_results[algo].items():
                    f.write(f"  {key}: {time_perf*1000:.6f} ms\n")

    print(f"\nResults saved to {out_path}")



def main():
    """Run all benchmarks."""
    print("\n" + "="*60)
    print("CRYPTOGRAPHIC OPERATIONS BENCHMARK")
    print("Prototype for Engineering Thesis")
    print("="*60)
    
    # Benchmark hashing
    hashing_results = benchmark_hashing(iterations=1000)
    
    # Benchmark encryption
    encryption_results = benchmark_encryption(iterations=100, data_sizes=[10, 100, 200])
    
    # Save results
    save_results_to_file(hashing_results, encryption_results)
    
    print("\n" + "="*60)
    print("BENCHMARK COMPLETE")
    print("="*60)
    print("\nTo plot results with matplotlib, use the saved data from benchmark_results.txt")


if __name__ == "__main__":
    main()

