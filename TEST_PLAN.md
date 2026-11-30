# Manual test checklist (perform in the Streamlit app)
1. Encrypt/decrypt a small text file using the matching key pair: expected original bytes.
2. Use a different private key: expected rejection.
3. Modify ciphertext in the package: expected authentication rejection.
4. Modify nonce: expected rejection.
5. Modify wrapped AES key: expected rejection.
6. Try malformed JSON or wrong format label: expected rejection.
7. Try an empty file: expected valid empty output after decryption.
8. Try a larger file: expected successful round trip; note performance depends on device.
