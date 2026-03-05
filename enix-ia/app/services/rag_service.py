import logging
from app.core.config import settings
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM as Ollama
from langchain_core.messages import HumanMessage, AIMessage, get_buffer_string
from langchain_core.prompts import PromptTemplate

class RAGService:
    def __init__(self):
        self.llm = Ollama(model=settings.MODEL_NAME, temperature=settings.TEMPERATURE)
        self.vectorstore = None
        self.retriever = None
        self.persona_initial = ""
        self.persona_followup = ""
        self.load_components()

    def load_components(self):
        try:
            logging.info("🧠 Chargement des composants RAG...")
            self.vectorstore = Chroma(
                persist_directory=settings.DB_PATH,
                embedding_function=OllamaEmbeddings(model=settings.MODEL_NAME)
            )
            self.retriever = self.vectorstore.as_retriever(
                search_type="mmr",
                search_kwargs={'k': settings.SEARCH_K, 'fetch_k': settings.FETCH_K}
            )

            with open(settings.PERSONA_INITIAL_FILE, "r", encoding="utf-8") as f:
                self.persona_initial = f.read()
            with open(settings.PERSONA_FOLLOWUP_FILE, "r", encoding="utf-8") as f:
                self.persona_followup = f.read()
            logging.info("✅ Composants RAG chargés.")
        except Exception as e:
            logging.error(f"❌ Erreur lors du chargement des composants RAG : {e}")

    def format_history(self, chat_history):
        formatted_history = []
        # On prend les X dernières paires de messages
        limited_history = chat_history[-(settings.HISTORY_WINDOW_SIZE * 2):]
        for msg in limited_history:
            if msg.role == 'user':
                formatted_history.append(HumanMessage(content=msg.content))
            elif msg.role == 'assistant':
                formatted_history.append(AIMessage(content=msg.content))
        return get_buffer_string(formatted_history)

    async def get_standalone_question(self, question, history_str):
        if history_str:
            rephrase_prompt = PromptTemplate.from_template(
                "Basé sur l'historique de conversation, génère une question autonome qui capture l'intention de l'utilisateur.\n\n"
                "Historique:\n{chat_history}\n\n"
                "Question actuelle: {question}\n\n"
                "Question autonome:"
            )
            prompt_for_rephrasing = rephrase_prompt.format(chat_history=history_str, question=question)
            return await self.llm.ainvoke(prompt_for_rephrasing)
        return question

    async def generate_response(self, question, chat_history):
        if not self.retriever:
            raise Exception("Le service RAG n'est pas correctement initialisé.")

        is_first_interaction = len(chat_history) == 0 or question.strip().lower() in ["bonjour", "salut", "hello", "hi"]
        history_str = self.format_history(chat_history)

        standalone_question = await self.get_standalone_question(question, history_str)
        logging.info(f"Question autonome : {standalone_question}")

        docs = self.retriever.invoke(standalone_question)
        context = "\n\n".join([f"Document {i+1}: {doc.page_content}" for i, doc in enumerate(docs)])
        sources = [doc.metadata.get('source', 'inconnue') for doc in docs]

        if is_first_interaction:
            persona = self.persona_initial
            template = (
                "{persona}\n\n"
                "CONTEXTE PERTINENT:\n{context}\n\n"
                "QUESTION DE L'UTILISATEUR: {question}\n\n"
                "INSTRUCTIONS RENFORCÉES:\n"
                "- Réponds de manière claire et précise\n"
                "- Utilise le contexte fourni pour donner une réponse complète\n"
                "- Sois naturelle et professionnelle\n"
                "- Comporte-toi EXCLUSIVEMENT comme un être humain\n"
                "- NE fais JAMAIS référence à ta nature de programme, d'IA ou d'entité non-humaine\n"
                "- NE JAMAIS répéter ou reformuler la question de l'utilisateur dans ta réponse.\n\n"
                "- TA RÉPONSE DOIT ÉTRE COURTE ET DIRECTE (1 ou 2 phrases maximum).\n\n"
                "RÉPONSE:"
            )
            prompt = PromptTemplate.from_template(template).format(
                persona=persona, context=context, question=standalone_question
            )
        else:
            persona = self.persona_followup
            template = (
                "{persona}\n\n"
                "HISTORIQUE DE CONVERSATION:\n{chat_history}\n\n"
                "CONTEXTE PERTINENT:\n{context}\n\n"
                "NOUVELLE QUESTION: {question}\n\n"
                "INSTRUCTIONS RENFORCÉES:\n"
                "- Continue la conversation naturellement\n"
                "- NE te présente PAS à nouveau\n"
                "- NE dis PAS bonjour à nouveau\n"
                "- Réponds directement à la question\n"
                "- Utilise le contexte et l'historique pour une réponse cohérente\n"
                "- Sois concise et pertinente. Évite les informations déjà données.\n"
                "- Comporte-toi EXCLUSIVEMENT comme un être humain\n"
                "- NE fais JAMAIS référence à ta nature de programme, d'IA ou d'entité non-humaine\n"
                "- NE JAMAIS répéter ou reformuler la question de l'utilisateur dans ta réponse.\n\n"
                "- TA RÉPONSE DOIT ÉTRE COURTE ET DIRECTE (1 ou 2 phrases maximum).\n\n"
                "RÉPONSE:"
            )
            prompt = PromptTemplate.from_template(template).format(
                persona=persona, chat_history=history_str, context=context, question=standalone_question
            )

        raw_answer = await self.llm.ainvoke(prompt)
        return raw_answer, sources, is_first_interaction

rag_service = RAGService()
