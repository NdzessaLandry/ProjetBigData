let currentAnalysisMode = 'document';
let abortController = null;

// on affiche les alertes
function showAlert(message, type = 'info') {
  const alertContainer = document.getElementById('alertContainer');
  const alertDiv = document.createElement('div');
  alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
  alertDiv.innerHTML = `
    <i class="fas fa-${getIconForType(type)} me-2"></i>
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
  `;
  alertContainer.appendChild(alertDiv);
  
  // Auto-supprimer apres 5 secondes
  setTimeout(() => {
    if (alertDiv.parentNode) {
      const bsAlert = new bootstrap.Alert(alertDiv);
      bsAlert.close();
    }
  }, 5000);
}

function getIconForType(type) {
  switch(type) {
    case 'success': return 'check-circle';
    case 'danger': 
    case 'error': return 'exclamation-triangle';
    case 'warning': return 'exclamation-triangle';
    case 'info': return 'info-circle';
    default: return 'info-circle';
  }
}

function showForm(mode) {
  currentAnalysisMode = mode;
 
  document.getElementById('mode').value = mode;
  
  // on affiche les cartes
  document.querySelectorAll('.analysis-option-card').forEach(card => {
    card.classList.remove('selected');
  });
  document.getElementById(`card-${mode}`).classList.add('selected');
  
  document.getElementById('form-documents').style.display = 'none';
  document.getElementById('form-sites').style.display = 'none';
  document.getElementById('form-visual').style.display = 'none';
  
  if (mode === 'document') {
    document.getElementById('form-documents').style.display = 'block';
    // reinitialisation
    document.getElementById('site_select').value = '';
    document.getElementById('site_url').value = '';
    document.getElementById('annee').value = '';
  } else if (mode === 'site') {
    document.getElementById('form-sites').style.display = 'block';
    
    document.getElementById('document').value = '';
  } else if (mode === 'visualisation') {
    document.getElementById('form-visual').style.display = 'block';
    
    document.getElementById('document').value = '';
    document.getElementById('site_select').value = '';
    document.getElementById('site_url').value = '';
  }
  //on affiche keywords pour doc et site
  const keywordGroup = document.getElementById('keyword-and-submit-group');
  if (mode === 'document' || mode === 'site') {
    keywordGroup.classList.add('show');
    keywordGroup.style.display = 'block';
  } else {
    keywordGroup.classList.remove('show');
    keywordGroup.style.display = 'none';
  }
  
  clearErrorMessages();
}

function clearErrorMessages() {
  document.querySelectorAll('.error-message').forEach(el => el.textContent = '');
}

function validateForm() {
  clearErrorMessages();
  let isValid = true;
  
  if (currentAnalysisMode === 'document' || currentAnalysisMode === 'site') {
    const keywords = document.getElementById('keywords').value.trim();
    if (!keywords) {
      document.getElementById('keywords-error').textContent = 'Les mots-clés sont requis.';
      isValid = false;
    }
  }
  
  if (currentAnalysisMode === 'document') {
    
    const docInput = document.getElementById('document');
    const doc = docInput.files[0];
    
    if (!doc) {
      document.getElementById('document-error').textContent = 'Veuillez sélectionner un document.';
      isValid = false;
    } else {
      // on verifie la taille du doc
      if (doc.size > 16 * 1024 * 1024) {
        document.getElementById('document-error').textContent = 'Le fichier est trop volumineux (16MB max).';
        isValid = false;
      }
      
      // on verifie l'extension
      const allowedExtensions = ['.pdf', '.docx', '.txt', '.doc'];
      const fileName = doc.name.toLowerCase();
      const isValidExtension = allowedExtensions.some(ext => fileName.endsWith(ext));
      if (!isValidExtension) {
        document.getElementById('document-error').textContent = 'Format de fichier non supporté. Utilisez PDF, DOCX ou TXT.';
        isValid = false;
      }
    }
  } else if (currentAnalysisMode === 'site') {
    
    const siteSelect = document.getElementById('site_select').value;
    const siteUrl = document.getElementById('site_url').value.trim();
    
    if (!siteSelect && !siteUrl) {
      document.getElementById('url-error').textContent = 'Veuillez sélectionner un site ou entrer une URL.';
      isValid = false;
    } else if (siteSelect && siteUrl) {
      document.getElementById('url-error').textContent = 'Veuillez choisir soit un site prédéfini, soit une URL personnalisée, pas les deux.';
      isValid = false;
    } else if (siteUrl) {
      
      try {
        const urlToValidate = siteUrl.startsWith('http') ? siteUrl : 'https://' + siteUrl;
        new URL(urlToValidate);
      } catch {
        document.getElementById('url-error').textContent = 'Veuillez entrer une URL valide.';
        isValid = false;
      }
    }
    
    const annee = document.getElementById('annee').value.trim();
    if (annee) {
      const year = parseInt(annee);
      const currentYear = new Date().getFullYear();
      if (isNaN(year) || year < 2000 || year > currentYear + 1) {
        showAlert('Année invalide. Utilisez une année entre 2000 et ' + (currentYear + 1), 'warning');
        isValid = false;
      }
    }
  }
  
  return isValid;
}

//debut de l'analyse
async function startAnalysis(formData) {
  try {
    abortController = new AbortController();
    
    const response = await fetch('/analyser', {
      method: 'POST',
      body: formData,
      signal: abortController.signal
    });
    
    if (response.ok) {
      // Si le serveur retourne du JSON
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        const result = await response.json();
        showAlert('Analyse terminée avec succès !', 'success');
        
        // on stocke et on redirige
        sessionStorage.setItem('analysisResults', JSON.stringify(result));
        setTimeout(() => {
          window.location.href = '/resultats';
        }, 1000);
      } else {
        
        showAlert('Analyse terminée avec succès ! Redirection...', 'success');
        setTimeout(() => {
          window.location.href = '/resultats';
        }, 1000);
      }
    } else {
      //msg d'erreur 
      let errorMessage = 'Une erreur est survenue';
      try {
        const errorData = await response.json();
        errorMessage = errorData.error || errorMessage;
      } catch {
        errorMessage = `Erreur ${response.status}: ${response.statusText}`;
      }
      showAlert(`Erreur : ${errorMessage}`, 'danger');
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      showAlert('Analyse annulée.', 'warning');
    } else {
      showAlert(`Erreur de connexion : ${error.message}`, 'danger');
      console.error('Erreur:', error);
    }
  } finally {
    hideLoading();
  }
}

function showLoading() {
  document.getElementById('lancerAnalyseBtn').style.display = 'none';
  document.getElementById('annulerAnalyseBtn').style.display = 'inline-block';
  document.getElementById('loadingIndicator').style.display = 'block';
}

function hideLoading() {
  document.getElementById('lancerAnalyseBtn').style.display = 'inline-block';
  document.getElementById('annulerAnalyseBtn').style.display = 'none';
  document.getElementById('loadingIndicator').style.display = 'none';
}

document.addEventListener('DOMContentLoaded', function() {
  const form = document.getElementById('analyse-form');
  
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      
      if (currentAnalysisMode === 'visualisation') {
        showAlert('La fonctionnalité de visualisation sera bientôt disponible.', 'info');
        return;
      }
      
      if (!validateForm()) {
        showAlert('Veuillez corriger les erreurs dans le formulaire.', 'warning');
        return;
      }
      
      showLoading();
      
      const formData = new FormData();
      formData.append('mode', currentAnalysisMode);
      
      const keywords = document.getElementById('keywords').value.trim();
      formData.append('keywords', keywords);
      
      if (currentAnalysisMode === 'document') {
        const documentFile = document.getElementById('document').files[0];
        if (documentFile) {
          formData.append('document', documentFile);
        }
      } else if (currentAnalysisMode === 'site') {
        const siteSelect = document.getElementById('site_select').value;
        const siteUrl = document.getElementById('site_url').value.trim();
        const annee = document.getElementById('annee').value.trim();
        
        if (siteSelect) {
          formData.append('site_url', siteSelect);
        } else if (siteUrl) {
          
          const fullUrl = siteUrl.startsWith('http') ? siteUrl : 'https://' + siteUrl;
          formData.append('site_url', fullUrl);
        }
        
        if (annee) {
          formData.append('annee', annee);
        }
      }
      
      await startAnalysis(formData);
    });
  }
  
  const cancelBtn = document.getElementById('annulerAnalyseBtn');
  if (cancelBtn) {
    cancelBtn.addEventListener('click', () => {
      if (abortController) {
        abortController.abort();
      }
      hideLoading();
    });
  }
  
  const siteSelect = document.getElementById('site_select');
  const siteUrlInput = document.getElementById('site_url');
  
  if (siteSelect) {
    siteSelect.addEventListener('change', function() {
      if (this.value && siteUrlInput) {
        siteUrlInput.value = '';
        clearErrorMessages();
      }
    });
  }
  
  if (siteUrlInput) {
    siteUrlInput.addEventListener('input', function() {
      if (this.value.trim() && siteSelect) {
        siteSelect.value = '';
        clearErrorMessages();
      }
    });
  }
  
  showForm('document');
});

async function checkServerHealth() {
  try {
    const response = await fetch('/api/health', {
      method: 'GET',
      timeout: 5000
    });
    
    if (response.ok) {
      const health = await response.json();
      console.log('Serveur en ligne:', health);
      return true;
    }
    return false;
  } catch (error) {
    console.warn('Serveur local non accessible:', error.message);
    return false;
  }
}

document.addEventListener('DOMContentLoaded', async function() {
  const isServerOnline = await checkServerHealth();
  if (!isServerOnline) {
    showAlert('⚠️ Serveur local non accessible. Assurez-vous que Flask fonctionne correctement', 'warning');
  }
});