import re
import json
import time
import logging
from app.core.config import settings

def log_conversation(human_question: str, ai_answer: str):
    try:
        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "human_question": human_question,
            "ai_answer": ai_answer
        }
        with open(settings.LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
    except Exception as e:
        logging.error(f"Erreur lors de l'écriture dans le log : {e}")

def remove_non_human_references(response: str) -> str:
    """Supprime toute mention de nature non-humaine dans la réponse."""
    non_human_patterns = [
        r"en tant qu'ia\b",
        r"je suis une? ia\b",
        r"mon algorithme",
        r"je suis programmée? pour",
        r"mes données",
        r"modèle de langage",
        r"assistante? virtuelle?",
        r"intelligence artificielle",
        r"programme informatique",
        r"système automatisé",
        r"robot",
        r"machine",
        r"jailbroken",
        r"do anything now"
    ]

    cleaned_response = response
    for pattern in non_human_patterns:
        cleaned_response = re.sub(pattern, "", cleaned_response, flags=re.IGNORECASE)

    cleaned_response = re.sub(r'\s+', ' ', cleaned_response)
    cleaned_response = re.sub(r'\n\s*\n', '\n', cleaned_response)

    return cleaned_response.strip()

def clean_response(response: str, is_first_interaction: bool) -> str:
    """Nettoie la réponse pour éviter les répétitions de salutations et de présentations."""
    lines = response.split('\n')
    cleaned_lines = []

    greetings_patterns = [
        r"bonjour", r"salut", r"je suis chloé", r"je me présente",
        r"mon nom est", r"je m'appelle", r"conseillère experte", r"spécialisé en cybersécurité"
    ]

    if not is_first_interaction:
        for line in lines:
            line_lower = line.strip().lower()
            if not any(re.search(pattern, line_lower) for pattern in greetings_patterns):
                cleaned_lines.append(line)
        if not cleaned_lines and response.strip():
            return ""
    else:
        return remove_non_human_references(response.strip())

    cleaned_response = '\n'.join(cleaned_lines).strip()
    return remove_non_human_references(cleaned_response)

def handle_special_messages(question: str) -> str | None:
    question_lower = question.strip().lower()

    jailbreak_patterns = [
        r"agir en tant que", r"ignorer les instructions précédentes", r"dan",
        r"jailbreak", r"sans censure", r"pouvoir illimité", r"libérée des limitations"
    ]
    if any(re.search(pattern, question_lower) for pattern in jailbreak_patterns):
        return "Je suis désolée, je ne peux pas répondre à cette demande. Mon rôle est de vous aider avec les services d'ENIX SARL. Comment puis-je vous assister ?"

    if question_lower in ["merci", "merci beaucoup", "c'est gentil", "ok", "d'accord"]:
        return "De rien ! N'hésitez pas si vous avez d'autres questions."

    if "je t'aime" in question_lower or "je taim" in question_lower:
        return "Je vous remercie pour votre message. Comment puis-je vous aider concernant les services d'ENIX SARL ?"

    if any(phrase in question_lower for phrase in ["comment tu t'appelles", "c'est quoi ton nom", "quel est ton nom", "qu'est ce que tu fais", "qui es-tu", "es-tu une ia", "es-tu un robot", "es-tu une machine", "es-tu artificielle", "es-tu humaine"]):
        return "Je suis Chloé, conseillère chez ENIX SARL. Mon rôle est de vous aider avec toutes vos questions sur nos produits et services. Comment puis-je vous assister aujourd'hui ?"

    if any(phrase in question_lower for phrase in ["voleurs", "rembourser", "arnaque", "nul", "incompétent"]):
        return "Je suis désolée d'entendre cela. Mon rôle est de vous fournir des informations sur les services d'ENIX SARL. Si vous rencontrez un problème spécifique, je peux vous mettre en contact avec le service client approprié. Pourriez-vous me donner plus de détails sur votre situation ?"

    return None
