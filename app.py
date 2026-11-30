import streamlit as st
import json, base64, io
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

st.set_page_config(page_title="Secure Document Sharing", page_icon="🔐")
st.title("🔐 Secure Document Sharing System")
st.caption("Educational prototype — encrypt files for an intended recipient and detect tampering.")

def b64e(b): return base64.b64encode(b).decode("ascii")
def b64d(s): return base64.b64decode(s.encode("ascii"))

with st.expander("1) Generate a recipient key pair", expanded=True):
    if st.button("Generate RSA key pair (demo)"):
        private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        priv = private_key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption())
        pub = private_key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        st.session_state["private_key"] = priv
        st.session_state["public_key"] = pub
    if "public_key" in st.session_state:
        st.download_button("Download public key", st.session_state["public_key"],
                          "recipient_public.pem", mime="application/x-pem-file")
        st.download_button("Download private key (keep secure)", st.session_state["private_key"],
                          "recipient_private.pem", mime="application/x-pem-file")
        st.warning("This demo private key is not password-protected. Store it safely and do not share it.")

with st.expander("2) Encrypt a file", expanded=True):
    pub_file = st.file_uploader("Recipient public key (PEM)", type=["pem"], key="pub_upload")
    plaintext = st.file_uploader("Choose file to encrypt", key="plain_upload")
    if st.button("Encrypt file", disabled=(pub_file is None or plaintext is None)):
        try:
            public_key = serialization.load_pem_public_key(pub_file.getvalue())
            if not isinstance(public_key, rsa.RSAPublicKey):
                raise ValueError("The uploaded key is not an RSA public key.")
            data = plaintext.getvalue()
            aes_key = AESGCM.generate_key(bit_length=256)
            nonce = AESGCM.generate_key(bit_length=128)[:12] if False else __import__("os").urandom(12)
            ciphertext = AESGCM(aes_key).encrypt(nonce, data, None)
            wrapped_key = public_key.encrypt(aes_key, padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))
            package = {"format":"SDS1", "filename":plaintext.name,
                       "wrapped_key":b64e(wrapped_key), "nonce":b64e(nonce),
                       "ciphertext":b64e(ciphertext)}
            out = json.dumps(package, indent=2).encode()
            st.success("Encryption completed. The package contains encrypted data and a protected AES key.")
            st.download_button("Download encrypted package", out,
                              plaintext.name + ".sds.json", mime="application/json")
        except Exception as e:
            st.error("Encryption failed. Check the key and input file. Details: " + str(e))

with st.expander("3) Decrypt and verify", expanded=True):
    priv_file = st.file_uploader("Recipient private key (PEM)", type=["pem"], key="priv_upload")
    package_file = st.file_uploader("Encrypted package (.json)", type=["json"], key="package_upload")
    if st.button("Decrypt package", disabled=(priv_file is None or package_file is None)):
        try:
            private_key = serialization.load_pem_private_key(priv_file.getvalue(), password=None)
            if not isinstance(private_key, rsa.RSAPrivateKey):
                raise ValueError("The uploaded key is not an RSA private key.")
            pkg = json.loads(package_file.getvalue())
            if pkg.get("format") != "SDS1":
                raise ValueError("Unsupported package format.")
            wrapped_key = b64d(pkg["wrapped_key"])
            nonce = b64d(pkg["nonce"])
            ciphertext = b64d(pkg["ciphertext"])
            aes_key = private_key.decrypt(wrapped_key, padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))
            plaintext = AESGCM(aes_key).decrypt(nonce, ciphertext, None)
            name = pkg.get("filename", "decrypted_file")
            st.success("Authentication passed. The file was decrypted successfully.")
            st.download_button("Download decrypted file", plaintext, name, mime="application/octet-stream")
        except Exception:
            st.error("Decryption/authentication failed. Wrong key, corrupted package, or unsupported input.")
