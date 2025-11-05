import pandas as pd
import json
from datetime import datetime

def calculate_kpis(file_path, start_date=None, end_date=None):
    # Carregar o arquivo Excel
    try:
        df = pd.read_excel(file_path)
    except FileNotFoundError:
        return {"error": "Arquivo não encontrado."}
    except Exception as e:
        return {"error": f"Erro ao ler o arquivo Excel: {e}"}

    # Limpeza e preparação dos dados
    df.columns = [
        "id_chamado", "data_abertura", "data_fechamento", "status", "prioridade",
        "motivo", "solucao", "solicitante", "agente_responsavel", "departamento",
        "tma_minutos", "frt_minutos", "satisfacao_cliente"
    ]

    # Converter colunas de data para datetime
    df['data_abertura'] = pd.to_datetime(df['data_abertura'])
    df['data_fechamento'] = pd.to_datetime(df['data_fechamento'], errors='coerce')

    # Aplicar filtro de data
    if start_date:
        try:
            start_date = pd.to_datetime(start_date, format='%Y-%m-%d')
            df = df[df['data_abertura'] >= start_date]
        except ValueError:
            pass # Ignora filtro inválido
    if end_date:
        try:
            end_date = pd.to_datetime(end_date, format='%Y-%m-%d') + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            df = df[df['data_abertura'] <= end_date]
        except ValueError:
            pass # Ignora filtro inválido

    # Se não houver dados após o filtro, retorna KPIs zerados
    if df.empty:
        return {
            "total_chamados": 0,
            "total_abertos": 0,
            "total_encerrados": 0,
            "tempo_medio_resolucao": {"dias": 0, "formatado": "0 dias"},
            "tecnico_mais_produtivo": {"nome": "N/A", "chamados_encerrados": 0},
            "categorias_recorrentes": {},
            "satisfacao_cliente": {"media_numerica": 0, "contagem_por_categoria": {}}
        }

    # 1. Total de chamados abertos e encerrados
    total_abertos = df[df['status'].isin(['Aberto', 'Em Andamento', 'Pendente'])].shape[0]
    total_encerrados = df[df['status'].isin(['Resolvido', 'Fechado'])].shape[0]
    total_chamados = df.shape[0]

    # 2. Tempo médio de resolução (TMR)
    # Filtrar apenas chamados encerrados para cálculo do TMR
    df_encerrados = df[df['status'].isin(['Resolvido', 'Fechado'])].copy()

    # Calcular a diferença de tempo em dias
    df_encerrados['tempo_resolucao'] = (df_encerrados['data_fechamento'] - df_encerrados['data_abertura']).dt.total_seconds() / (60 * 60 * 24)

    # Calcular o TMR em dias. Se não houver chamados encerrados, TMR é 0.
    tmr_dias = df_encerrados['tempo_resolucao'].mean() if not df_encerrados.empty else 0

    # 3. Técnico mais produtivo (baseado no total de chamados encerrados)
    tecnico_produtivo_series = df_encerrados['agente_responsavel'].value_counts()
    tecnico_mais_produtivo = tecnico_produtivo_series.index[0] if not tecnico_produtivo_series.empty else "N/A"
    chamados_produtivo = int(tecnico_produtivo_series.iloc[0]) if not tecnico_produtivo_series.empty else 0

    # 4. Categorias mais recorrentes (Motivo)
    categorias_recorrentes = df['motivo'].value_counts().head(5).to_dict()

    # 5. Satisfação do cliente
    # Mapear satisfação para valores numéricos para calcular a média
    # Mapeamento para escala de 0 a 5: Péssimo (0) a Ótimo (5)
    satisfacao_map = {'Péssimo': 0, 'Ruim': 1, 'Regular': 2, 'Médio': 3, 'Bom': 4, 'Ótimo': 5}
    df['satisfacao_numerica'] = df['satisfacao_cliente'].map(satisfacao_map)

    # Calcular a média de satisfação (apenas para chamados com satisfação registrada)
    media_satisfacao = df['satisfacao_numerica'].mean()

    # Contagem por categoria
    contagem_satisfacao = df['satisfacao_cliente'].value_counts().to_dict()

    # Formatar o TMR para um formato mais legível (dias, horas, minutos)
    def format_time(total_days):
        if total_days == 0:
            return "0 dias"
        total_seconds = total_days * 24 * 60 * 60
        days = int(total_seconds // (24 * 3600))
        total_seconds %= (24 * 3600)
        hours = int(total_seconds // 3600)
        total_seconds %= 3600
        minutes = int(total_seconds // 60)
        return f"{days}d {hours}h {minutes}m"

    tmr_formatado = format_time(tmr_dias)

    # Preparar o resultado final
    kpis = {
        "total_chamados": total_chamados,
        "total_abertos": total_abertos,
        "total_encerrados": total_encerrados,
        "tempo_medio_resolucao": {
            "dias": tmr_dias,
            "formatado": tmr_formatado
        },
        "tecnico_mais_produtivo": {
            "nome": tecnico_mais_produtivo,
            "chamados_encerrados": chamados_produtivo
        },
        "categorias_recorrentes": categorias_recorrentes,
        "satisfacao_cliente": {
            "media_numerica": media_satisfacao,
            "contagem_por_categoria": contagem_satisfacao
        }
    }

    return kpis

if __name__ == '__main__':
    # O caminho do arquivo é fixo conforme o upload
    file_path = 'chamados_suporte_tecnico.xlsx'
    kpis = calculate_kpis(file_path)

    # Salvar o resultado em um arquivo JSON para inspeção
    with open('kpis.json', 'w', encoding='utf-8') as f:
        json.dump(kpis, f, ensure_ascii=False, indent=4)

    print(json.dumps(kpis, ensure_ascii=False, indent=4))
