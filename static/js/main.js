let selectedContainerId = null;
let statsInterval = null;

async function loadContainers() {
    try {
        const response = await fetch('/api/containers');
        const data = await response.json();
        
        if (data.error) {
            document.getElementById('containers-list').innerHTML = 
                `<p class="loading">${data.error}</p>`;
            return;
        }
        
        const isDemo = data.some(c => c.is_demo);
        document.getElementById('demo-banner').style.display = isDemo ? 'block' : 'none';
        
        displayContainers(data);
    } catch (error) {
        document.getElementById('containers-list').innerHTML = 
            '<p class="loading">Error al cargar contenedores. Asegúrate de que Docker esté corriendo.</p>';
        console.error('Error:', error);
    }
}

function displayContainers(containers) {
    const listDiv = document.getElementById('containers-list');
    
    if (containers.length === 0) {
        listDiv.innerHTML = '<p class="loading">No hay contenedores disponibles</p>';
        return;
    }
    
    listDiv.innerHTML = containers.map(container => `
        <div class="container-card ${selectedContainerId === container.id ? 'active' : ''}" 
             onclick="selectContainer('${container.id}')">
            <h3>${container.name} ${container.is_demo ? '🎮 (Demo)' : ''}</h3>
            <span class="status ${container.status}">${container.status}</span>
            <p><strong>ID:</strong> ${container.id}</p>
            <p><strong>Imagen:</strong> ${container.image}</p>
            <p><strong>Creado:</strong> ${container.created}</p>
        </div>
    `).join('');
}

async function selectContainer(containerId) {
    selectedContainerId = containerId;
    loadContainers();
    
    if (statsInterval) {
        clearInterval(statsInterval);
    }
    
    await loadContainerSecurity(containerId);
}

async function loadContainerSecurity(containerId) {
    try {
        const response = await fetch(`/api/containers/${containerId}/security`);
        const security = await response.json();
        displayContainerSecurity(security);
    } catch (error) {
        console.error('Error:', error);
    }
}

function displayContainerSecurity(security) {
    const detailsDiv = document.getElementById('details-section');
    detailsDiv.innerHTML = `
        <h2>Análisis de Seguridad</h2>
        
        <div class="security-score ${security.risk_level}">
            <h3>Puntuación de Seguridad</h3>
            <div class="score-value">${security.overall_score}/100</div>
            <div class="risk-level">Nivel de Riesgo: ${security.risk_level}</div>
        </div>
        
        <h3>Hallazgos</h3>
        ${security.findings.map(finding => `
            <div class="finding ${finding.severity}">
                <div class="finding-header">
                    <h4>${finding.name}</h4>
                    <span class="finding-severity ${finding.severity}">
                        ${finding.passed ? '✓ OK' : '⚠ ' + finding.severity}
                    </span>
                </div>
                <div class="finding-message">${finding.message}</div>
                <div class="finding-explanation">
                    <strong>📚 Explicación:</strong> ${finding.explanation}
                </div>
                ${!finding.passed ? `
                    <div class="finding-recommendation">
                        <strong>💡 Recomendación:</strong> ${finding.recommendation}
                    </div>
                ` : ''}
            </div>
        `).join('')}
    `;
}

document.addEventListener('DOMContentLoaded', () => {
    loadContainers();
});
