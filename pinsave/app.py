from flask import Flask, render_template, request, Response, send_file, after_this_request
import requests
import os
import uuid
try:
    from moviepy import VideoFileClip
except ImportError:
    from moviepy.editor import VideoFileClip

from video_engine import video_bp
from foto_engine import foto_bp

app = Flask(__name__)
app.register_blueprint(video_bp)
app.register_blueprint(foto_bp)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download_file')
def download_file():
    url = request.args.get('url')
    nome = request.args.get('n', 'PinSave_File')
    res = requests.get(url, stream=True)
    return Response(res.iter_content(chunk_size=8192), 
                    headers={"Content-Disposition": f"attachment; filename={nome}"})

@app.route('/processar_video')
def processar_video():
    tipo = request.args.get('tipo') 
    url = request.args.get('url')
    qualidade = request.args.get('qualidade', 'HD')
    
    id_sessao = str(uuid.uuid4())[:6]
    temp_in = f"in_{id_sessao}.mp4"
    ext = 'gif' if tipo == 'gif' else (tipo if tipo != 'mute' else 'mp4')
    saida = f"PinSave_{qualidade}_{id_sessao}.{ext}"

    @after_this_request
    def cleanup(response):
        try:
            if os.path.exists(temp_in): os.remove(temp_in)
        except: pass
        return response

    try:
        res = requests.get(url, timeout=30)
        with open(temp_in, "wb") as f: f.write(res.content)
        clip = VideoFileClip(temp_in)
        
        if tipo == 'mp3': clip.audio.write_audiofile(saida, bitrate="192k", logger=None)
        elif tipo == 'wav': clip.audio.write_audiofile(saida, codec='pcm_s16le', logger=None)
        elif tipo == 'opus': clip.audio.write_audiofile(saida, bitrate="128k", logger=None)
        elif tipo == 'gif':
            duracao = min(clip.duration, 5)
            try: gif_clip = clip.subclipped(0, duracao).resized(width=320)
            except AttributeError: gif_clip = clip.subclip(0, duracao).resize(width=320)
            gif_clip.write_gif(saida, fps=12, logger=None)
        elif tipo == 'mute': clip.write_videofile(saida, audio=False, codec="libx264", logger=None)
        
        clip.close()
        if clip.audio: clip.audio.close()
        return send_file(saida, as_attachment=True)
    except Exception as e:
        return f"Erro: {str(e)}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)