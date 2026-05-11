# =========================
# ADVANCED AI UI BUILDER (Flask) + SKETCH TO HTML
# =========================

from flask import Flask, render_template, request, jsonify
import os, uuid
from PIL import Image
import base64

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
SAVE_FOLDER = "saved_ui"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SAVE_FOLDER, exist_ok=True)

# =========================
# AI FUNCTION (Replace with real API like OpenAI Vision)
# =========================
def generate_from_sketch(image_path, prompt=""):
    # Dummy logic (replace with real vision model)
    return f"""
<!DOCTYPE html>
<html>
<head>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
<style>
body {{background:#eef2f7; display:flex; justify-content:center; align-items:center; height:100vh;}}
.card {{padding:20px; border-radius:10px; width:350px;}}
</style>
</head>
<body>
<div class='card bg-white'>
<h4 class='text-center'>Sketch UI Generated</h4>
<p>{prompt}</p>
<input class='form-control mb-2' placeholder='Detected Input'>
<button class='btn btn-primary w-100'>Detected Button</button>
</div>
</body>
</html>
"""

# =========================
# ROUTES
# =========================
@app.route('/')
def home():
    return render_template('builder.html')

@app.route('/upload_sketch', methods=['POST'])
def upload_sketch():
    file = request.files['image']
    prompt = request.form.get('prompt', '')

    file_id = str(uuid.uuid4())
    path = os.path.join(UPLOAD_FOLDER, file_id + ".png")
    file.save(path)

    code = generate_from_sketch(path, prompt)
    return jsonify({'code': code})

@app.route('/save', methods=['POST'])
def save():
    code = request.json.get('code')
    file_id = str(uuid.uuid4())
    path = os.path.join(SAVE_FOLDER, file_id + ".html")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(code)
    return jsonify({'id': file_id})

# =========================
# RUN
# =========================
if __name__ == '__main__':
    app.run(debug=True)


# =========================
# templates/builder.html
# =========================
"""
<!DOCTYPE html>
<html>
<head>
<title>Sketch to UI Builder</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body { background:#0f172a; color:white; }
textarea { height:100px; }
#editor { height:250px; }
iframe { width:100%; height:300px; background:white; }
</style>
</head>
<body>
<div class="container-fluid p-3">
<div class="row">

<div class="col-md-4">
<h4>Upload Sketch</h4>
<input type="file" id="image" class="form-control">
<textarea id="prompt" class="form-control mt-2" placeholder="Optional instructions..."></textarea>
<button onclick="uploadSketch()" class="btn btn-success mt-2 w-100">Generate from Sketch</button>
<button onclick="saveUI()" class="btn btn-warning mt-2 w-100">Save</button>
</div>

<div class="col-md-4">
<h4>Code</h4>
<textarea id="editor" class="form-control"></textarea>
</div>

<div class="col-md-4">
<h4>Preview</h4>
<iframe id="preview"></iframe>
</div>

</div>
</div>

<script>
function uploadSketch(){
    let file = document.getElementById('image').files[0];
    let formData = new FormData();
    formData.append('image', file);
    formData.append('prompt', document.getElementById('prompt').value);

    fetch('/upload_sketch', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('editor').value = data.code;
        updatePreview();
    });
}

function updatePreview(){
    document.getElementById('preview').srcdoc = document.getElementById('editor').value;
}

document.getElementById('editor').addEventListener('input', updatePreview);

function saveUI(){
    fetch('/save',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({code:document.getElementById('editor').value})
    })
    .then(res=>res.json())
    .then(data=>alert('Saved ID: '+data.id));
}
</script>

</body>
</html>
"""


# =========================
# requirements.txt
# =========================
"""
flask
pillow
"""

# =========================
# IMPORTANT UPGRADE (REAL AI)
# Replace generate_from_sketch() with OpenAI Vision:
# =========================
"""
from openai import OpenAI
client = OpenAI()

def generate_from_sketch(image_path, prompt=""):
    with open(image_path, "rb") as f:
        img = base64.b64encode(f.read()).decode()

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": [
                {"type": "text", "text": "Convert this sketch into full HTML+CSS UI"},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img}"}}
            ]}
        ]
    )

    return response.choices[0].message.content
"""
