let analysisData = null;
let currentResults = [];
let isDisplayed = false;
let isInitialized = false;

// Fonction d'initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    if (isInitialized) {
        console.log('Script déjà initialisé, arrêt');
        return;
    }
    
    isInitialized = true;
    console.log('Page résultats chargée (première fois)');
    isDisplayed = false;
    
    // Diagnostic initial
    diagnosticInitial();
    
    // Chargement des résultats
    loadAnalysisResults();
});

function diagnosticInitial() {
    console.log('=== DIAGNOSTIC INITIAL ===');
    
    // Vérification des éléments DOM essentiels
    const elements = {
        loadingContainer: document.getElementById('loadingContainer'),
        mainContent: document.getElementById('mainContent'),
        resultsContainer: document.getElementById('results-container'),
        errorContainer: document.getElementById('errorContainer'),
        modeDisplay: document.getElementById('modeDisplay'),
        keywordsDisplay: document.getElementById('keywordsDisplay'),
        dateDisplay: document.getElementById('dateDisplay'),
        statsContainer: document.getElementById('statsContainer')
    };
    
    const missing = Object.entries(elements)
        .filter(([key, el]) => !el)
        .map(([key]) => key);
    
    if (missing.length > 0) {
        console.error('Éléments DOM manquants:', missing);
        console.error('Vérifiez votre HTML - éléments requis manquants');
    } else {
        console.log('Tous les éléments DOM requis sont présents');
    }
    
    // Vérification des paramètres URL
    const urlParams = new URLSearchParams(window.location.search);
    console.log('Paramètres URL détectés:', {
        id: urlParams.get('id'),
        data: urlParams.get('data') ? 'Données présentes' : 'Pas de données',
        sessionId: urlParams.get('sessionId'),
        error: urlParams.get('error')
    });
}

// ================================
// CHARGEMENT PRINCIPAL DES RÉSULTATS
// ================================

function loadAnalysisResults() {
    console.log('Début chargement des résultats');
    
    if (isDisplayed) {
        console.log('Affichage déjà effectué, arrêt');
        return;
    }
    
    const loadingContainer = document.getElementById('loadingContainer');
    const mainContent = document.getElementById('mainContent');
    const errorContainer = document.getElementById('errorContainer');

    // Récupérer les paramètres d'URL
    const urlParams = new URLSearchParams(window.location.search);
    const analysisId = urlParams.get('id');
    const encodedData = urlParams.get('data');
    const sessionId = urlParams.get('sessionId');
    const error = urlParams.get('error');
    
    console.log('Paramètres détectés:', { 
        analysisId, 
        hasEncodedData: !!encodedData, 
        sessionId, 
        error 
    });

    // Gestion des erreurs dans l'URL
    if (error) {
        console.error('Erreur dans URL:', error);
        showError(`Erreur: ${decodeURIComponent(error)}`);
        return;
    }
    
    // Priorité 1: Données encodées dans l'URL (résultats d'analyse directe)
    if (encodedData) {
        console.log('Chargement depuis données encodées');
        try {
            const decoded = JSON.parse(decodeURIComponent(encodedData));
            console.log('Données décodées:', decoded);
            
            hideLoadingShowResults();
            displayAnalysisFromData(decoded);
            return;
            
        } catch (error) {
            console.error('Erreur décodage données URL:', error);
            showError('Erreur lors du décodage des données d\'URL');
            return;
        }
    }
    
    // Priorité 2: ID d'analyse spécifique (Flask)
    if (analysisId) {
        console.log('Chargement depuis ID analyse Flask:', analysisId);
        loadSpecificAnalysisFlask(analysisId);
        return;
    }
    
    // Priorité 3: Analyses précédentes par défaut (Flask)
    console.log('Chargement des analyses précédentes par défaut');
    loadPreviousAnalysesFlask();
}

// ================================
// GESTION DE L'AFFICHAGE DES CONTENEURS
// ================================

function hideLoadingShowResults() {
    console.log('Masquage loading, affichage résultats');
    
    const loadingContainer = document.getElementById('loadingContainer');
    const mainContent = document.getElementById('mainContent');
    
    if (loadingContainer) {
        loadingContainer.style.display = 'none';
        console.log('Loading container masqué');
    } else {
        console.warn('Loading container non trouvé');
    }
    
    if (mainContent) {
        mainContent.style.display = 'block';
        console.log('Main content affiché');
    } else {
        console.warn('Main content non trouvé');
    }
}

function showError(message) {
    console.error('Affichage erreur:', message);
    
    const loadingContainer = document.getElementById('loadingContainer');
    const errorContainer = document.getElementById('errorContainer');
    const errorText = document.getElementById('errorText');
    
    if (loadingContainer) loadingContainer.style.display = 'none';
    
    if (errorContainer) {
        errorContainer.style.display = 'block';
        if (errorText) {
            errorText.textContent = message;
        }
    } else {
        // Fallback si pas d'errorContainer
        console.error('Error container non trouvé, affichage dans results-container');
        const resultsContainer = document.getElementById('results-container');
        if (resultsContainer) {
            resultsContainer.innerHTML = `
                <div class="alert alert-danger text-center">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    <strong>Erreur:</strong> ${escapeHtml(message)}
                    <br><br>
                    <button onclick="retryLoading()" class="btn btn-primary">
                        <i class="fas fa-redo me-2"></i>Réessayer
                    </button>
                </div>
            `;
        }
    }
    
    isDisplayed = true;
}

// ================================
// AFFICHAGE PRINCIPAL DES DONNÉES
// ================================

function displayAnalysisFromData(data) {
    console.log('=== DÉBUT AFFICHAGE DES DONNÉES ===');
    console.log('Données reçues:', data);
    
    if (isDisplayed) {
        console.log('Affichage déjà effectué - Reset pour nouvel affichage');
        isDisplayed = false;
    }
    
    isDisplayed = true;
    
    let analysisData = data;
    
    // Gérer les différentes structures de données possibles
    if (data.analysis) {
        analysisData = data.analysis;
        console.log('Utilisation de data.analysis:', analysisData);
    } else if (data.data) {
        analysisData = data.data;
        console.log('Utilisation de data.data:', analysisData);
    }

    // Vérification du container principal
    const resultsContainer = document.getElementById('results-container');
    if (!resultsContainer) {
        console.error('Container results-container NON TROUVÉ');
        showError('Erreur: Container d\'affichage non trouvé');
        return;
    }

    console.log('Container results-container trouvé');

    // Extraction des données avec fallbacks robustes
    const mode = analysisData.mode || data.mode || 'Document analysé';
    const keywords = analysisData.mots_cles || analysisData.keywords || data.mots_cles || data.keywords || [];
    const analysisDate = analysisData.created_at || analysisData.date || data.date || data.created_at || new Date().toISOString();
    const results = analysisData.results || data.results || [];
    const statistics = analysisData.statistics || data.statistics || {};

    console.log('Données extraites:', { 
        mode, 
        keywords: keywords.length ? keywords : 'Aucun mot-clé', 
        analysisDate, 
        resultsCount: results.length,
        hasStatistics: Object.keys(statistics).length > 0
    });

    // Mise à jour des détails de l'analyse
    try {
        updateAnalysisDetails(mode, keywords, analysisDate);
        console.log('Détails mis à jour');
    } catch (error) {
        console.error('Erreur mise à jour détails:', error);
    }
    
    // Mise à jour des statistiques
    try {
        updateStatistics(statistics, results);
        console.log('Statistiques mises à jour');
    } catch (error) {
        console.error('Erreur mise à jour statistiques:', error);
    }
    
    // Affichage des résultats - PARTIE CRITIQUE
    try {
        displayResultsData(results, keywords);
        console.log('Résultats affichés');
    } catch (error) {
        console.error('Erreur affichage résultats:', error);
        resultsContainer.innerHTML = `
            <div class="alert alert-danger">
                <h4>Erreur d'affichage</h4>
                <p>Une erreur est survenue lors de l'affichage des résultats: ${error.message}</p>
                <button onclick="forceDisplayTest()" class="btn btn-warning">Test d'affichage</button>
            </div>
        `;
    }
    
    console.log('=== FIN AFFICHAGE DES DONNÉES ===');
}

// ================================
// MISE À JOUR DES DÉTAILS
// ================================

function updateAnalysisDetails(mode, keywords, date) {
    console.log('Mise à jour des détails');
    
    try {
        const modeDisplay = document.getElementById('modeDisplay');
        const keywordsDisplay = document.getElementById('keywordsDisplay');
        const dateDisplay = document.getElementById('dateDisplay');
        
        if (modeDisplay) {
            modeDisplay.textContent = mode || 'Mode inconnu';
        }
        
        if (keywordsDisplay) {
            let keywordText = 'Aucun mot-clé';
            if (Array.isArray(keywords) && keywords.length > 0) {
                keywordText = keywords.join(', ');
            } else if (typeof keywords === 'string' && keywords.trim()) {
                keywordText = keywords;
            }
            keywordsDisplay.textContent = keywordText;
        }
        
        if (dateDisplay) {
            let formattedDate = 'Date inconnue';
            try {
                if (date) {
                    formattedDate = new Date(date).toLocaleString('fr-FR', {
                        year: 'numeric',
                        month: 'long', 
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                    });
                }
            } catch (e) {
                console.warn('Erreur formatage date:', e);
                formattedDate = date ? String(date).substring(0, 20) : 'Date invalide';
            }
            dateDisplay.textContent = formattedDate;
        }
        
        console.log('Détails mis à jour avec succès');
        
    } catch (error) {
        console.error('Erreur dans updateAnalysisDetails:', error);
    }
}

function updateStatistics(statistics, results) {
    console.log('Mise à jour des statistiques');
    
    const statsContainer = document.getElementById('statsContainer');
    if (!statsContainer) {
        console.warn('Stats container non trouvé');
        return;
    }
    
    try {
        const totalResults = results.length || statistics.totalResults || 0;
        const sourcesCount = statistics.sourcesCount || new Set(results.map(r => r.source || r.site)).size || 0;
        const analysisTime = statistics.analysisTime || statistics.processingTime || 'N/A';
        
        statsContainer.innerHTML = `
            <div class="stats-card">
                <i class="fas fa-search stats-icon"></i>
                <span class="stats-number">${totalResults}</span>
                <div class="stats-label">Résultats trouvés</div>
            </div>
            <div class="stats-card">
                <i class="fas fa-globe stats-icon"></i>
                <span class="stats-number">${sourcesCount}</span>
                <div class="stats-label">Sources</div>
            </div>
            <div class="stats-card">
                <i class="fas fa-clock stats-icon"></i>
                <span class="stats-number">${analysisTime}</span>
                <div class="stats-label">Temps d'analyse</div>
            </div>
        `;
        
    } catch (error) {
        console.error('Erreur dans updateStatistics:', error);
        statsContainer.innerHTML = '<div class="alert alert-warning">Erreur chargement statistiques</div>';
    }
}

function displayResultsData(results, keywords) {
    console.log('=== DÉBUT AFFICHAGE RÉSULTATS ===');
    console.log('Paramètres:', { 
        resultsLength: results?.length || 0, 
        keywordsLength: keywords?.length || 0,
        keywords: keywords
    });
    
    const resultsContainer = document.getElementById('results-container');
    
    if (!resultsContainer) {
        console.error('ERREUR CRITIQUE: Container results-container non trouvé');
        return;
    }
    
    resultsContainer.innerHTML = '';
    console.log('Container vidé');
    
    // CAS 1: Aucun résultat
    if (!results || !Array.isArray(results) || results.length === 0) {
        console.log('Aucun résultat à afficher');
        
        const noResultsHTML = `
            <div class="text-center py-5">
                <i class="fas fa-search fa-3x text-muted mb-3"></i>
                <h5 class="text-dark">Aucun résultat trouvé</h5>
                <p class="text-muted">
                    Aucun résultat trouvé pour les mots-clés spécifiés.
                    ${Array.isArray(keywords) && keywords.length > 0 ? 
                        '<br>Mots-clés recherchés: <strong>' + keywords.join(', ') + '</strong>' : ''}
                </p>
                <div class="mt-3">
                    <a href="/previsions" class="btn btn-primary-modern me-2">
                        <i class="fas fa-plus me-2"></i>Nouvelle recherche
                    </a>
                    <button onclick="forceDisplayTest()" class="btn btn-outline-secondary">
                        <i class="fas fa-flask me-2"></i>Test d'affichage
                    </button>
                </div>
            </div>
        `;
        
        resultsContainer.innerHTML = noResultsHTML;
        console.log('Message "aucun résultat" affiché');
        return;
    }
    
    console.log(`Affichage de ${results.length} résultat(s)`);
    
    let resultsHTML = '';
    let successfulCards = 0;
    let failedCards = 0;
    
    results.forEach((result, index) => {
        try {
            console.log(`Création carte ${index + 1}:`, {
                title: result.title || result.titre,
                hasContent: !!(result.content || result.texte || result.description),
                source: result.source || result.site
            });
            
            // Extraction flexible des données de résultat
            const title = result.title || result.titre || `Résultat ${index + 1}`;
            const content = result.content || result.texte || result.description || 'Contenu non disponible';
            const source = result.source || result.site || 'Source inconnue';
            const url = result.url || result.lien || '#';
            const resultDate = result.date || result.created_at || 'Date inconnue';
            
            // Validation URL
            const validUrl = url && url !== '#' && (url.startsWith('http') || url.startsWith('https')) ? url : null;
            
            // Construction HTML de la carte
            const cardHTML = `
                <div class="card mb-3 border-0 shadow-sm" data-result-index="${index}">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h6 class="card-title fw-bold mb-0">${escapeHtml(title)}</h6>
                        </div>
                        
                        <p class="card-text text-dark mb-3">
                            ${highlightKeywords(escapeHtml(String(content).substring(0, 300)), keywords)}
                            ${String(content).length > 300 ? '...' : ''}
                        </p>
                        
                        <div class="d-flex justify-content-between align-items-center">
                            <div class="text-muted">
                                <small>
                                    <i class="fas fa-globe me-1"></i>${escapeHtml(source)}
                                    <span class="mx-2">•</span>
                                    <i class="fas fa-calendar me-1"></i>${escapeHtml(String(resultDate).substring(0, 20))}
                                </small>
                            </div>
                            <div>
                                ${validUrl ? `<a href="${validUrl}" target="_blank" class="btn btn-outline-primary btn-sm me-2">
                                    <i class="fas fa-external-link-alt me-1"></i>Source
                                </a>` : ''}
                                <button class="btn btn-outline-danger btn-sm" onclick="removeResult(${index})" title="Supprimer ce résultat">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            resultsHTML += cardHTML;
            successfulCards++;
            
        } catch (cardError) {
            console.error(`Erreur création carte ${index + 1}:`, cardError);
            failedCards++;
            
            resultsHTML += `
                <div class="card mb-3 border-danger">
                    <div class="card-body">
                        <div class="alert alert-danger mb-0">
                            <i class="fas fa-exclamation-triangle me-2"></i>
                            Erreur d'affichage du résultat ${index + 1}: ${cardError.message}
                        </div>
                    </div>
                </div>
            `;
        }
    });
    
    // Injection du HTML dans le container
    resultsContainer.innerHTML = resultsHTML;
    
    // Sauvegarde des résultats actuels
    currentResults = results;
    
    console.log(`Affichage terminé: ${successfulCards} réussies, ${failedCards} échouées`);
    console.log('=== FIN AFFICHAGE RÉSULTATS ===');
}

// ================================
// CHARGEMENT DEPUIS FLASK
// ================================

function loadSpecificAnalysisFlask(analysisId) {
    console.log('Chargement analyse spécifique Flask:', analysisId);
    
    if (isDisplayed) {
        console.log('Affichage déjà effectué, arrêt de loadSpecificAnalysisFlask');
        return;
    }
    
    // URL Flask pour récupérer une analyse spécifique
    const apiUrl = `/api/analysis/${analysisId}`;
    
    fetch(apiUrl)
        .then(response => {
            if (!response.ok) {
                throw new Error(`Erreur API: ${response.status} ${response.statusText}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Analyse spécifique récupérée:', data);
            hideLoadingShowResults();
            
            if (data.success) {
                displayAnalysisFromData(data.data || data);
            } else {
                showError(data.error || 'Erreur inconnue');
            }
        })
        .catch(error => {
            console.error('Erreur récupération analyse:', error);
            showError(`Erreur lors du chargement de l'analyse: ${error.message}`);
        });
}

function loadPreviousAnalysesFlask() {
    console.log('Chargement des analyses précédentes Flask...');
    
    if (isDisplayed) {
        console.log('Affichage déjà effectué, arrêt de loadPreviousAnalysesFlask');
        return;
    }
    
    // URL Flask pour récupérer les analyses
    const apiUrl = `/resultats?limit=10&page=1`;
    
    fetch(apiUrl)
        .then(response => {
            console.log('Réponse API analyses Flask:', response.status);
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return response.text(); // Récupérer comme texte d'abord
        })
        .then(html => {
            console.log('HTML reçu de Flask');
            // Si c'est du HTML, rediriger vers la page des résultats
            if (html.includes('<!DOCTYPE html>')) {
                window.location.href = '/resultats';
                return;
            }
            
            // Sinon, essayer de parser comme JSON
            try {
                const json = JSON.parse(html);
                console.log('Données analyses reçues:', json);
                hideLoadingShowResults();
                
                if (json.success && json.analyses && json.analyses.length > 0) {
                    // Prendre la première analyse disponible
                    const firstAnalysis = json.analyses[0];
                    console.log('Chargement première analyse:', firstAnalysis.id);
                    
                    isDisplayed = false;
                    loadSpecificAnalysisFlask(firstAnalysis.id);
                } else {
                    showSimpleMessage(
                        'Aucune analyse trouvée',
                        'Aucune analyse précédente disponible. Créez votre première analyse !',
                        'info'
                    );
                }
            } catch (parseError) {
                console.error('Erreur parsing JSON:', parseError);
                window.location.href = '/resultats';
            }
        })
        .catch(err => {
            console.error("Erreur API analyses Flask:", err);
            showSimpleMessage(
                'Erreur de chargement', 
                `Impossible de charger les analyses: ${err.message}`,
                'error'
            );
        });
}

// ================================
// FONCTIONS UTILITAIRES
// ================================

function removeResult(index) {
    if (confirm('Êtes-vous sûr de vouloir supprimer ce résultat ?')) {
        const resultElement = document.querySelector(`[data-result-index="${index}"]`);
        if (resultElement) {
            resultElement.remove();
            currentResults.splice(index, 1);
            
            // Recalcul des index des cartes restantes
            document.querySelectorAll('[data-result-index]').forEach((card, newIndex) => {
                card.setAttribute('data-result-index', newIndex);
                const removeBtn = card.querySelector('button[onclick*="removeResult"]');
                if (removeBtn) {
                    removeBtn.setAttribute('onclick', `removeResult(${newIndex})`);
                }
            });
            
            if (currentResults.length === 0) {
                document.getElementById('results-container').innerHTML = `
                    <div class="text-center py-5">
                        <i class="fas fa-inbox fa-3x text-muted mb-3"></i>
                        <h5>Aucun résultat disponible</h5>
                        <p>Tous les résultats ont été supprimés.</p>
                        <a href="/previsions" class="btn btn-primary-modern">
                            <i class="fas fa-plus me-2"></i>Nouvelle recherche
                        </a>
                    </div>
                `;
            }
        }
    }
}

function retryLoading() {
    console.log('Retry loading demandé');
    
    const errorContainer = document.getElementById('errorContainer');
    const loadingContainer = document.getElementById('loadingContainer');
    
    if (errorContainer) errorContainer.style.display = 'none';
    if (loadingContainer) loadingContainer.style.display = 'block';
    
    // Reset des flags
    isDisplayed = false;
    
    // Relancer le chargement
    setTimeout(() => {
        loadAnalysisResults();
    }, 500);
}

function exportResults() {
    if (!currentResults || currentResults.length === 0) {
        alert('Aucun résultat à exporter.');
        return;
    }
    
    const exportData = {
        analysisDetails: analysisData,
        results: currentResults,
        exportDate: new Date().toISOString(),
        totalResults: currentResults.length
    };
    
    const dataStr = JSON.stringify(exportData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `resultats_analyse_${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    URL.revokeObjectURL(url);
    
    const button = event.target.closest('button');
    if (button) {
        const originalHTML = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check me-2"></i>Exporté !';
        button.disabled = true;
        
        setTimeout(() => {
            button.innerHTML = originalHTML;
            button.disabled = false;
        }, 2000);
    }
}

function shareResults() {
    const shareUrl = `${window.location.origin}${window.location.pathname}${window.location.search}`;
    
    if (navigator.share) {
        navigator.share({
            title: 'Résultats d\'Analyse',
            text: 'Découvrez les résultats de cette analyse',
            url: shareUrl
        }).catch(err => {
            console.error('Erreur partage:', err);
            fallbackShare(shareUrl);
        });
    } else {
        fallbackShare(shareUrl);
    }
}

function fallbackShare(url) {
    navigator.clipboard.writeText(url).then(() => {
        const button = event.target.closest('button');
        if (button) {
            const originalHTML = button.innerHTML;
            button.innerHTML = '<i class="fas fa-check me-2"></i>Lien copié !';
            
            setTimeout(() => {
                button.innerHTML = originalHTML;
            }, 2000);
        }
    }).catch(err => {
        console.error('Erreur copie:', err);
        alert('Impossible de copier le lien. URL: ' + url);
    });
}

function showSimpleMessage(title, message, type = 'info') {
    console.log(`Affichage message: ${title}`);
    
    isDisplayed = true;
    
    const resultsContainer = document.getElementById('results-container');
    
    if (resultsContainer) {
        const iconClass = type === 'error' ? 'fas fa-exclamation-triangle text-danger' : 
                         type === 'success' ? 'fas fa-check-circle text-success' :
                         'fas fa-info-circle text-info';
        
        const alertClass = type === 'error' ? 'alert-danger' : 
                          type === 'success' ? 'alert-success' : 
                          'alert-info';
        
        resultsContainer.innerHTML = `
            <div class="text-center py-5">
                <i class="${iconClass} fa-3x mb-3"></i>
                <h4>${escapeHtml(title)}</h4>
                <div class="alert ${alertClass} mx-auto" style="max-width: 500px;">
                    ${escapeHtml(message)}
                </div>
                <div class="mt-3">
                    <a href="/" class="btn btn-primary-modern me-2">
                        <i class="fas fa-home me-2"></i>Retour à l'accueil
                    </a>
                    <button onclick="forceDisplayTest()" class="btn btn-outline-secondary">
                        <i class="fas fa-flask me-2"></i>Test d'affichage
                    </button>
                </div>
            </div>
        `;
    }
}

// ================================
// FONCTIONS UTILITAIRES DE FORMATAGE
// ================================

function highlightKeywords(text, keywords) {
    if (!text || !keywords) {
        return text || '';
    }
    
    const keywordArray = Array.isArray(keywords) ? keywords : 
                        (typeof keywords === 'string' ? keywords.split(',').map(k => k.trim()) : []);
    
    let highlighted = text;
    keywordArray.forEach(keyword => {
        if (keyword && keyword.trim()) {
            const regex = new RegExp(`(${escapeRegExp(keyword.trim())})`, 'gi');
            highlighted = highlighted.replace(regex, '<mark class="bg-warning">$1</mark>');
        }
    });
    return highlighted;
}

function escapeRegExp(string) {
    return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function forceDisplayTest() {
    console.log('=== TEST D\'AFFICHAGE FORCÉ ===');
    
    isDisplayed = false;
    hideLoadingShowResults();
    
    const testData = {
        mode: 'Test Mode - Flask Local',
        mots_cles: ['test', 'debug', 'affichage'],
        keywords: ['test', 'debug', 'affichage'],
        created_at: new Date().toISOString(),
        date: new Date().toISOString(),
        results: [
            {
                title: 'Résultat de test #1 - Flask',
                content: 'Ceci est un contenu de test pour vérifier que l\'affichage fonctionne correctement avec Flask. Ce résultat contient les mots-clés test et debug.',
                source: 'Source de test Flask',
                url: 'http://localhost:5000/test1',
                date: new Date().toLocaleDateString('fr-FR')
            },
            {
                title: 'Résultat de test #2 - Affichage Local',
                content: 'Un second résultat de test avec du contenu plus long pour vérifier la troncature et l\'affichage. Ce texte est volontairement plus long pour tester les cas d\'usage réels avec Flask et voir comment le système gère les contenus de taille variable avec les mots-clés affichage et test.',
                source: 'Autre source test Flask',
                url: 'http://localhost:5000/test2', 
                date: new Date().toLocaleDateString('fr-FR')
            },
            {
                title: 'Résultat test sans URL',
                content: 'Ce résultat de test n\'a pas d\'URL valide pour tester ce cas de figure avec debug et Flask.',
                source: 'Source sans lien',
                date: 'Aujourd\'hui'
            }
        ],
        statistics: {
            totalResults: 3,
            sourcesCount: 3,
            analysisTime: 2.5
        }
    };
    
    console.log('Données de test préparées:', testData);
    
    try {
        displayAnalysisFromData(testData);
        console.log('Test d\'affichage terminé avec succès');
        
        setTimeout(() => {
            const container = document.getElementById('results-container');
            const cardsCount = container ? container.querySelectorAll('.card').length : 0;
            console.log(`Vérification post-test: ${cardsCount} cartes affichées`);
            
            if (cardsCount === 0) {
                console.error('PROBLÈME: Aucune carte affichée après le test');
                container.innerHTML = `
                    <div class="alert alert-danger">
                        <h4>Échec du test d'affichage</h4>
                        <p>Le test n'a pas réussi à afficher les cartes. Vérifiez:</p>
                        <ul>
                            <li>La présence des éléments HTML requis</li>
                            <li>Les erreurs JavaScript dans la console</li>
                            <li>Le CSS Bootstrap pour les cartes</li>
                        </ul>
                    </div>
                `;
            }
        }, 1000);
        
    } catch (error) {
        console.error('Erreur dans le test d\'affichage:', error);
        const container = document.getElementById('results-container');
        if (container) {
            container.innerHTML = `
                <div class="alert alert-danger">
                    <h4>Erreur de test</h4>
                    <p>Une erreur est survenue: <code>${error.message}</code></p>
                    <pre>${error.stack}</pre>
                </div>
            `;
        }
    }
}

function diagnosticComplet() {
    console.log('=== DIAGNOSTIC COMPLET ===');
    
    const elements = {
        loadingContainer: document.getElementById('loadingContainer'),
        mainContent: document.getElementById('mainContent'),
        resultsContainer: document.getElementById('results-container'),
        errorContainer: document.getElementById('errorContainer'),
        modeDisplay: document.getElementById('modeDisplay'),
        keywordsDisplay: document.getElementById('keywordsDisplay'), 
        dateDisplay: document.getElementById('dateDisplay'),
        statsContainer: document.getElementById('statsContainer')
    };
    
    console.log('Éléments DOM:', Object.entries(elements).map(([key, el]) => 
        `${key}: ${el ? 'Trouvé' : 'MANQUANT'}`
    ).join(', '));
    
    const urlParams = new URLSearchParams(window.location.search);
    console.log('Paramètres URL:', {
        id: urlParams.get('id'),
        data: urlParams.get('data') ? 'Présent' : 'Absent',
        sessionId: urlParams.get('sessionId'),
        error: urlParams.get('error')
    });
    
    console.log('État des flags:', { isInitialized, isDisplayed });
    
    if (elements.loadingContainer) {
        console.log('Loading container:', {
            display: elements.loadingContainer.style.display,
            visible: elements.loadingContainer.offsetHeight > 0
        });
    }
    
    if (elements.mainContent) {
        console.log('Main content:', {
            display: elements.mainContent.style.display,
            visible: elements.mainContent.offsetHeight > 0
        });
    }
    
    if (elements.resultsContainer) {
        console.log('Results container:', {
            innerHTML: elements.resultsContainer.innerHTML.length + ' chars',
            children: elements.resultsContainer.children.length,
            visible: elements.resultsContainer.offsetHeight > 0
        });
    }
    
    return elements;
}

function forceReset() {
    console.log('=== RESET FORCÉ ===');
    
    isDisplayed = false;
    isInitialized = false;
    currentResults = [];
    analysisData = null;
    
    const containers = ['results-container', 'statsContainer'];
    containers.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.innerHTML = '';
        }
    });
    
    const displays = ['modeDisplay', 'keywordsDisplay', 'dateDisplay'];
    displays.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = '';
        }
    });
    
    const loadingContainer = document.getElementById('loadingContainer');
    const mainContent = document.getElementById('mainContent');
    const errorContainer = document.getElementById('errorContainer');
    
    if (loadingContainer) loadingContainer.style.display = 'block';
    if (mainContent) mainContent.style.display = 'none';
    if (errorContainer) errorContainer.style.display = 'none';
    
    console.log('Reset terminé - État:', { 
        isDisplayed, 
        isInitialized, 
        currentResultsLength: currentResults.length 
    });
}

// ================================
// FONCTIONS DE RÉSUMÉ ADAPTÉES POUR FLASK
// ================================

let currentAnalysisId = null;
let summaryCache = new Map();

function showResumeButton(analysisId) {
    currentAnalysisId = analysisId;
    
    let resumeButton = document.getElementById('resume-button');
    if (!resumeButton) {
        resumeButton = createResumeButton();
        
        const resultsContainer = document.getElementById('results-container') || document.querySelector('.results');
        if (resultsContainer && resultsContainer.parentNode) {
            resultsContainer.parentNode.insertBefore(resumeButton, resultsContainer.nextSibling);
        }
    }
    
    resumeButton.style.display = 'block';
    resumeButton.disabled = false;
}

function createResumeButton() {
    const button = document.createElement('button');
    button.id = 'resume-button';
    button.className = 'btn btn-primary resume-btn';
    button.innerHTML = `
        <i class="fas fa-file-alt"></i>
        <span class="btn-text">Générer un Résumé</span>
        <span class="loading-spinner" style="display: none;">
            <i class="fas fa-spinner fa-spin"></i>
        </span>
    `;
    
    button.addEventListener('click', handleResumeClick);
    
    button.style.cssText = `
        margin: 20px auto;
        display: block;
        padding: 12px 24px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 16px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    `;
    
    return button;
}

async function handleResumeClick() {
    if (!currentAnalysisId) {
        showNotification('Erreur: Aucune analyse sélectionnée', 'error');
        return;
    }
    
    const button = document.getElementById('resume-button');
    const btnText = button.querySelector('.btn-text');
    const spinner = button.querySelector('.loading-spinner');
    
    button.disabled = true;
    btnText.style.display = 'none';
    spinner.style.display = 'inline-block';
    
    try {
        if (summaryCache.has(currentAnalysisId)) {
            displaySummary(summaryCache.get(currentAnalysisId));
            return;
        }
        
        showNotification('Génération du résumé en cours...', 'info');
        
        // Appel Flask pour générer le résumé
        const response = await fetch(`/api/resume/${currentAnalysisId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin'
        });
        
        const data = await response.json();
        
        if (data.success) {
            summaryCache.set(currentAnalysisId, data);
            displaySummary(data);
            showNotification('Résumé généré avec succès !', 'success');
        } else {
            throw new Error(data.error || 'Erreur lors de la génération du résumé');
        }
        
    } catch (error) {
        console.error('Erreur génération résumé:', error);
        showNotification(`Erreur: ${error.message}`, 'error');
    } finally {
        button.disabled = false;
        btnText.style.display = 'inline-block';
        spinner.style.display = 'none';
    }
}

function displaySummary(summaryData) {
    const existingSummary = document.getElementById('summary-container');
    if (existingSummary) {
        existingSummary.remove();
    }
    
    const summaryContainer = createSummaryContainer(summaryData);
    
    const resumeButton = document.getElementById('resume-button');
    resumeButton.parentNode.insertBefore(summaryContainer, resumeButton.nextSibling);
    
    setTimeout(() => {
        summaryContainer.style.opacity = '1';
        summaryContainer.style.transform = 'translateY(0)';
    }, 100);
}

function createSummaryContainer(summaryData) {
    const container = document.createElement('div');
    container.id = 'summary-container';
    container.className = 'summary-container';
    
    const summary = summaryData.summary;
    
    container.innerHTML = `
        <div class="summary-header">
            <h3>
                <i class="fas fa-file-alt"></i>
                Résumé de l'Analyse
            </h3>
            <button class="close-summary" onclick="closeSummary()">
                <i class="fas fa-times"></i>
            </button>
        </div>
        
        <div class="summary-content">
            <div class="summary-section">
                <h4><i class="fas fa-robot"></i> Résumé Automatique</h4>
                <div class="auto-summary">
                    ${summary.auto_summary}
                </div>
            </div>
            
            <div class="summary-section">
                <h4><i class="fas fa-key"></i> Points Clés (${summary.key_points.length})</h4>
                <ul class="key-points">
                    ${summary.key_points.map(point => `<li>${point}</li>`).join('')}
                </ul>
            </div>
            
            <div class="summary-section">
                <h4><i class="fas fa-tags"></i> Analyse des Mots-clés</h4>
                <div class="keyword-analysis">
                    ${Object.entries(summary.keyword_analysis).map(([keyword, stats]) => `
                        <div class="keyword-stat">
                            <span class="keyword-name">${keyword}</span>
                            <span class="keyword-count">${stats.count} occurrences</span>
                            <div class="keyword-bar">
                                <div class="keyword-fill" style="width: ${Math.min(stats.count * 10, 100)}%"></div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
            
            <div class="summary-section">
                <h4><i class="fas fa-chart-bar"></i> Statistiques</h4>
                <div class="summary-stats">
                    <div class="stat-item">
                        <span class="stat-label">Résultats analysés:</span>
                        <span class="stat-value">${summary.total_results}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Contenu total:</span>
                        <span class="stat-value">${formatBytes(summary.total_content_length)}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Mots-clés trouvés:</span>
                        <span class="stat-value">${summary.keywords_found.length}</span>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="summary-footer">
            <small>
                <i class="fas fa-clock"></i>
                Généré le ${new Date(summary.generated_at).toLocaleString('fr-FR')}
            </small>
        </div>
    `;
    
    container.style.cssText = `
        background: white;
        border-radius: 12px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        margin: 20px 0;
        padding: 0;
        border: 1px solid #e1e5e9;
        opacity: 0;
        transform: translateY(20px);
        transition: all 0.3s ease;
        max-width: 100%;
        overflow: hidden;
    `;
    
    return container;
}

function closeSummary() {
    const summaryContainer = document.getElementById('summary-container');
    if (summaryContainer) {
        summaryContainer.style.opacity = '0';
        summaryContainer.style.transform = 'translateY(-20px)';
        setTimeout(() => {
            summaryContainer.remove();
        }, 300);
    }
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function showNotification(message, type = 'info') {
    const existingNotifs = document.querySelectorAll('.notification');
    existingNotifs.forEach(notif => notif.remove());
    
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas ${getNotificationIcon(type)}"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" class="notification-close">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    const colors = {
        'success': '#28a745',
        'error': '#dc3545',
        'warning': '#ffc107',
        'info': '#17a2b8'
    };
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${colors[type] || colors.info};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        z-index: 1001;
        max-width: 400px;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

function getNotificationIcon(type) {
    const icons = {
        'success': 'fa-check-circle',
        'error': 'fa-exclamation-circle',
        'warning': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    };
    return icons[type] || icons.info;
}

// ================================
// RACCOURCIS CLAVIER ET DEBUG
// ================================

document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.shiftKey && e.key === 'D') {
        e.preventDefault();
        diagnosticComplet();
    }
    
    if (e.ctrlKey && e.key === 't') {
        e.preventDefault();
        forceDisplayTest();
    }
    
    if (e.ctrlKey && e.key === 'r') {
        e.preventDefault();
        forceReset();
    }
});

// ================================
// INTÉGRATION AVEC LE SYSTÈME EXISTANT
// ================================

function onAnalysisComplete(analysisId, results) {
    if (analysisId && results && results.length > 0) {
        showResumeButton(analysisId);
    }
}

// Export des fonctions pour utilisation globale
window.retryLoading = retryLoading;
window.exportResults = exportResults;
window.shareResults = shareResults;
window.removeResult = removeResult;
window.forceDisplayTest = forceDisplayTest;
window.forceReset = forceReset;
window.diagnosticComplet = diagnosticComplet;
window.loadSpecificAnalysisFlask = loadSpecificAnalysisFlask;
window.loadAnalysisResults = loadAnalysisResults;
window.closeSummary = closeSummary;