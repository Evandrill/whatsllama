# Fichier : app/extraction.py (Version 2 - avec nettoyage)

import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time

# --- Configuration ---
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
}
SITEMAP_FILES = [
    'data/academie-enix_org_sitemap.txt'
]
OUTPUT_DIR = 'data/contenu_brut'
IGNORED_EXTENSIONS = ['.webp', '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.zip', '.rar', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.mp4', '.avi', '.mov']

# AJOUT : Liste noire des chemins d'URL à ignorer complètement
URL_BLACKLIST = [
    '/web/login',
    '/web/reset_password',
    '/website/social/',
    '/product-category/',
    '/product-tag/',
    '/jobs/apply/'
]

# --- Fonctions Utilitaires ---

def url_to_filename(url):
    parsed_url = urlparse(url)
    domain = parsed_url.netloc.replace('.', '_')
    path = parsed_url.path.strip('/').replace('/', '_').replace('-', '_')
    if not path:
        path = 'index'
    filename = f"{domain}_{path}.txt"
    return filename

def extract_main_content(soup):
    """
    MODIFICATION : Stratégie d'extraction améliorée.
    On retire d'abord les éléments de "bruit" (header, footer, nav, etc.)
    avant de chercher le contenu principal.
    """
    # Étape 1 : Retirer les éléments de navigation et de script
    for element in soup(['header', 'footer', 'nav', 'aside', 'script', 'style', 'form']):
        element.decompose()

    # Étape 2 : Chercher les balises de contenu principales
    if soup.find('article'):
        main_content = soup.find('article')
    elif soup.find('main'):
        main_content = soup.find('main')
    elif soup.find('div', class_='product-summary'):
        main_content = soup.find('div', class_='product-summary')
    elif soup.find('div', class_='post-content'): # Souvent utilisé pour les blogs
        main_content = soup.find('div', class_='post-content')
    else:
        # Fallback sur le body, qui est maintenant beaucoup plus propre
        main_content = soup.body

    if main_content:
        return main_content.get_text(separator='\n', strip=True) # On utilise \n comme séparateur pour mieux nettoyer après
    return ""

def clean_text(text):
    """
    AJOUT : Nettoyage final du texte.
    - Retire les lignes trop courtes (souvent des restes de menu)
    - Retire les espaces et sauts de ligne excessifs
    """
    lines = []
    for line in text.split('\n'):
        # On ne garde que les lignes qui ont au moins quelques mots
        if len(line.split()) > 3:
            lines.append(line.strip())

    # Reconstituer le texte avec des sauts de ligne simples
    cleaned_text = '\n'.join(lines)
    # Remplacer les espaces multiples par un seul
    cleaned_text = re.sub(r'[ \t]+', ' ', cleaned_text)
    return cleaned_text

# --- Script Principal ---

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("🚀 Démarrage de l'extraction de contenu (version épurée)...\n")

    for sitemap_file in SITEMAP_FILES:
        if not os.path.exists(sitemap_file):
            print(f"⚠️ Fichier sitemap non trouvé : {sitemap_file}.")
            continue

        print(f"\n📂 Traitement du fichier : {sitemap_file}")
        with open(sitemap_file, 'r', encoding='utf-8') as f:
            urls = f.readlines()

            for i, url in enumerate(urls):
                url = url.strip()
                if not url:
                    continue
                
                # AJOUT : Vérification du blacklist et des extensions
                if any(url.lower().endswith(ext) for ext in IGNORED_EXTENSIONS) or any(bl in url for bl in URL_BLACKLIST):
                    print(f"  - ({i+1}/{len(urls)}) ⏩ URL ignorée (blacklist/extension) : {url}")
                    continue

                print(f"  - ({i+1}/{len(urls)}) Traitement de : {url}")
                try:
                    time.sleep(1) #temps entre chaque requetes
                    response = requests.get(url, headers=HEADERS, timeout=20)
                    response.raise_for_status()

                    soup = BeautifulSoup(response.text, 'html.parser')
                    raw_content = extract_main_content(soup)
                    clean_content = clean_text(raw_content) # On applique le nettoyage

                    if not clean_content:
                        print("    -> ⚠️ Contenu pertinent non trouvé après nettoyage. Fichier non créé.")
                        continue

                    filename = url_to_filename(url)
                    filepath = os.path.join(OUTPUT_DIR, filename)
                    with open(filepath, 'w', encoding='utf-8') as outfile:
                        outfile.write(clean_content)
                    print(f"    -> ✅ Contenu propre sauvegardé dans {filepath}")

                except requests.RequestException as e:
                    print(f"    -> ❌ Erreur réseau : {e}")
                except Exception as e:
                    print(f"    -> ❌ Erreur inattendue : {e}")

    print("\n\n🎉 Extraction épurée terminée !.")

if __name__ == "__main__":
    main()