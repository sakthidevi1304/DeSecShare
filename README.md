# DeSecShare

DeSecShare is a Flask proof of concept for encrypting a file and splitting the encrypted bytes across three local simulated storage nodes. The browser can then request a text preview or reconstruct and download the original file.

## Requirements

- Python 3.10 or newer
- pip

## Run locally

Open PowerShell in the project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. Stop the server with `Ctrl+C`.

If PowerShell does not allow virtual environment activation, use the venv executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## Use

1. Choose a file and select **Distribute & Encrypt File**.
2. Save the generated key somewhere safe. The app cannot recover it.
3. Use the filled filename and key to preview a text file or reconstruct and download it.
4. Open **Simulated Admin Panel** to see chunk filenames on the local nodes.

Uploading another file with the same sanitized filename replaces its previous chunks. The demo stores encrypted chunks under `simulated_nodes/node_1`, `node_2`, and `node_3`. Reconstructed plaintext is returned directly to the browser and is not written to the `downloads` directory.

## Configuration

The app reads these optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `DESECSHARE_MAX_UPLOAD_MB` | `50` | Maximum request size in megabytes |
| `PORT` | `5000` | Local Flask port |

Example for the current PowerShell session:

```powershell
$env:DESECSHARE_MAX_UPLOAD_MB = "25"
$env:PORT = "5000"
python app.py
```

## Security notes and limitations

- Files use AES-256-GCM with a fresh cryptographically random key and nonce for each upload. GCM verifies ciphertext integrity during reconstruction.
- The key is returned to the browser after upload and must be saved by the user. It is not stored by the app.
- Filenames are sanitized before being used for storage, upload size is limited, Flask debug mode is off, and the simulated admin listing only accepts loopback requests.
- This is a local proof of concept, not a production file-sharing service. The Flask server receives plaintext during upload and reconstruction, and the simulated nodes are folders on the same machine. There is no user authentication, rate limiting, distributed node transport, or production deployment hardening. Do not expose it to the public internet or upload sensitive files.
- Existing chunks created by older versions using AES-CBC are incompatible with the current AES-GCM format. Upload those files again to use them with this version.

## Project layout

```text
app.py                  Flask routes and encryption workflow
templates/index.html    Single-page upload, preview, and download interface
static/style.css        Responsive visual styling
simulated_nodes/        Local encrypted chunks (ignored by Git)
downloads/              Local output directory from older versions (ignored by Git)
requirements.txt        Python dependencies
```
