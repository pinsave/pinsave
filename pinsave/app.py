import os
import requests
from flask import Flask, render_template, request, send_file
# Importamos o motor de vídeo que contém a lógica do timer e anúncios
from video_engine import video_bp

app = Flask(__name__, template_folder='templates')

# 1. Registro do Blueprint (conecta o motor de vídeo ao app principal)
app.register_blueprint(video_bp)

# 2. Rota da Página Inicial (Index)
@app.route('/')
def home():
    """Renderiza a página inicial do PinSave"""
    return render_template('index.html')

# 3. Rota de Processamento (Chamada após o Timer de 10s do anúncio)
@app.route('/processar_video')
def processar_video():
    """
    Aqui é onde o download real acontece após o usuário clicar em OK no anúncio.
    Ele redireciona para o arquivo final.
    """
    url_video = request.args.get('url')
    tipo = request.args.get('tipo', 'mp4')
    qualidade = request.args.get('qualidade', 'Padrao')
    
    # Nome do arquivo que o usuário verá ao baixar
    nome_arquivo = f"PinSave_{qualidade}_{tipo}.{tipo if tipo != 'mute' else 'mp4'}"
    
    # Redireciona para o download via proxy para evitar erros de bloqueio
    return proxy_download(url_video, nome_arquivo)

# 4. Rota de Proxy para Download Seguro
@app.route('/download_file')
def proxy_download(url=None, name=None):
    """
    Serve como ponte para baixar o vídeo do Pinterest sem dar erro de segurança no navegador.
    """
    if not url:
        url = request.args.get('url')
    if not name:
        name = request.args.get('n', 'video_pinsave.mp4')
        
    try:
        # Faz a requisição do vídeo original
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, stream=True, headers=headers, timeout=20)
        
        # Envia o arquivo diretamente para o navegador da Barbie
        return send_file(
            r.raw, 
            as_attachment=True, 
            download_name=name,
            mimetype='video/mp4'
        )
    except Exception as e:
        return f"Erro ao baixar arquivo: {str(e)}", 500

# 5. Configuração de Inicialização para o Render
if __name__ == "__main__":
    # O Render fornece a porta automaticamente pela variável de ambiente PORT
    porta = int(os.environ.get("PORT", 5000))
    # Rodando em 0.0.0.0 para ser acessível externamente
    app.run(host='0.0.0.0', port=porta)
