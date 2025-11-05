document.addEventListener('DOMContentLoaded', () => {
    // Carrega o dashboard na inicialização (sem filtros)
    loadDashboard();

    // Adiciona o listener para o botão de filtro
    document.getElementById('apply-filter').addEventListener('click', loadDashboard);
});

function loadDashboard() {
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;

    let apiUrl = '/api/kpis';
    const params = [];

    if (startDate) {
        params.push(`start_date=${startDate}`);
    }
    if (endDate) {
        params.push(`end_date=${endDate}`);
    }

    if (params.length > 0) {
        apiUrl += '?' + params.join('&');
    }

    fetch(apiUrl)
        .then(response => {
            if (!response.ok) {
                throw new Error('Erro ao carregar os dados da API');
            }
            return response.json();
        })
        .then(data => {
            populateKpis(data);
            populateCharts(data);
        })
        .catch(error => {
            console.error('Erro:', error);
            alert('Não foi possível carregar o dashboard. Verifique o console para mais detalhes.');
        });
}

function populateKpis(data) {
    // Total de chamados
    document.getElementById('total-chamados-value').textContent = data.total_chamados;
    document.getElementById('chamados-abertos-value').textContent = data.total_abertos;
    document.getElementById('chamados-encerrados-value').textContent = data.total_encerrados;

    // Tempo Médio de Resolução (TMR)
    document.getElementById('tmr-value').textContent = data.tempo_medio_resolucao.formatado;

    // Satisfação do Cliente (Média)
    const mediaSatisfacao = data.satisfacao_cliente.media_numerica ? data.satisfacao_cliente.media_numerica.toFixed(2) : '0.00';
    document.getElementById('satisfacao-value').textContent = `${mediaSatisfacao} / 5.00`;
}

function populateCharts(data) {
    // Técnico Mais Produtivo
    const tecnicoNome = data.tecnico_mais_produtivo.nome;
    const chamadosEncerrados = data.tecnico_mais_produtivo.chamados_encerrados;
    document.getElementById('tecnico-produtivo-nome').textContent = tecnicoNome;
    document.getElementById('tecnico-produtivo-chamados').textContent = `${chamadosEncerrados} chamados encerrados`;

    // Categorias Mais Recorrentes
    const categoriasList = document.getElementById('categorias-list');
    categoriasList.innerHTML = ''; // Limpa a lista
    const categorias = data.categorias_recorrentes;
    if (Object.keys(categorias).length > 0) {
        for (const [categoria, contagem] of Object.entries(categorias)) {
            const li = document.createElement('li');
            li.innerHTML = `<span>${categoria}</span> <strong>${contagem}</strong>`;
            categoriasList.appendChild(li);
        }
    } else {
        categoriasList.innerHTML = '<li>Nenhuma categoria encontrada no período.</li>';
    }

    // Detalhe da Satisfação
    const satisfacaoList = document.getElementById('satisfacao-list');
    satisfacaoList.innerHTML = ''; // Limpa a lista
    const satisfacao = data.satisfacao_cliente.contagem_por_categoria;
    if (Object.keys(satisfacao).length > 0) {
        for (const [categoria, contagem] of Object.entries(satisfacao)) {
            const li = document.createElement('li');
            li.innerHTML = `<span>${categoria}</span> <strong>${contagem}</strong>`;
            satisfacaoList.appendChild(li);
        }
    } else {
        satisfacaoList.innerHTML = '<li>Nenhum dado de satisfação no período.</li>';
    }
}
