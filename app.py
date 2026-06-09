import os
import subprocess
import tempfile
import zipfile
from flask import Flask, request, jsonify, send_file, send_from_directory

app = Flask(__name__, static_folder='.', static_url_path='')

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'URL is required'}), 400

    url = data['url']

    # Create a temporary directory to store the downloaded files
    temp_dir = tempfile.mkdtemp()

    try:
        # Run spotdl to download the URL
        # We use simple format to ensure single file or easily zipped structure
        process = subprocess.run(
            ['spotdl', 'download', url, '--output', f'{temp_dir}/{{title}} - {{artist}}.{{output-ext}}'],
            capture_output=True,
            text=True
        )

        if process.returncode != 0:
            return jsonify({'error': 'Failed to download from the provided URL', 'details': process.stderr}), 500

        # Check what files were downloaded
        files = os.listdir(temp_dir)

        if not files:
            return jsonify({'error': 'No files were downloaded'}), 500

        if len(files) == 1:
            # Single file download
            file_path = os.path.join(temp_dir, files[0])
            return send_file(file_path, as_attachment=True)
        else:
            # Multiple files (e.g., playlist/album), zip them
            zip_filename = 'spotify_download.zip'
            zip_path = os.path.join(temp_dir, zip_filename)

            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for file in files:
                    file_path = os.path.join(temp_dir, file)
                    zipf.write(file_path, file)

            return send_file(zip_path, as_attachment=True)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=3000, debug=True)
