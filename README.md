# DeSecShare 🔐

**Live app:** [desecshare.onrender.com](https://desecshare.onrender.com)

**Project documentation:** [sakthidevi1304.github.io/DeSecShare](https://sakthidevi1304.github.io/DeSecShare/)

DeSecShare is a secure file-sharing application that encrypts uploaded files using AES-256-GCM, splits the encrypted data into three parts, and distributes them across simulated storage nodes. Users can later reconstruct, preview, or download their original files using the generated encryption key.

<img width="1916" height="910" alt="image" src="https://github.com/user-attachments/assets/4aee5922-fecf-4760-9619-21825d6e9c3a" />

## Features

- AES-256-GCM file encryption.
- Unique random encryption key for each upload.
- Splits encrypted files into three chunks.
- Distributes chunks across three simulated storage nodes.
- File reconstruction using the original filename and encryption key.
- File preview and download.

## Project Structure


## Technology Stack

- Python
- Flask
- HTML, CSS, JavaScript
- AES-256-GCM
- Cryptography

## Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/sakthidevi1304/DeSecShare.git
cd DeSecShare
```

**2. Create and activate virtual environment**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Start the application**

```bash
python app.py
```

Open http://127.0.0.1:5000

## Security Note

Save the generated encryption key safely. It cannot be recovered if lost. This is a proof-of-concept application using simulated local storage nodes. Avoid uploading sensitive files.

---

**GitHub:** https://github.com/sakthidevi1304/DeSecShare
