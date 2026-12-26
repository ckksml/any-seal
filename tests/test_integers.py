"""BFV and BGV, the exact schemes on integers."""

import numpy as np
import pytest

import any_seal as seal

N = 8192


@pytest.mark.parametrize("scheme", ["bfv", "bgv"])
def test_encrypt_multiply_rotate_decrypt(scheme):
    parms = seal.EncryptionParameters(getattr(seal.scheme_type, scheme))
    parms.set_poly_modulus_degree(N)
    parms.set_coeff_modulus(seal.CoeffModulus.BFVDefault(N))
    parms.set_plain_modulus(seal.PlainModulus.Batching(N, 20))
    context = seal.SEALContext(parms)
    assert context.parameters_set()
    keygen = seal.KeyGenerator(context)
    encoder, evaluator = seal.BatchEncoder(context), seal.Evaluator(context)
    encryptor = seal.Encryptor(context, keygen.create_public_key())
    decryptor = seal.Decryptor(context, keygen.secret_key())

    rng = np.random.default_rng(0)
    x, y = rng.integers(-500, 500, N), rng.integers(-500, 500, N)
    a, b = (encryptor.encrypt(encoder.encode(v)) for v in (x, y))

    def decrypt(ciphertext):
        assert decryptor.invariant_noise_budget(ciphertext) > 0
        return np.asarray(encoder.decode(decryptor.decrypt(ciphertext)))

    np.testing.assert_array_equal(decrypt(evaluator.add(a, b)), x + y)
    product = evaluator.multiply(a, b)
    evaluator.relinearize_inplace(product, keygen.create_relin_keys())
    np.testing.assert_array_equal(decrypt(product), x * y)  # exact, unlike CKKS

    galois_keys = seal.GaloisKeys()
    keygen.create_galois_keys([1], galois_keys)
    # the vector is a matrix of two rows, which rotate separately
    np.testing.assert_array_equal(decrypt(evaluator.rotate_rows(a, 1, galois_keys)),
                                  np.roll(x.reshape(2, -1), -1, axis=1).ravel())
