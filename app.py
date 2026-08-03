import os
import math
import base64
from flask import Flask, request, render_template, jsonify, send_from_directory
from Cryptodome.Cipher import AES
from Cryptodome.Util.Padding import pad, unpad
from Cryptodome.Random import get_random_bytes

app = Flask(__name__)


NODE_DIRECTORIES = [
    'simulated_nodes/node_1', 
    'simulated_nodes/node_2', 
    'simulated_nodes/node_3'
]
DOWNLOAD_DIR = 'downloads'
NUM_NODES = len(NODE_DIRECTORIES)



def encrypt_and_split(file_data, filename, file_key):
    """Encrypts data with AES, then splits it into chunks."""
    
    
    try:
        
        key_bytes = base64.b64decode(file_key.encode('utf-8'))[:16] 
    except Exception as e:
        print(f"Key error: {e}. Using a fallback.")
        key_bytes = b'default_key_1234' 
    
    iv = b'ThisIsAStaticIVV' 
    
    
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv)
    padded_data = pad(file_data, AES.block_size)
    encrypted_data = iv + cipher.encrypt(padded_data) 
    
    
    chunk_size = math.ceil(len(encrypted_data) / NUM_NODES)
    chunks = []
    for i in range(0, len(encrypted_data), chunk_size):
        chunks.append(encrypted_data[i:i + chunk_size])
        
    
    for node_dir in NODE_DIRECTORIES:
        for i in range(NUM_NODES * 2): 
            chunk_filename = f"{filename}.chunk{i}"
            chunk_path = os.path.join(node_dir, chunk_filename)
            if os.path.exists(chunk_path):
                os.remove(chunk_path)
                
    for i, chunk in enumerate(chunks):
        node_dir = NODE_DIRECTORIES[i % NUM_NODES]
        chunk_filename = f"{filename}.chunk{i}"
        os.makedirs(node_dir, exist_ok=True)
        with open(os.path.join(node_dir, chunk_filename), 'wb') as f:
            f.write(chunk)
            
    print(f"Encrypted and split '{filename}' into {len(chunks)} chunks.")

def reassemble_and_decrypt(filename, file_key):
    """Finds chunks, reassembles them, and decrypts the data."""
    
    
    reassembled_data = b''
    chunk_index = 0
    while True:
        chunk_found = False
        for node_dir in NODE_DIRECTORIES:
            chunk_filename = f"{filename}.chunk{chunk_index}"
            chunk_path = os.path.join(node_dir, chunk_filename)
            
            if os.path.exists(chunk_path):
                with open(chunk_path, 'rb') as f:
                    reassembled_data += f.read()
                chunk_index += 1
                chunk_found = True
                break 
        
        if not chunk_found:
            if chunk_index == 0: return None 
            break 

    if not reassembled_data:
        return None

    
    try:
        
        key_bytes = base64.b64decode(file_key.encode('utf-8'))[:16]
        
        
        iv = reassembled_data[:16]
        encrypted_data = reassembled_data[16:]
        
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv)
        decrypted_padded_data = cipher.decrypt(encrypted_data)
        decrypted_data = unpad(decrypted_padded_data, AES.block_size)
    except (ValueError, KeyError) as e:
        print(f"Error during decryption: {e}. Possibly wrong key or corrupted data.")
        return None

    
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    output_path = os.path.join(DOWNLOAD_DIR, filename)
    with open(output_path, 'wb') as f:
        f.write(decrypted_data)
        
    print(f"Reassembled and decrypted '{filename}' successfully.")
    return output_path

# --- Web Routes ---

@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handles file upload, encryption, and splitting."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file:
        file_data = file.read()
        filename = file.filename
        
        
        file_key = base64.b64encode(filename.encode('utf-8') + b"some_secret_salt").decode('utf-8')
        
        encrypt_and_split(file_data, filename, file_key)
        
        
        return jsonify({
            'message': f'File "{filename}" encrypted and distributed successfully!',
            'filename': filename,
            'key': file_key
        }), 200

@app.route('/download', methods=['POST'])
def download_file():
    """Handles file reassembly and decryption."""
    data = request.get_json()
    filename = data.get('filename')
    file_key = data.get('key') 
    
    if not filename or not file_key:
        return jsonify({'error': 'Filename and Key are required'}), 400
        
    download_path = reassemble_and_decrypt(filename, file_key) 
    
    if download_path:
        return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)
    else:
        return jsonify({'error': f'Invalid key or file chunks missing.'}), 404

@app.route('/preview', methods=['POST'])
def preview_file():
    """Handles file reassembly, decryption, and returns text content."""
    data = request.get_json()
    filename = data.get('filename')
    file_key = data.get('key') 

    if not filename or not file_key:
        return jsonify({'error': 'Filename and Key are required'}), 400
        
    download_path = reassemble_and_decrypt(filename, file_key) 
    
    if download_path:
        try:
            
            with open(download_path, 'r', encoding='utf-8') as f:
                content = f.read(2000) 
            return jsonify({'content': content}), 200
        except UnicodeDecodeError:
            return jsonify({'content': '[Cannot preview this file type. It is not a text file.]'}), 200
        except Exception as e:
            return jsonify({'error': f'Error reading file: {e}'}), 500
    else:
        return jsonify({'error': 'Invalid key or file chunks missing.'}), 404

@app.route('/admin/files', methods=['GET'])
def get_admin_files():
    """Simulates an admin view of all file chunks on the nodes."""
    all_files = []
    for node_dir in NODE_DIRECTORIES:
        node_name = node_dir.split('/')[-1]
        node_files = []
        if os.path.exists(node_dir):
            
            node_files = [f for f in os.listdir(node_dir) if '.chunk' in f]
        all_files.append({'name': node_name, 'files': node_files})
    
    return jsonify({'files': all_files}), 200

if __name__ == '__main__':
    
    for node_dir in NODE_DIRECTORIES:
        os.makedirs(node_dir, exist_ok=True)
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    app.run(debug=True)
