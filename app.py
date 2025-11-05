from flask import Flask, jsonify, send_from_directory, request
import os
from data_processor import calculate_kpis

app = Flask(__name__)

# Caminho para o arquivo Excel
EXCEL_FILE = 'chamados_suporte_tecnico.xlsx'

@app.route('/')
def index():
    """Serve o arquivo HTML principal do dashboard."""
    return send_from_directory('.', 'index.html')

@app.route('/api/kpis', methods=['GET'])
def get_kpis():
    """Endpoint da API para retornar os KPIs em formato JSON, com suporte a filtro de data."""
    
    # Recebe os parâmetros de data da query string
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Calcula os KPIs com os filtros de data
    kpis = calculate_kpis(EXCEL_FILE, start_date=start_date, end_date=end_date)
    
    # Se houver erro no processamento, retorna 500
    if "error" in kpis:
        return jsonify({"message": kpis["error"]}), 500
        
    return jsonify(kpis)

@app.route('/style.css')
def serve_css():
    """Serve o arquivo CSS."""
    return send_from_directory('.', 'style.css')

@app.route('/script.js')
def serve_js():
    """Serve o arquivo JavaScript."""
    return send_from_directory('.', 'script.js')

if __name__ == '__main__':
    # O Flask será executado na porta 5000 por padrão
    # O host '0.0.0.0' é necessário para que o servidor seja acessível externamente no sandbox
    app.run(host='0.0.0.0', port=5050)
