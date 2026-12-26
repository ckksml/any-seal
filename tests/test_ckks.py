"""The installed wheel loads and computes on CKKS ciphertexts."""

import numpy as np
import pytest

import ckksml_seal as seal

SCALE = 2.0**40
X = [0.25, 0.5, -1.0, 2.0, 1.5, -0.75, 0.0, 3.0]


@pytest.fixture(scope="module")
def ckks():
    parms = seal.EncryptionParameters(seal.scheme_type.ckks)
    parms.set_poly_modulus_degree(8192)
    parms.set_coeff_modulus(seal.CoeffModulus.Create(8192, [60, 40, 40, 60]))
    context = seal.SEALContext(parms)
    assert context.parameters_set()
    keygen = seal.KeyGenerator(context)
    encoder = seal.CKKSEncoder(context)
    encryptor = seal.Encryptor(context, keygen.create_public_key())
    decryptor = seal.Decryptor(context, keygen.secret_key())

    def encrypt(values):
        padded = np.zeros(encoder.slot_count())
        padded[:len(values)] = values
        return encryptor.encrypt(encoder.encode(padded, SCALE))

    def decrypt(ciphertext):
        return np.asarray(encoder.decode(decryptor.decrypt(ciphertext)))[:len(X)]

    return context, keygen, seal.Evaluator(context), encrypt, decrypt


def test_encrypt_multiply_rotate_decrypt(ckks):
    _, keygen, evaluator, encrypt, decrypt = ckks
    ciphertext = encrypt(X)
    np.testing.assert_allclose(decrypt(ciphertext), X, atol=1e-5)

    square = evaluator.square(ciphertext)
    evaluator.relinearize_inplace(square, keygen.create_relin_keys())
    evaluator.rescale_to_next_inplace(square)
    np.testing.assert_allclose(decrypt(square), np.square(X), atol=1e-5)

    galois_keys = seal.GaloisKeys()
    keygen.create_galois_keys([1], galois_keys)
    rotated = evaluator.rotate_vector(ciphertext, 1, galois_keys)
    np.testing.assert_allclose(decrypt(rotated), X[1:] + [0.0], atol=1e-5)


def test_serialization_round_trip(ckks):
    context, _, _, encrypt, decrypt = ckks
    data = bytes(encrypt(X).to_string())
    np.testing.assert_allclose(decrypt(context.from_cipher_str(data)), X, atol=1e-5)


def test_128_bit_security_is_enforced():
    parms = seal.EncryptionParameters(seal.scheme_type.ckks)
    parms.set_poly_modulus_degree(4096)
    parms.set_coeff_modulus(seal.CoeffModulus.Create(4096, [60, 40, 60]))  # 160 bits, against 109 allowed
    assert not seal.SEALContext(parms).parameters_set()
