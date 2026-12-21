# DeSecShare

**Live app:** [desecshare.onrender.com](https://desecshare.onrender.com)

DeSecShare encrypts a file, splits the encrypted data across three simulated nodes, and lets you preview or download the file using its key.

## How to use

1. Select a file and choose **Distribute & Encrypt File**.
2. Copy and save the generated key. You need it to access the file again.
3. Use the filename and key to preview or download the file.

## Run locally

You need Python 3.10 or newer.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

## Security

Files use AES-256-GCM with a new random key for each upload. Save the key safely; DeSecShare cannot recover it. This is a proof of concept: the storage nodes are local folders, and the server handles plaintext while uploading and restoring files. Avoid uploading sensitive files.
