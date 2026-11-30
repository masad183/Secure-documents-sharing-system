flowchart TD
 A[Sender selects file] --> B[Generate fresh AES-256 key and nonce]
 B --> C[AES-GCM encrypt and authenticate file]
 C --> D[Recipient public key wraps AES key with RSA-OAEP]
 D --> E[Export package: wrapped key, nonce, ciphertext, filename]
 E --> F[Recipient imports private key and package]
 F --> G[Unwrap AES key]
 G --> H[AES-GCM verifies and decrypts]
 H --> I[Download plaintext only after verification]
