# tests/test_pipeline.py

import requests
import time

BASE_URL = 'http://127.0.0.1:8000'

def test_query(question, stream=False, history=None):
    history = history or []
    endpoint = '/stream_query' if stream else '/query'
    url = BASE_URL + endpoint
    payload = {'question': question, 'chat_history': history}
    start = time.time()

    if stream:
        resp = requests.post(url, json=payload, stream=True)
        if resp.status_code != 200:
            return f"ERREUR {resp.status_code}", time.time()-start, history
        text = ''
        for chunk in resp.iter_content(chunk_size=None):
            text += chunk.decode(errors='ignore')
        return text, time.time()-start, history
    else:
        resp = requests.post(url, json=payload)
        if resp.status_code != 200:
            return f"ERREUR {resp.status_code}", time.time()-start, history
        data = resp.json()
        answer = data.get('answer', f"Réponse manquante (code {resp.status_code})")
        return answer, time.time()-start, data.get('chat_history', history)

if __name__ == '__main__':
    tests = [
        ("Quelle est la fonctionnalité de l'ampoule B5?", False),
        ("Et pourquoi devrais-je l'acheter?", False),
        ("Peux-tu relancer en style commercial?", True)
    ]
    history = []
    for question, stream in tests:
        answer, elapsed, history = test_query(question, stream, history)
        mode = 'STREAM' if stream else 'SYNC'
        print(f"[{mode}] Q: {question}")
        print(f"Réponse: {answer}")
        print(f"Temps: {elapsed:.2f}s\n")
