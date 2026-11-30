# Secure Document Sharing System

## Overview
An educational file-sharing prototype using hybrid encryption:
- AES-256-GCM encrypts file contents and authenticates them.
- RSA-OAEP (SHA-256) protects the randomly generated AES key for the recipient.
- The package includes the wrapped key, nonce, ciphertext/tag and original filename.

## Requirements
Python 3.10+ recommended.

## Run
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Workflow
1. Generate a demonstration RSA key pair in the app; download both files.
2. Encrypt a file using the intended recipient's public key.
3. Send the encrypted `.sds.json` package to the recipient.
4. Recipient uploads their private key and the package, then downloads the decrypted file only if authentication succeeds.

## Package format
JSON fields: `format`, `filename`, `wrapped_key`, `nonce`, `ciphertext`.
Binary fields are Base64 encoded. AES-GCM ciphertext includes its authentication tag.

## Limitations and safety
- Classroom prototype only; not a production secure file-transfer service.
- The generated private key is unencrypted in this demo; protect it carefully.
- This does not authenticate the public key's owner. Verify public-key fingerprints through a trusted channel.
- No key revocation, secure storage, malware scanning, access controls, or secure deletion.
- AES-GCM nonce must be unique for a given key; the app creates a fresh random key for every file operation.
- Use only synthetic or authorized data.
