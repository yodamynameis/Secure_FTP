# Secure File Transfer Application

## Features
- **True End-to-End Encryption**: Files are encrypted directly in your mobile browser (using WebCrypto API AES-256 GCM) before ever leaving your device.
- **Native Destination Prompts**: The laptop server naturally prompts you (via native OS dialog) to choose exactly where to save each incoming file.
- **Multi-client Socket Server**: Rock-solid custom socket protocol.
- **Authentication System**: Secure validation before data is accepted.
- **File Integrity Checks**: SHA-256 cryptographic hashing to ensure zero data corruption.
- **Futuristic Cyber UI**: A sleek, dark matrix-style interface optimized for mobile and desktop.
- **QR Code Connectivity**: Effortless zero-config LAN tunneling using QR codes.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```
*(Ensure you have `cryptography`, `flask`, `qrcode`, and `pillow` installed)*

2. Create a `.env` file in the root directory and add your AES key:
```env
AES_KEY=your_base64_encoded_key_here
```
*(You can generate one using Python: `import os, base64; print(base64.b64encode(os.urandom(32)).decode())`)*

## Changing Credentials

To change the default username and password, open `utils/auth.py`. 
Currently, the credentials are hardcoded or verified inside the `authenticate(username, password)` function. Update the strings inside that function to match your desired `AUTH_ID` and `AUTH_KEY`.

## Run

To start the entire system (both the secure socket server and the web interface), simply run:

```bash
python run.py
```

### Establish Connection
- Open a browser on your **laptop** and go to `http://127.0.0.1:5000`
- You will see the **Connect Your Phone** QR Code. 
- Scan the QR Code with your **mobile phone** to open the secure upload portal.
- Default Username: `admin`
- Default Password: `admin`

## Encryption Architecture

1. **Browser Encrypts**: When you select a file on your phone, the browser’s native `WebCrypto API` encrypts the raw file buffer using AES-256 GCM and a random 12-byte IV.
2. **Transit**: The encrypted blob, IV, and SHA-256 hash are sent over your Local Area Network to the Flask server. The raw file data *never* touches the network.
3. **Socket Relay**: Flask acts purely as a relay, forwarding the encrypted blob to the Python socket server (`server.py`).
4. **Decryption & Prompt**: The Socket server verifies the credentials, decrypts the blob using the shared `.env` key, and pops up a native window on your laptop asking where you want to save the pristine data.

## Notes
- Ensure your phone and laptop are on the same Wi-Fi network.
- Do not expose this app to the public internet without wrapping the Flask server in an SSL (HTTPS) proxy, as credentials could be intercepted.