# Fichier : app/cartographie.py

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque
import os
import time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
}
IGNORED_EXTENSIONS = [
    '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.zip', '.rar', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.mp4', '.avi', '.mov'
]

def domain_to_filename(domain):
    return domain.replace('.', '_').replace('/', '') + "_sitemap.txt"

def crawl_site(start_url, max_pages=200):
    visited = set()
    queue = deque([start_url])
    domain = urlparse(start_url).netloc
    
    os.makedirs('data', exist_ok=True)
    output_file = os.path.join('data', domain_to_filename(domain))

    with open(output_file, "w", encoding="utf-8") as f:
        print(f"\n🗺️  Cartographie de {start_url} en cours... (limite de {max_pages} pages). Les URLs seront enregistrées dans {output_file}\n")

        while queue and len(visited) < max_pages:
            url = queue.popleft()
            
            # AMÉLIORATION 1 : On marque l'URL comme visitée AVANT la requête.
            # Comme ça, même si elle échoue, on ne la réessaiera jamais.
            if url in visited:
                continue
            visited.add(url)

            try:
                if any(url.lower().endswith(ext) for ext in IGNORED_EXTENSIONS):
                    print(f"⏩ Fichier ignoré : {url}")
                    continue
                
                time.sleep(2) 

                # AMÉLIORATION 2 : On ajoute `allow_redirects=False` pour ne pas
                # se faire rediriger vers des sites externes comme Facebook.
                response = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=False)
                response.raise_for_status() 

                # Si on est ici, la page est valide et a été visitée avec succès.
                f.write(url + "\n")
                print(f"🔗 {url} (Total : {len(visited)}/{max_pages})")

                soup = BeautifulSoup(response.text, 'html.parser')
                
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    full_url = urljoin(url, href)
                    full_url = full_url.split('#')[0].strip() # Nettoyage supplémentaire
                    parsed_url = urlparse(full_url)

                    if parsed_url.netloc == domain:
                        normalized_url = parsed_url.scheme + "://" + parsed_url.netloc + parsed_url.path
                        if normalized_url and normalized_url not in visited:
                            # On ajoute seulement si on ne l'a pas déjà traité
                            if normalized_url not in queue:
                                queue.append(normalized_url)
            except requests.RequestException as e:
                # C'est normal d'avoir des erreurs, on les affiche et on continue.
                print(f"❌ Erreur réseau (normale) pour {url} : {e}")
            except Exception as e:
                print(f"❌ Erreur inattendue pour {url} : {e}")
        
        print(f"\n✅ Cartographie de {domain} terminée. {len(visited)} pages tentées, voir fichier pour les pages réussies.")

# --- Point d'entrée du script ---
if __name__ == "__main__":
    sites_a_explorer = [
        "https://academie-enix.org/"
    ]

    for site in sites_a_explorer:
        crawl_site(site, max_pages=200)