from flask import Blueprint, request, send_file
import requests
import re
from io import BytesIO
from PIL import Image

# Criando a peça "foto_bp" para o app principal reconhecer
foto_bp = Blueprint('foto_engine', __name__)

def extrair_link_foto(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        html = requests.get(url, headers=headers, timeout=10).text
        capa = re.search(r'property="og:image" content="([^"]+)"', html)
        return capa.group(1) if capa else ""
    except:
        return ""

@foto_bp.route('/baixar_foto', methods=['POST'])
def baixar_foto():
    url = request.form.get('url')
    img_url = extrair_link_foto(url)
    
    if not img_url:
        return "<h1>Imagem não encontrada!</h1><a href='/'>Voltar</a>"

    return f'''
    <div style="background:#141414; padding:25px; border-radius:30px; border:2px solid #00c3ff; color:white; display:flex; gap:25px; align-items:center;">
        <div style="flex:1"><img src="{img_url}" style="width:100%; border-radius:15px;"></div>
        <div style="flex:1">
            <h2 style="color:#00c3ff; margin:0">PinSave Foto</h2>
            <p style="color:#666; font-size:12px">Converta para seu formato favorito:</p>
            <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px; margin-top:10px;">
                <a href="/converter_imagem?url={img_url}&f=BMP" style="background:#222; color:white; padding:10px; text-decoration:none; border-radius:10px; text-align:center; border:1px solid #00c3ff; font-size:12px;">💾 BITMAP</a>
                <a href="/converter_imagem?url={img_url}&f=PNG" style="background:#222; color:white; padding:10px; text-decoration:none; border-radius:10px; text-align:center; font-size:12px;">🖼️ PNG</a>
                <a href="/converter_imagem?url={img_url}&f=JPEG" style="background:#222; color:white; padding:10px; text-decoration:none; border-radius:10px; text-align:center; font-size:12px;">📸 JPG</a>
                <a href="/converter_imagem?url={img_url}&f=WEBP" style="background:#222; color:white; padding:10px; text-decoration:none; border-radius:10px; text-align:center; font-size:12px;">🌐 WebP</a>
            </div>
            <a href="/download_file?url={img_url}&n=original.jpg" style="background:#00c3ff; color:white; padding:15px; text-decoration:none; border-radius:12px; display:block; text-align:center; font-weight:bold; margin-top:15px;">📥 DOWNLOAD ORIGINAL</a>
        </div>
    </div>
    '''