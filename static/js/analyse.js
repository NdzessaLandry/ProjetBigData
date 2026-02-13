const APP_CONFIG = {
    ENDPOINTS: {
        ANALYSE: "/analyser"
    },
    TIMEOUT: 30000, // 30 secondes
    DEFAULT_USER_ID: null 
};

function changerOption() {
    const choix = document.getElementById('choix-analyse');
    const formDocuments = document.getElementById('form-documents');
    const formSites = document.getElementById('form-sites');
    
    if (!choix || !formDocuments || !formSites) {
        console.error('Éléments de formulaire manquants');
        return;
    }
    
    const choixValue = choix.value;
    
    if (choixValue === 'documents') {
        formDocuments.style.display = 'block';
        formSites.style.display = 'none';
        
        const anneeInput = document.getElementById('annee');
        if (anneeInput) anneeInput.removeAttribute('required');
    } else if (choixValue === 'sites') {
        formDocuments.style.display = 'none';
        formSites.style.display = 'block';
        
        const anneeInput = document.getElementById('annee');
        if (anneeInput) anneeInput.removeAttribute('required');
    }
}

/**
 * Gère l'état de chargement de l'interface
 * @param {boolean} isLoading - État de chargement
 */
function toggleLoadingState(isLoading) {
    const lancerAnalyseBtn = document.getElementById('lancerAnalyseBtn');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const form = document.getElementById('analyse-form');
    
    if (!lancerAnalyseBtn || !loadingIndicator) {
        console.error('Éléments UI de chargement manquants');
        return;
    }
    
    if (isLoading) {
        lancerAnalyseBtn.disabled = true;
        lancerAnalyseBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Analyse en cours...';
        loadingIndicator.style.display = 'block';
        
        if (form) {
            const inputs = form.querySelectorAll('input, select, textarea, button');
            inputs.forEach(input => {
                if (input !== lancerAnalyseBtn) {
                    input.disabled = true;
                }
            });
        }
    } else {
        lancerAnalyseBtn.disabled = false;
        lancerAnalyseBtn.innerHTML = '<i class="fas fa-play me-2"></i>Lancer l\'Analyse';
        loadingIndicator.style.display = 'none';
        
        // Réactiver tous les champs du formulaire
        if (form) {
            const inputs = form.querySelectorAll('input, select, textarea, button');
            inputs.forEach(input => {
                input.disabled = false;
            });
        }
    }
}

/**
 * Affiche les résultats dans l'interface
 * @param {string} content - Contenu HTML à afficher
 * @param {boolean} isError - Indique si c'est un message d'erreur
 */
function displayResults(content, isError = false) {
    const resultatsDiv = document.getElementById('resultats');
    if (!resultatsDiv) {
        console.error('Élément résultats introuvable');
        return;
    }
    
    if (isError) {
        resultatsDiv.innerHTML = `
            <div class="alert alert-danger" role="alert">
                <i class="fas fa-exclamation-triangle me-2"></i>
                ${content}
            </div>
        `;
    } else if (content) {
        resultatsDiv.innerHTML = `
            <div class="alert alert-success" role="alert">
                <i class="fas fa-check-circle me-2"></i>
                ${content}
            </div>
        `;
    } else {
        resultatsDiv.innerHTML = '';
    }
}

/**
 * Valide les données pour l'analyse de documents
 * @param {File} documentFile - Fichier document
 * @param {string} motsCles - Mots-clés
 * @returns {boolean} True si valide
 */
function validateDocumentData(documentFile, motsCles) {
    if (!documentFile || documentFile.size === 0) {
        displayResults("Veuillez sélectionner un document valide.", true);
        return false;
    }
    
    if (!motsCles || motsCles.trim() === '') {
        displayResults("Veuillez saisir des mots-clés.", true);
        return false;
    }
    
    const allowedExtensions = ['.pdf', '.txt', '.docx', '.doc'];
    const fileName = documentFile.name.toLowerCase();
    const isValidExtension = allowedExtensions.some(ext => fileName.endsWith(ext));
    
    if (!isValidExtension) {
        displayResults("Type de fichier non supporté. Utilisez PDF, TXT, DOC ou DOCX.", true);
        return false;
    }
    
    const maxSize = 16 * 1024 * 1024; // 16MB
    if (documentFile.size > maxSize) {
        displayResults("Le fichier est trop volumineux (max 16MB).", true);
        return false;
    }
    
    return true;
}

/**
 * Valide les données pour l'analyse de sites
 * @param {string} siteURL - URL du site
 * @param {string} motsCles - Mots-clés
 * @param {string} annee - Année (optionnel)
 * @returns {boolean} True si valide
 */
function validateSiteData(siteURL, motsCles, annee = '') {
    if (!siteURL || siteURL.trim() === '') {
        displayResults("Veuillez saisir une URL de site.", true);
        return false;
    }
    
    if (!motsCles || motsCles.trim() === '') {
        displayResults("Veuillez saisir des mots-clés.", true);
        return false;
    }
    
    try {
        const urlToTest = siteURL.startsWith('http') ? siteURL : 'https://' + siteURL;
        new URL(urlToTest);
    } catch (e) {
        displayResults("Veuillez saisir une URL valide (ex: https://exemple.com).", true);
        return false;
    }
    
    if (annee && annee.trim()) {
        const currentYear = new Date().getFullYear();
        const year = parseInt(annee);
        if (isNaN(year) || year < 2000 || year > currentYear) {
            displayResults(`Veuillez entrer une année valide entre 2000 et ${currentYear}.`, true);
            return false;
        }
    }
    
    return true;
}

/**
 * Génère un ID utilisateur unique
 * @returns {string} ID utilisateur
 */
function generateUserId() {
    return `user_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

/**
 * Effectue une requête HTTP avec gestion d'erreurs et timeout
 * @param {string} url - URL de l'endpoint
 * @param {Object} options - Options de la requête
 * @returns {Promise} Promesse de la réponse
 */
async function makeFlaskRequest(url, options) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), APP_CONFIG.TIMEOUT);
    
    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal,
            credentials: 'same-origin' // Important pour les sessions Flask
        });
        
        clearTimeout(timeoutId);
        
        // Pour Flask, on peut recevoir soit JSON soit une redirection HTML
        const contentType = response.headers.get('content-type');
        
        if (response.redirected || response.url.includes('/resultats/')) {
            
            return {
                success: true,
                redirect: true,
                url: response.url
            };
        }
        
        if (!response.ok) {
            if (contentType && contentType.includes('application/json')) {
                const errorData = await response.json();
                throw new Error(errorData.error || `Erreur ${response.status}`);
            } else {
                throw new Error(`Erreur ${response.status}: ${response.statusText}`);
            }
        }
        
        // Tenter de parser en JSON si possible
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        } else {
            // Si c'est du HTML, probablement une redirection ou une page d'erreur
            return {
                success: false,
                error: 'Réponse inattendue du serveur'
            };
        }
        
    } catch (error) {
        clearTimeout(timeoutId);
        
        if (error.name === 'AbortError') {
            throw new Error('Délai d\'attente dépassé. Veuillez réessayer.');
        }
        
        if (error instanceof TypeError && error.message.includes('fetch')) {
            throw new Error('Impossible de contacter le serveur. Vérifiez votre connexion.');
        }
        
        throw error;
    }
}

/**
 * Traite l'analyse de documents
 * @param {File} documentFile - Fichier document
 * @param {string} motsCles - Mots-clés
 */
async function processDocumentAnalysis(documentFile, motsCles) {
    if (!validateDocumentData(documentFile, motsCles)) {
        return;
    }
    
    const formData = new FormData();
    formData.append('document', documentFile);
    formData.append('mode', 'document');
    formData.append('keywords', motsCles.trim());
    formData.append('user_id', APP_CONFIG.DEFAULT_USER_ID || generateUserId());
    
    try {
        const data = await makeFlaskRequest(APP_CONFIG.ENDPOINTS.ANALYSE, {
            method: 'POST',
            body: formData
        });
        
        handleAnalysisResponse(data, 'document');
        
    } catch (error) {
        console.error('Erreur analyse document:', error);
        displayResults(`Erreur lors de l'analyse : ${error.message}`, true);
    }
}

/**
 * Traite l'analyse de sites
 * @param {string} siteURL - URL du site
 * @param {string} motsCles - Mots-clés
 * @param {string} annee - Année (optionnel)
 */
async function processSiteAnalysis(siteURL, motsCles, annee = '') {
    if (!validateSiteData(siteURL, motsCles, annee)) {
        return;
    }
    
    // S'assurer que l'URL a un protocole
    const finalUrl = siteURL.startsWith('http') ? siteURL : 'https://' + siteURL;
    
    const formData = new FormData();
    formData.append('mode', 'site');
    formData.append('site_url', finalUrl);
    formData.append('keywords', motsCles.trim());
    formData.append('user_id', APP_CONFIG.DEFAULT_USER_ID || generateUserId());
    
    if (annee && annee.trim()) {
        formData.append('annee', annee.trim());
    }
    
    try {
        const data = await makeFlaskRequest(APP_CONFIG.ENDPOINTS.ANALYSE, {
            method: 'POST',
            body: formData
        });
        
        handleAnalysisResponse(data, 'site');
        
    } catch (error) {
        console.error('Erreur analyse site:', error);
        displayResults(`Erreur lors de l'analyse : ${error.message}`, true);
    }
}

/**
 * Gère la réponse de l'API d'analyse Flask
 * @param {Object} data - Données de réponse
 * @param {string} type - Type d'analyse ('document' ou 'site')
 */
function handleAnalysisResponse(data, type) {
    if (!data) {
        displayResults("Aucune donnée reçue du serveur.", true);
        return;
    }
    
    // Gestion des redirections Flask
    if (data.redirect && data.url) {
        displayResults(`Analyse terminée avec succès ! Redirection en cours...`);
        setTimeout(() => {
            window.location.href = data.url;
        }, 1500);
        return;
    }
    
    if (!data.success) {
        const errorMessage = data.error || data.message || 'Erreur inconnue lors de l\'analyse';
        displayResults(`Erreur : ${errorMessage}`, true);
        return;
    }
    
    // Si on a des résultats mais pas de redirection, afficher un message de succès
    if (data.success) {
        let message = `Analyse ${type === 'document' ? 'du document' : 'du site'} terminée avec succès !`;
        
        if (data.analysis_id) {
            message += ` ID d'analyse : ${data.analysis_id}`;
            // Redirection vers la page de résultats
            setTimeout(() => {
                window.location.href = `/resultats/${data.analysis_id}`;
            }, 2000);
        } else if (data.results_count !== undefined) {
            message += ` ${data.results_count} résultat(s) trouvé(s).`;
        }
        
        displayResults(message);
    }
}

/**
 * Réinitialise le formulaire
 */
function resetForm() {
    const analyseForm = document.getElementById('analyse-form');
    if (analyseForm) {
        analyseForm.reset();
        displayResults('');
        // Réafficher le formulaire par défaut
        changerOption();
    }
}

/**
 * Affiche un message d'information pour des fonctionnalités non disponibles
 */
function showInfoMessage(message, type = 'info') {
    const alertClass = type === 'info' ? 'alert-info' : 
                      type === 'warning' ? 'alert-warning' : 
                      type === 'success' ? 'alert-success' : 'alert-danger';
    
    const resultatsDiv = document.getElementById('resultats');
    if (resultatsDiv) {
        resultatsDiv.innerHTML = `
            <div class="alert ${alertClass}" role="alert">
                <i class="fas fa-info-circle me-2"></i>
                ${message}
            </div>
        `;
    }
}

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function () {
    // Initialisation du formulaire par défaut
    setTimeout(changerOption, 100);
    
    const analyseForm = document.getElementById('analyse-form');
    
    if (!analyseForm) {
        console.error('Formulaire d\'analyse introuvable');
        return;
    }
    
    // Gestion du changement d'option
    const choixAnalyse = document.getElementById('choix-analyse');
    if (choixAnalyse) {
        choixAnalyse.addEventListener('change', changerOption);
    }
    
    // Validation en temps réel pour les fichiers
    const documentInput = document.getElementById('document');
    if (documentInput) {
        documentInput.addEventListener('change', function() {
            const file = this.files[0];
            const fileInfo = document.getElementById('file-info');
            
            if (file) {
                const sizeInMB = (file.size / (1024 * 1024)).toFixed(2);
                const infoText = `Fichier sélectionné: ${file.name} (${sizeInMB} MB)`;
                
                if (fileInfo) {
                    fileInfo.textContent = infoText;
                    fileInfo.className = 'text-muted mt-1';
                } else {
                    const info = document.createElement('small');
                    info.id = 'file-info';
                    info.className = 'text-muted mt-1';
                    info.textContent = infoText;
                    this.parentNode.appendChild(info);
                }
            }
        });
    }
    
    // Gestion de la soumission du formulaire
    analyseForm.addEventListener('submit', async function (event) {
        event.preventDefault();
        
        // Nettoyage des résultats précédents
        displayResults('');
        
        // Activation de l'état de chargement
        toggleLoadingState(true);
        
        try {
            const choix = document.getElementById('choix-analyse')?.value;
            const motsCles = document.getElementById('mots-cles')?.value;
            
            if (choix === 'documents') {
                const documentFile = document.getElementById('document')?.files[0];
                await processDocumentAnalysis(documentFile, motsCles);
                
            } else if (choix === 'sites') {
                const siteURL = document.getElementById('site')?.value;
                const annee = document.getElementById('annee')?.value || '';
                await processSiteAnalysis(siteURL, motsCles, annee);
                
            } else {
                displayResults("Veuillez sélectionner un type d'analyse.", true);
            }
            
        } catch (error) {
            console.error('Erreur générale:', error);
            displayResults(`Erreur inattendue : ${error.message}`, true);
        } finally {
            toggleLoadingState(false);
        }
    });
    
    // Bouton de réinitialisation si présent
    const resetBtn = document.getElementById('resetBtn');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetForm);
    }
    
    // Messages d'information pour les fonctionnalités
    const infoButtons = document.querySelectorAll('[data-info]');
    infoButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.getAttribute('data-info');
            showInfoMessage(message, 'info');
        });
    });
});

// Gestion globale des erreurs non capturées
window.addEventListener('unhandledrejection', function(event) {
    console.error('Erreur non gérée:', event.reason);
    displayResults('Une erreur inattendue s\'est produite. Veuillez réessayer.', true);
    toggleLoadingState(false);
});

// Gestion de la connexion réseau
window.addEventListener('offline', function() {
    displayResults('Connexion Internet perdue. Vérifiez votre connexion.', true);
});

window.addEventListener('online', function() {
    showInfoMessage('Connexion Internet rétablie.', 'success');
});

// Export des fonctions principales pour utilisation globale
window.changerOption = changerOption;
window.resetForm = resetForm;
window.processDocumentAnalysis = processDocumentAnalysis;
window.processSiteAnalysis = processSiteAnalysis;