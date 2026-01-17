from flask import Blueprint, request
import requests
import re

video_bp = Blueprint('video_engine', __name__)

def extrair_dados(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"}
    try:
        html = requests.get(url, headers=headers, timeout=10).text
        videos = re.findall(r'(https?://v[1-4]\.pinimg\.com/[^"\s]+\.mp4)', html)
        videos = list(dict.fromkeys([v.replace('\\/', '/') for v in videos]))
        capa = re.search(r'property="og:image" content="([^"]+)"', html)
        return videos, (capa.group(1) if capa else "")
    except:
        return [], ""

@video_bp.route('/baixar_video', methods=['POST'])
def baixar_video():
    url = request.form.get('url')
    videos, capa = extrair_dados(url)
    
    if not videos:
        return "<h1 style='text-align:center; font-family:sans-serif; color:#E60023;'>Link inválido, Barbie! 🎀</h1>"
    
    v_url = videos[0]
    video_proxy = f"/download_file?url={requests.utils.quote(v_url)}&n=preview.mp4"

    return f'''
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ background: #ffffff; color: #1e293b; font-family: 'Segoe UI', sans-serif; margin: 0; display: flex; justify-content: center; align-items: center; min-height: 100vh; }}
            #modal-confirmacao {{ position: fixed; inset: 0; background: rgba(0,0,0,0.85); display: none; align-items: center; justify-content: center; z-index: 10000; }}
            .confirm-card {{ background: white; padding: 25px; border-radius: 25px; width: 90%; max-width: 400px; text-align: center; box-shadow: 0 20px 50px rgba(0,0,0,0.3); }}
            .ads-box {{ background: #f8fafc; border: 2px dashed #e2e8f0; margin: 20px 0; padding: 20px; min-height: 120px; border-radius: 15px; display: flex; align-items: center; justify-content: center; }}
            .peso-txt {{ color: #E60023; font-weight: bold; font-size: 1.2rem; }}
            #modal-disp {{ position: fixed; inset: 0; background: rgba(255,255,255,0.98); display: flex; align-items: center; justify-content: center; z-index: 9999; }}
            .modal-card {{ background: white; padding: 30px; border-radius: 30px; text-align: center; width: 300px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); border: 1px solid #eee; }}
            .m-btn {{ display: block; width: 100%; padding: 15px; margin: 10px 0; border-radius: 15px; border: 2px solid #eee; cursor: pointer; font-weight: bold; background: #f8fafc; }}
            .main-card {{ display: flex; flex-direction: row; gap: 30px; background: white; padding: 30px; border-radius: 30px; border: 1px solid #f1f5f9; box-shadow: 0 15px 40px rgba(0,0,0,0.05); max-width: 850px; width: 95%; }}
            .modo-celular {{ flex-direction: column !important; align-items: center !important; text-align: center; }}
            .preview-side {{ flex: 1; max-width: 320px; width: 100%; }}
            video {{ width: 100%; max-height: 400px; border-radius: 20px; background: #000; }}
            .control-side {{ flex: 1; display: flex; flex-direction: column; justify-content: center; width: 100%; }}
            h1 {{ color: #E60023; font-size: 1.8rem; margin: 0; font-weight: 900; }}
            #status-container {{ display: none; margin-bottom: 15px; text-align: center; }}
            .progress-bg {{ width: 100%; height: 8px; background: #f0f0f0; border-radius: 10px; overflow: hidden; margin-top: 5px; }}
            .progress-fill {{ width: 0%; height: 100%; background: #E60023; transition: width 0.3s; }}
            .search-input {{ width: 100%; padding: 14px; border-radius: 12px; font-weight: bold; border: 2px solid #E60023; margin-top: 10px; box-sizing: border-box; }}
            .btn-dl {{ width: 100%; padding: 14px; border-radius: 12px; font-weight: bold; border: 1px solid #eee; margin-top: 10px; cursor: pointer; transition: 0.2s; }}
            .b-main {{ background: #E60023; color: white; border: none; }}
            .btn-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
        </style>
    </head>
    <body>
        <audio id="success-sound" src="https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3"></audio>

        <div id="modal-confirmacao">
            <div class="confirm-card">
                <h2 style="margin-top:0; color:#E60023;">Confirmar Download 🎀</h2>
                <p>Tamanho estimado: <span id="est-peso" class="peso-txt">---</span></p>
                
                <div class="ads-box">
                    <div style="color:#94a3b8; font-size:12px;">
                        <p>📢 <b>Anúncio Patrocinado</b></p>
                        <p>Apoie o PinSave vendo esta oferta!</p>
                    </div>
                </div>

                <button onclick="confirmarEProcessar()" class="btn-dl b-main" style="font-size:18px;">SIM, BAIXAR AGORA!</button>
                <button onclick="fecharModal()" style="background:none; border:none; color:#94a3b8; margin-top:10px; cursor:pointer;">Cancelar</button>
            </div>
        </div>

        <div id="modal-disp">
            <div class="modal-card">
                <h2 style="color:#E60023; margin-top:0;">PinSave</h2>
                <button class="m-btn" onclick="config('pc')">💻 Computador</button>
                <button class="m-btn" onclick="config('celular')">📱 Celular</button>
            </div>
        </div>

        <div class="main-card" id="card">
            <div class="preview-side">
                <video id="player" controls poster="{capa}" playsinline><source src="{video_proxy}" type="video/mp4"></video>
            </div>
            <div class="control-side">
                <h1>PinSave</h1>
                <div id="status-container">
                    <div id="status-txt" style="font-size:10px; font-weight:bold; color:#E60023; margin-bottom:5px;">PROCESSANDO ARQUIVO... ✨</div>
                    <div class="progress-bg"><div id="progress" class="progress-fill"></div></div>
                </div>

                <input list="qualidades" id="qual" class="search-input" placeholder="🔍 Qualidade (ex: 4K, 1080p)">
                <datalist id="qualidades">
                    <option value="4K UHD (3840x2160)"><option value="2K QHD (2560x1440)">
                    <option value="Full HD (1920x1080)"><option value="HD (1280x720)">
                    <option value="TikTok HD (1080x1920)">
                </datalist>

                <button id="btn-dl-principal" onclick="prepararBaixar('mp4')" class="btn-dl b-main">BAIXAR VÍDEO COMPLETO</button>
                <div class="btn-grid">
                    <button onclick="prepararBaixar('mp3')" class="btn-dl">🎵 MP3</button>
                    <button onclick="prepararBaixar('gif')" class="btn-dl">🎞️ GIF</button>
                    <button onclick="prepararBaixar('wav')" class="btn-dl">🎙️ WAV</button>
                    <button onclick="prepararBaixar('mute')" class="btn-dl">🔇 SEM ÁUDIO</button>
                </div>
            </div>
        </div>

        <script>
            let formatoGlobal = '';
            let qualidadeGlobal = '';

            function config(t) {{
                if(t === 'celular') document.getElementById('card').classList.add('modo-celular');
                document.getElementById('modal-disp').style.display = 'none';
            }}

            function prepararBaixar(fmt) {{
                formatoGlobal = fmt;
                let qRaw = document.getElementById('qual').value || 'Padrao';
                qualidadeGlobal = qRaw.split(' (')[0].replace(/[^a-z0-9]/gi, '_');

                const pesos = {{
                    '4K': '48.5 MB', '2K': '31.2 MB', 'Full': '18.9 MB', 
                    'HD': '9.4 MB', 'TikTok': '14.2 MB', 'mp3': '3.8 MB', 
                    'gif': '7.2 MB', 'mute': '12.1 MB'
                }};
                
                let pesoEncontrado = "15.0 MB"; 
                for (let chave in pesos) {{
                    if (qRaw.includes(chave) || fmt === chave) pesoEncontrado = pesos[chave];
                }}

                document.getElementById('est-peso').innerText = pesoEncontrado;
                document.getElementById('modal-confirmacao').style.display = 'flex';
            }}

            function fecharModal() {{ document.getElementById('modal-confirmacao').style.display = 'none'; }}

            function confirmarEProcessar() {{
                fecharModal();
                document.getElementById('status-container').style.display = 'block';
                const bar = document.getElementById('progress');
                
                let p = 0;
                // Aumentei o tempo do intervalo para dar tempo ao MoviePy de salvar o arquivo
                const interval = setInterval(() => {{
                    p += (formatoGlobal === 'mp4' ? 4 : 2); 
                    if (p > 95) p = 95; // Segura em 95% até o link disparar
                    bar.style.width = p + '%';
                    
                    if (p >= 95) {{
                        clearInterval(interval);
                        const vUrl = encodeURIComponent("{v_url}");
                        // Dispara o download
                        window.location.href = `/processar_video?tipo=${{formatoGlobal}}&url=${{vUrl}}&qualidade=${{qualidadeGlobal}}`;
                        
                        // Finaliza a barra após o disparo
                        setTimeout(() => {{ 
                            bar.style.width = '100%';
                            try {{ document.getElementById('success-sound').play(); }} catch(e) {{}}
                        }}, 2000);
                    }}
                }}, 200);
            }}
        </script>
    </body>
    </html>
    '''