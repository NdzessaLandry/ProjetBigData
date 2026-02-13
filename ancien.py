from flask import Flask, request, jsonify, session, render_template, redirect, url_for, flash
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import PyPDF2
import docx
from collections import defaultdict
import os
import json
from werkzeug.utils import secure_filename
from datetime import datetime, timezone
from dateutil import parser
from pathlib import Path
import uuid
import sqlite3
import logging
import time
from functools import wraps
import threading

app = Flask(__name__)

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:47.0) Gecko/20100101 Firefox/47.3 Mozilla/5.0 (Macintosh; Intel Mac OS X x.y; rv:42.0) Gecko/20100101 Firefox/43.4 Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/77.0.3865.90 Safari/537.36 Mozilla/5.0 (iPhone; CPU iPhone OS 11_3_1 like Mac OS X) AppleWebKit/603.1.30 (KHTML, like Gecko) Version/10.0 Mobile/14E304 Safari/602.1', 
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-this-in-production')

UPLOAD_FOLDER_PRIMARY = 'uploads'
UPLOAD_FOLDER_FALLBACK = os.path.join(os.getcwd(), 'uploads')

def get_upload_folder():
    for folder in [UPLOAD_FOLDER_PRIMARY, UPLOAD_FOLDER_FALLBACK]:
        try:
            os.makedirs(folder, exist_ok=True)
            test_file = os.path.join(folder, f'test_{uuid.uuid4().hex[:8]}.tmp')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            logger.info(f"Dossier d'upload sélectionné: {folder}")
            return folder
        except Exception as e:
            logger.warning(f"Impossible d'utiliser {folder}: {e}")
            continue
    
    import tempfile
    temp_dir = tempfile.mkdtemp(prefix='flask_uploads_')
    logger.info(f"Utilisation du dossier temporaire système: {temp_dir}")
    return temp_dir

app.config['UPLOAD_FOLDER'] = get_upload_folder()
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  
app.config['ALLOWED_EXTENSIONS'] = {'.pdf', '.docx', '.txt', '.doc', '.rtf'}
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

# SQLite
DATABASE_PATH = os.environ.get('DATABASE_PATH', 'analyses.db')
logger.info(f"Database SQLite: {DATABASE_PATH}")

# une connexion par thread
db_local = threading.local()

def get_db_connection():
    if not hasattr(db_local, 'connection'):
        try:
            db_local.connection = sqlite3.connect(
                DATABASE_PATH,
                timeout=30.0,
                check_same_thread=False,
                isolation_level=None  # autocommit mode
            )
            db_local.connection.row_factory = sqlite3.Row 
          
            db_local.connection.execute("PRAGMA foreign_keys = ON")
            logger.debug("Nouvelle connexion SQLite créée pour le thread")
        except Exception as e:
            logger.error(f"Erreur de connexion SQLite: {e}")
            return None
    
    return db_local.connection

def return_db_connection(conn):
    # Avec SQLite et thread local, on ne ferme pas la connexion apres chaque utilisation
    pass

def init_database():
    logger.info("Initialisation de la base de données SQLite...")
    conn = get_db_connection()
    
    if not conn:
        logger.error("Impossible de se connecter à la base pour l'initialisation")
        return False
        
    try:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT,
                mode TEXT NOT NULL,
                mots_cles TEXT,  -- JSON stocké comme TEXT
                results TEXT,    -- JSON stocké comme TEXT
                site_url TEXT,
                filename TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_sessions (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT,
                session_data TEXT,  -- JSON stocké comme TEXT
                expires_at DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON analyses(user_id);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at DESC);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_mode ON analyses(mode);')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON analysis_sessions(user_id);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_expires ON analysis_sessions(expires_at);')
        
        conn.commit()
        logger.info("Base de données SQLite initialisée avec succès")
        return True
        
    except Exception as e:
        logger.error(f"Erreur initialisation BDD: {e}")
        conn.rollback()
        return False

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject', 'Contact depuis le site')
        message = request.form.get('message')
        
        flash('Message envoyé avec succès ! Nous vous répondrons sous 24-48h.', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html')

def save_analysis_to_db(user_id, mode, mots_cles, results, site_url=None, filename=None):
    logger.info(f"Sauvegarde - User: {user_id}, Mode: {mode}")

    try:
        if not user_id or not mode or not mots_cles:
            logger.error("Paramètres manquants pour la sauvegarde")
            return None

        mots_cles_json = json.dumps(mots_cles) if not isinstance(mots_cles, str) else mots_cles
        results_json = json.dumps(results) if not isinstance(results, str) else results

    except Exception as e:
        logger.error(f"Erreur préparation données: {e}")
        return None

    conn = get_db_connection()
    if not conn:
        logger.error("Échec connexion DB")
        return None

    try:
        cursor = conn.cursor()

        # Générer un UUID pour SQLite
        analysis_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            INSERT INTO analyses (id, user_id, mode, mots_cles, results, site_url, filename, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            analysis_id,
            str(user_id)[:255],
            str(mode)[:20],
            mots_cles_json,
            results_json,
            site_url[:1000] if site_url else None,
            filename[:255] if filename else None,
            created_at
        ))

        conn.commit()
        logger.info(f"Sauvegarde réussie - ID: {analysis_id}")

        return {'id': analysis_id, 'created_at': created_at}

    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde: {e}")
        conn.rollback()
        return None

def is_allowed_file(filename):
    return Path(filename).suffix.lower() in app.config['ALLOWED_EXTENSIONS']

def get_file_size(filepath):
    try:
        return os.path.getsize(filepath)
    except:
        return 0

def extraction_du_texte(filepath):
    file_ext = Path(filepath).suffix.lower()
    text = ""
    
    try:
        if file_ext == '.pdf':
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page_num, page in enumerate(reader.pages):
                    try:
                        page_text = page.extract_text() or ""
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    except Exception as e:
                        logger.warning(f"Erreur extraction page {page_num + 1}: {e}")
                        continue
                        
        elif file_ext in ['.docx', '.doc']:
            doc = docx.Document(filepath)
            for para_num, para in enumerate(doc.paragraphs):
                try:
                    text += para.text + "\n"
                except Exception as e:
                    logger.warning(f"Erreur extraction paragraphe {para_num}: {e}")
                    continue
                    
        elif file_ext == '.txt':
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            for encoding in encodings:
                try:
                    with open(filepath, 'r', encoding=encoding) as f:
                        text = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            else:
                logger.error(f"Impossible de décoder le fichier avec les encodages testés")
                return None
                
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        if len(text) < 10:
            logger.warning("Texte extrait trop court, possible erreur d'extraction")
            
        return text
        
    except Exception as e:
        logger.error(f"Erreur d'extraction de texte de {filepath}: {e}")
        return None

def division_en_phrases(text):
    if not text:
        return []
    
    sentence_endings = r'(?<=[.!?])\s+'
    sentences = re.split(sentence_endings, text.replace('\n', ' '))
    
    clean_sentences = []
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) > 20 and not re.match(r'^\d+\.?\s*$', sentence):
            clean_sentences.append(sentence)
    
    return clean_sentences

def recherche_mots_cles(sentences, keywords_str):
    if not sentences or not keywords_str:
        return {}
    
    keywords_list = [k.strip().lower() for k in keywords_str.split(',') if k.strip()]
    results = defaultdict(list)
    
    for sentence_index, sentence in enumerate(sentences):
        sentence_lower = sentence.lower()
        
        for keyword in keywords_list:
            keyword_patterns = [
                keyword,
                rf'\b{re.escape(keyword)}\b',
                rf'{re.escape(keyword)}s?',    
            ]
            
            for pattern in keyword_patterns:
                if re.search(pattern, sentence_lower):
                    results[keyword].append({
                        'content': sentence,
                        'source': 'Document analysé',
                        'position': sentence_index,
                        'keyword_matched': keyword,
                        'type': 'document'
                    })
                    break 
    
    return dict(results)

def extract_paragraphs_from_url(url):
    try:
        response = requests.get(url, timeout=20, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        paragraphs_data = []
       
        date_str = None
        date_tag = soup.find('meta', {'property': 'article:published_time'})
        if date_tag and 'content' in date_tag.attrs:
            date_str = date_tag['content']
        else:
            time_tag = soup.find('time')
            if time_tag and time_tag.has_attr('datetime'):
                date_str = time_tag['datetime']
        
        try:
            if date_str:
                date_str = date_str.replace('CEST', '').replace('CET', '').strip()
                
                if re.match(r'^\d{4}-\d{2}-\d{2}\d{2}:\d{2}:\d{2}', date_str):
                    date_str = date_str[:10] + 'T' + date_str[10:]
                
                date_obj = parser.parse(date_str)
            else:
                date_obj = None
        except Exception as ex:
            print(f"Erreur de conversion de la date '{date_str}': {ex}")
            date_obj = None

        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text:
                paragraphs_data.append({
                    'texte': text,
                    'source': url,
                    'date': date_obj.isoformat() if date_obj else datetime.now(timezone.utc).isoformat(),
                })
        return paragraphs_data
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération des paragraphes depuis {url}: {e}")
        return []
        
def extract_links_from_url(url):
    try:
        response = requests.get(url, timeout=20, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        links = set()
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if href.startswith("javascript:") or href.startswith("mailto:") or href in ['#', '']:
                continue
            full_url = urljoin(url, href)
            links.add(full_url)
        return list(links)
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération des liens depuis {url}: {e}")
        return []
        
def analyse_site(url, keywords, annee=None, max_pages=5):
    resultat = defaultdict(list)
    
    if isinstance(keywords, str):
        keywords_list = [kw.strip().lower() for kw in keywords.split(',') if kw.strip()]
    else:
        keywords_list = [str(kw).strip().lower() for kw in keywords if str(kw).strip()]
    
    def process_paragraphs(paragraphs_data, source_url):
        for paragraph_data in paragraphs_data:
            content = paragraph_data.get('texte', '')
            paragraph_date = paragraph_data.get('date')
            
            if annee and paragraph_date:
                try:
                    para_date_obj = parser.parse(paragraph_date)
                    if para_date_obj.year != annee:
                        continue
                except:
                    pass
            
            content_lower = content.lower()
            for keyword in keywords_list:
                if keyword in content_lower:
                    result_item = {
                        'content': content,
                        'source': source_url,
                        'date': paragraph_date,
                        'type': 'site',
                        'url': source_url,
                        'keyword_matched': keyword,
                        'length': len(content)
                    }
                    resultat[keyword].append(result_item)
    
    try:
        logger.info(f"Extraction du contenu principal de {url}")
        paragraphs_data = extract_paragraphs_from_url(url)
        
        if not paragraphs_data:
            return {"error": f"Impossible d'extraire du contenu de {url}"}
        
        process_paragraphs(paragraphs_data, url)
        
        try:
            if max_pages > 1:
                logger.info(f"Recherche de pages connexes sur {url}")
                links = extract_links_from_url(url)
                analyzed_links = 0
                
                for link in links: #[:5]:  
                    if analyzed_links >= max_pages - 1:
                        break
                    try:
                        link_paragraphs = extract_paragraphs_from_url(link)
                        if link_paragraphs:
                            process_paragraphs(link_paragraphs, link)
                            analyzed_links += 1
                    except Exception as link_error:
                        logger.warning(f"Erreur analyse lien {link}: {link_error}")
                        continue
                        
        except Exception as e:
            logger.warning(f"Erreur recherche pages connexes pour {url}: {e}")
        
        if not resultat:
            return {"error": f"Aucun mot-clé trouvé dans le contenu de {url}"}
        
        return dict(resultat)
        
    except Exception as e:
        logger.error(f"Erreur majeure lors de l'analyse de {url}: {e}")
        return {"error": f"Erreur technique lors de l'analyse de {url}: {str(e)}"}

def format_results_for_frontend(analyse_result, keywords_list, mode, filename=None, sources_info=None):
    if not analyse_result:
        logger.warning("Aucun résultat à formater")
        return []

    formatted_results = []
    
    try:
        logger.info(f"Formatage - Mode: {mode}, Type: {type(analyse_result)}")
        
        if isinstance(analyse_result, dict) and "error" not in analyse_result:
            for keyword, phrases_list in analyse_result.items():
                if not isinstance(phrases_list, list):
                    continue
                    
                for i, phrase_data in enumerate(phrases_list):
                    try:
                        if isinstance(phrase_data, dict):
                            content = phrase_data.get('content', phrase_data.get('texte', ''))
                            title_preview = content[:80] + "..." if len(content) > 80 else content
                            
                            source_url = phrase_data.get('source', filename or 'Source inconnue')
                            if mode == 'site' and sources_info:
                                try:
                                    domain = urlparse(source_url).netloc
                                    source_display = domain.replace('www.', '') if domain else source_url
                                except:
                                    source_display = source_url
                            else:
                                source_display = source_url
                            
                            result = {
                                "id": str(uuid.uuid4()),
                                "title": phrase_data.get('title', f'Résultat pour "{keyword}"'),
                                "content": content,
                                "preview": title_preview,
                                "source": source_display,
                                "url": phrase_data.get('url', '#'),
                                "type": phrase_data.get('type', mode),
                                "date": phrase_data.get('date', datetime.now(timezone.utc).isoformat()),
                                "keyword_matched": phrase_data.get('keyword_matched', keyword),
                                "position": phrase_data.get('position', i),
                                "length": len(content),
                                "word_count": len(content.split()) if content else 0
                            }
                            
                        elif isinstance(phrase_data, str):
                            result = {
                                "id": str(uuid.uuid4()),
                                "title": f'Résultat {len(formatted_results) + 1} - {keyword}',
                                "content": phrase_data,
                                "preview": phrase_data,
                                "source": "Document analysé",
                                "url": "#",
                                "type": mode,
                                "keyword_matched": keyword,
                                "position": i,
                                "length": len(phrase_data),
                                "word_count": len(phrase_data.split())
                            }
                        else:
                            continue
                        
                        formatted_results.append(result)
                        
                    except Exception as item_error:
                        logger.error(f"Erreur formatage item {i}: {item_error}")
                        continue
        
        logger.info(f"{len(formatted_results)} résultats formatés avec succès")
        return formatted_results
        
    except Exception as e:
        logger.error(f"Erreur majeure formatage: {e}")
        return [{
            "id": str(uuid.uuid4()),
            "title": "Erreur de formatage",
            "content": f"Les résultats n'ont pas pu être formatés: {str(e)}",
            "source": "Système",
            "url": "#",
            "type": mode,
            "date": datetime.now(timezone.utc).isoformat(),
        }]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/resultats')
def resultats():
    try:
        page = max(1, int(request.args.get('page', 1)))
        limit = min(int(request.args.get('limit', 10)), 100)
        offset = (page - 1) * limit
        
        user_id = request.args.get('user_id')
        mode = request.args.get('mode')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        keyword = request.args.get('keyword')
        
        conn = get_db_connection()
        if not conn:
            flash('Erreur de connexion à la base de données', 'error')
            return render_template('resultats.html', analyses=[], pagination={})
        
        try:
            cursor = conn.cursor()
            
            where_conditions = []
            params = []
            
            if user_id:
                where_conditions.append("user_id = ?")
                params.append(user_id)
            
            if mode:
                where_conditions.append("mode = ?")
                params.append(mode)
            
            if date_from:
                where_conditions.append("created_at >= ?")
                params.append(date_from)
            
            if date_to:
                where_conditions.append("created_at <= ?")
                params.append(date_to)
            
            if keyword:
                where_conditions.append("mots_cles LIKE ?")
                params.append(f'%{keyword}%')
            
            where_clause = " WHERE " + " AND ".join(where_conditions) if where_conditions else ""
            
            count_query = f"SELECT COUNT(*) as total FROM analyses{where_clause};"
            cursor.execute(count_query, params)
            total_record = cursor.fetchone()
            total_count = total_record['total'] if total_record else 0
            
            main_query = f"""
                SELECT id, user_id, mode, mots_cles, results, site_url, filename, created_at
                FROM analyses{where_clause}
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?;
            """
            cursor.execute(main_query, params + [limit, offset])
            
            results = cursor.fetchall()
            
            analyses_list = []
            for result in results:
                try:
                    results_data = json.loads(result['results']) if result['results'] else []
                    mots_cles_data = json.loads(result['mots_cles']) if result['mots_cles'] else []
                    
                    created_at_obj = result['created_at']
                    if isinstance(created_at_obj, str):
                        try:
                            created_at_obj = parser.parse(created_at_obj)
                        except:
                            created_at_obj = datetime.now()
                    
                    stats = {
                        'total_results': len(results_data) if isinstance(results_data, list) else 0,
                        'keywords_found': len(set(r.get('keyword_matched', '') for r in results_data)) if isinstance(results_data, list) else 0
                    }
                    
                    analyses_list.append({
                        'id': result['id'],
                        'user_id': result['user_id'],
                        'mode': result['mode'],
                        'mots_cles': mots_cles_data,
                        'results': results_data,
                        'site_url': result['site_url'],
                        'filename': result['filename'],
                        'created_at': created_at_obj,  
                        'stats': stats
                    })
                    
                except Exception as e:
                    logger.warning(f"Erreur traitement analyse {result['id']}: {e}")
                    continue
            
            pagination = {
                'page': page,
                'limit': limit,
                'total': total_count,
                'returned': len(analyses_list),
                'total_pages': (total_count + limit - 1) // limit
            }
            
            return render_template('resultats.html', 
                                 analyses=analyses_list, 
                                 pagination=pagination)
            
        finally:
            return_db_connection(conn)
            
    except Exception as e:
        logger.error(f"Erreur page résultats: {e}")
        flash(f'Erreur lors du chargement des résultats: {str(e)}', 'error')
        return render_template('resultats.html', analyses=[], pagination={})
    
from dateutil import parser

@app.template_filter('format_datetime')
def format_datetime(date_string, format='%d/%m/%Y à %H:%M'):
    """Convertit une chaîne de date en format lisible"""
    if not date_string:
        return 'Date inconnue'
    
    try:
        if isinstance(date_string, datetime):
            return date_string.strftime(format)
        
        if isinstance(date_string, str):
            dt = parser.parse(date_string)
            return dt.strftime(format)
        
        return str(date_string)
    except Exception as e:
        return 'Format de date invalide'
    
@app.route('/resultats/<analysis_id>')
def view_analysis(analysis_id):
    conn = get_db_connection()
    if not conn:
        flash('Erreur de connexion à la base de données', 'error')
        return redirect(url_for('resultats'))
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, user_id, mode, mots_cles, results, site_url, filename, created_at
            FROM analyses 
            WHERE id = ?;
        """, (analysis_id,))
        
        result = cursor.fetchone()
        
        if not result:
            flash('Analyse non trouvée', 'error')
            return redirect(url_for('resultats'))
        
        try:
            mots_cles_data = json.loads(result['mots_cles']) if result['mots_cles'] else []
            results_data = json.loads(result['results']) if result['results'] else []

            if not isinstance(mots_cles_data, list):
                mots_cles_data = []
            if not isinstance(results_data, list):
                results_data = []
                
        except Exception as json_error:
            logger.error(f"Erreur traitement JSON pour {analysis_id}: {json_error}")
            mots_cles_data = []
            results_data = []
        
        created_at_obj = result['created_at']
        if isinstance(created_at_obj, str):
            try:
                created_at_obj = parser.parse(created_at_obj)
            except:
                created_at_obj = datetime.now()
        
        analysis_data = {
            'id': result['id'],
            'user_id': result['user_id'],
            'mode': result['mode'],
            'keywords': mots_cles_data,
            'results': results_data,
            'site_url': result['site_url'],
            'filename': result['filename'],
            'created_at': created_at_obj,  
            'results_count': len(results_data),
            'keywords_count': len(mots_cles_data)
        }
        
        return render_template('resultats.html', analysis=analysis_data, view_mode='single')
        
    except Exception as e:
        logger.error(f"Erreur récupération analyse {analysis_id}: {e}")
        flash(f'Erreur lors du chargement de l\'analyse: {str(e)}', 'error')
        return redirect(url_for('resultats'))
    finally:
        return_db_connection(conn)


@app.route('/previsions')
def previsions():
    return render_template('previsions.html')

@app.route('/analyser', methods=["POST"])
def analyser():
    start_time = time.time()
    logger.info("Début d'analyse")
    
    try:
        mode = request.form.get('mode')
        mots_cles = request.form.get('keywords')
         
        user_id = request.form.get("user_id") or session.get("user_id")
        if not user_id:
            user_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        session["user_id"] = user_id

        site_url = request.form.get('site_url')
        annee = request.form.get('annee')
        
        if not mode or not mots_cles:
            flash("Les champs 'mode' et 'mots-clés' sont requis", 'error')
            return redirect(url_for('index'))
        
        if mode not in ['document', 'site']:
            flash("Le mode doit être 'document' ou 'site'", 'error')
            return redirect(url_for('index'))
        
        annee = int(annee) if annee and str(annee).isdigit() else None
        if annee and (annee < 1990 or annee > datetime.now().year):
            flash("Année invalide", 'error')
            return redirect(url_for('index'))
    
        logger.info(f"Paramètres - Mode: {mode}, Keywords: {mots_cles}, User: {user_id}")
    
        keywords_list = [k.strip() for k in mots_cles.split(',')] if isinstance(mots_cles, str) else mots_cles
        keywords_list = [k for k in keywords_list if k]
        
        if not keywords_list:
            flash("Au moins un mot-clé valide requis", 'error')
            return redirect(url_for('index'))
    
        analyse_result = None
        filename = None
        
        site_utilise = None
    
        if mode == 'document':
            document = request.files.get('document')
            if not document or document.filename == '':
                flash("Fichier document requis", 'error')
                return redirect(url_for('index'))
            
            if not is_allowed_file(document.filename):
                flash(f"Format de fichier non supporté. Formats autorisés: {', '.join(app.config['ALLOWED_EXTENSIONS'])}", 'error')
                return redirect(url_for('index'))
    
            filename = secure_filename(document.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            try:
                logger.info(f"Sauvegarde du fichier vers: {filepath}")
                document.save(filepath)
                
                if not os.path.exists(filepath):
                    raise FileNotFoundError(f"Le fichier n'a pas pu être sauvé: {filepath}")
                
                file_size = get_file_size(filepath)
                logger.info(f"Fichier sauvé avec succès: {filepath} ({file_size} octets)")
                
                if file_size > app.config['MAX_CONTENT_LENGTH']:
                    os.remove(filepath)
                    flash("Fichier trop volumineux", 'error')
                    return redirect(url_for('index'))
                
                texte = extraction_du_texte(filepath)
                if not texte:
                    flash("Impossible d'extraire le texte du document", 'error')
                    return redirect(url_for('index'))
                
                if len(texte.strip()) < 50:
                    flash("Document trop court ou vide", 'error')
                    return redirect(url_for('index'))
                
                sentences = division_en_phrases(texte)
                logger.info(f"{len(sentences)} phrases extraites")
                
                keywords_str = ','.join(keywords_list)
                analyse_result = recherche_mots_cles(sentences, keywords_str)
                
            except Exception as e:
                logger.error(f"Erreur traitement document: {e}")
                flash(f"Erreur lors du traitement du document: {str(e)}", 'error')
                return redirect(url_for('index'))
            finally:
                if os.path.exists(filepath):
                    try:
                        os.remove(filepath)
                        logger.info(f"Fichier temporaire supprimé: {filepath}")
                    except Exception as e:
                        logger.warning(f"Impossible de supprimer {filepath}: {e}")
    
        elif mode == 'site':
            
            selected_sites = request.form.get('selected_sites', '')
            custom_url = request.form.get('site_url', '')
            
            urls_to_analyze = []
            
            if selected_sites:
                selected_urls = [url.strip() for url in selected_sites.split(',') if url.strip()]
                urls_to_analyze.extend(selected_urls)
            
            if custom_url:
                if not custom_url.startswith(('http://', 'https://')):
                    custom_url = 'https://' + custom_url
                urls_to_analyze.append(custom_url)
            
            if not urls_to_analyze:
                flash("Veuillez sélectionner au moins un site ou entrer une URL", 'error')
                return redirect(url_for('index'))
            
            valid_urls = []
            for url in urls_to_analyze:
                try:
                    parsed = urlparse(url)
                    if not parsed.netloc:
                        raise ValueError("URL invalide")
                    valid_urls.append(url)
                except Exception as e:
                    logger.warning(f"URL invalide ignorée: {url}")
                    continue
            
            if not valid_urls:
                flash("Aucune URL valide trouvée", 'error')
                return redirect(url_for('index'))
            
            logger.info(f"Analyse de {len(valid_urls)} site(s): {valid_urls}")
            
            combined_results = defaultdict(list)
            analysis_errors = []
            
            for url in valid_urls:
                try:
                    logger.info(f"Analyse en cours pour: {url}")
                    site_result = analyse_site(url, keywords_list, annee)
                    
                    if isinstance(site_result, dict) and "error" not in site_result:
                        # Combiner les resultats de ce site avec les autres
                        for keyword, results_list in site_result.items():
                            combined_results[keyword].extend(results_list)
                        logger.info(f"Analyse réussie pour {url}: {len(site_result)} mots-clés trouvés")
                    else:
                        error_msg = site_result.get("error", "Erreur inconnue") if isinstance(site_result, dict) else "Erreur d'analyse"
                        analysis_errors.append(f"{url}: {error_msg}")
                        logger.warning(f"Erreur analyse {url}: {error_msg}")
                        
                except Exception as e:
                    error_msg = f"Erreur lors de l'analyse de {url}: {str(e)}"
                    analysis_errors.append(error_msg)
                    logger.error(error_msg)
                    continue
            
            if not combined_results:
                error_summary = "Aucun résultat trouvé sur les sites analysés."
                if analysis_errors:
                    error_summary += f" Erreurs rencontrées: {'; '.join(analysis_errors[:3])}"
                flash(error_summary, 'error')
                return redirect(url_for('index'))
            
            if analysis_errors:
                flash(f"Attention: {len(analysis_errors)} site(s) n'ont pu être analysés. Résultats basés sur {len(valid_urls) - len(analysis_errors)} site(s).", 'warning')
            
            analyse_result = dict(combined_results)
            
            site_utilise = '; '.join(valid_urls)
    
        if analyse_result:
            formatted_results = format_results_for_frontend(
                analyse_result, keywords_list, mode, filename
            )
            
            save_result = save_analysis_to_db(
                user_id, 
                mode, 
                keywords_list, 
                formatted_results,
                site_utilise,  
                filename
            )
            
            if save_result:
                logger.info(f"ANALYSE TERMINÉE - ID: {save_result['id']}")
                flash(f"Analyse terminée avec succès! {len(formatted_results)} résultats trouvés.", 'success')
                return redirect(url_for('view_analysis', analysis_id=save_result['id']))
            else:
                logger.error("ÉCHEC de sauvegarde")
                flash("Erreur lors de la sauvegarde", 'error')
                return redirect(url_for('index'))
        else:
            logger.warning("Aucun résultat trouvé")
            flash("Aucun résultat pertinent trouvé pour vos mots-clés", 'warning')
            return redirect(url_for('index'))
            
    except Exception as e:
        logger.error(f"Erreur majeure lors de l'analyse : {e}")
        flash(f"Erreur lors de l'analyse: {str(e)}", 'error')
        return redirect(url_for('index'))

@app.route('/statistiques')
def statistiques():
    conn = get_db_connection()
    if not conn:
        flash('Erreur de connexion à la base de données', 'error')
        return render_template('statistiques.html', stats={})
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_analyses,
                COUNT(DISTINCT user_id) as unique_users
            FROM analyses;
        """)
        general_stats = cursor.fetchone()
        
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN mode = 'document' THEN 1 ELSE 0 END) as document_analyses,
                SUM(CASE WHEN mode = 'site' THEN 1 ELSE 0 END) as site_analyses
            FROM analyses;
        """)
        mode_counts = cursor.fetchone()
        
        cursor.execute("""
            SELECT 
                DATE(created_at) as date,
                COUNT(*) as count
            FROM analyses 
            WHERE created_at >= datetime('now', '-7 days')
            GROUP BY DATE(created_at)
            ORDER BY date DESC;
        """)
        daily_stats = cursor.fetchall()
        
        cursor.execute("""
            SELECT 
                mode,
                COUNT(*) as count
            FROM analyses
            GROUP BY mode;
        """)
        mode_stats = cursor.fetchall()
        
        stats_data = {
            'general': {
                'total_analyses': general_stats['total_analyses'],
                'unique_users': general_stats['unique_users'],
                'document_analyses': mode_counts['document_analyses'] or 0,
                'site_analyses': mode_counts['site_analyses'] or 0
            },
            'daily_stats': [
                {
                    'date': stat['date'],
                    'count': stat['count']
                }
                for stat in daily_stats
            ],
            'mode_stats': [
                {
                    'mode': stat['mode'],
                    'count': stat['count']
                }
                for stat in mode_stats
            ]
        }
        
        return render_template('statistiques.html', stats=stats_data)
        
    except Exception as e:
        logger.error(f"Erreur statistiques: {e}")
        flash(f'Erreur lors du chargement des statistiques: {str(e)}', 'error')
        return render_template('statistiques.html', stats={})
    finally:
        return_db_connection(conn)

@app.route('/supprimer/<analysis_id>', methods=['POST'])
def supprimer_analyse(analysis_id):
    conn = get_db_connection()
    if not conn:
        flash('Erreur de connexion à la base de données', 'error')
        return redirect(url_for('resultats'))
    
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            flash('Analyse supprimée avec succès', 'success')
        else:
            flash('Analyse non trouvée', 'error')
        
    except Exception as e:
        logger.error(f"Erreur suppression analyse {analysis_id}: {e}")
        flash(f'Erreur lors de la suppression: {str(e)}', 'error')
        conn.rollback()
    finally:
        return_db_connection(conn)
    
    return redirect(url_for('resultats'))

@app.route('/nettoyer', methods=['POST'])
def nettoyer_analyses():
    days_to_keep = int(request.form.get('days', 30))
    if days_to_keep < 1 or days_to_keep > 365:
        flash('Le nombre de jours doit être entre 1 et 365', 'error')
        return redirect(url_for('statistiques'))
    
    conn = get_db_connection()
    if not conn:
        flash('Erreur de connexion à la base de données', 'error')
        return redirect(url_for('statistiques'))
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM analyses 
            WHERE created_at < datetime('now', '-' || ? || ' days');
        """, (days_to_keep,))
        
        deleted_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"{deleted_count} analyses supprimées")
        flash(f'{deleted_count} analyses supprimées (plus anciennes que {days_to_keep} jours)', 'success')
        
    except Exception as e:
        logger.error(f"Erreur nettoyage: {e}")
        conn.rollback()
        flash(f'Erreur lors du nettoyage: {str(e)}', 'error')
    finally:
        return_db_connection(conn)
    
    return redirect(url_for('statistiques'))

@app.route('/api/health')
def api_health():
    """Endpoint de santé pour vérifications"""
    start_time = time.time()
    
    health_status = {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "3.0-SQLite",
        "database": "unknown",
        "upload_folder": "unknown"
    }
    
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute('SELECT 1;')
            cursor.fetchone()
            health_status["database"] = "ok"
        else:
            health_status["database"] = "error"
    except Exception as e:
        health_status["database"] = f"error: {str(e)}"
    
    try:
        upload_path = app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_path):
            os.makedirs(upload_path, exist_ok=True)
        
        test_file = os.path.join(upload_path, 'health_test.tmp')
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        health_status["upload_folder"] = "ok"
    except Exception as e:
        health_status["upload_folder"] = f"error: {str(e)}"
    
    health_status["response_time"] = round((time.time() - start_time) * 1000, 2)
    
    status_code = 200 if health_status["database"] == "ok" else 503
    return jsonify(health_status), status_code

@app.route('/api/analysis/<analysis_id>')
def api_get_analysis(analysis_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Erreur de connexion'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, user_id, mode, mots_cles, results, site_url, filename, created_at
            FROM analyses 
            WHERE id = ?;
        """, (analysis_id,))
        
        result = cursor.fetchone()
        
        if not result:
            return jsonify({'error': 'Analyse non trouvée'}), 404
        
        mots_cles = json.loads(result['mots_cles']) if result['mots_cles'] else []
        results = json.loads(result['results']) if result['results'] else []
        
        return jsonify({
            'success': True,
            'data': {
                'id': result['id'],
                'mode': result['mode'],
                'keywords': mots_cles,
                'results': results,
                'source': result['site_url'] or result['filename'],
                'created_at': result['created_at'],
                'results_count': len(results)
            }
        })
        
    except Exception as e:
        return jsonify({'error': 'Erreur serveur'}), 500
    finally:
        return_db_connection(conn)

def initialize_app():
    logger.info("Initialisation de l'application avec SQLite")
    
    try:
        upload_path = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_path, exist_ok=True)
        
        test_file = os.path.join(upload_path, 'test_write.tmp')
        try:
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            logger.info(f"Dossier d'upload créé et accessible: {upload_path}")
        except Exception as e:
            logger.error(f"Problème de permissions sur le dossier d'upload: {e}")
            import tempfile
            app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp(prefix='flask_uploads_')
            logger.info(f"Utilisation du dossier temporaire: {app.config['UPLOAD_FOLDER']}")
            
    except Exception as e:
        logger.error(f"Impossible de créer le dossier d'upload: {e}")
        return False
    
    if not init_database():
        logger.warning("Échec d'initialisation de la base de données SQLite")
        return False
    
    logger.info("Application initialisée avec succès")
    return True

        
if __name__ == '__main__':
    if initialize_app():
        logger.info("Démarrage du serveur Flask avec SQLite")
        app.run(
            debug=True,  
            host='127.0.0.1',  
            port=5000,
            threaded=True
        )
    else:
        logger.error("Échec de l'initialisation, arrêt du serveur")
        exit(1)