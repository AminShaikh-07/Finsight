# app/rag/rag_pipeline.py

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Qdrant
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document

from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

from transformers import pipeline

from app.utils.file_loader import load_file
from app.rag.reranker import rerank_documents
from qdrant_client.http.models import Filter, FieldCondition, MatchValue


class RAGPipeline:

    def __init__(self):

        # =====================================================
        # 1️⃣ EMBEDDINGS
        # =====================================================
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # =====================================================
        # 2️⃣ LLM (FREE)
        # =====================================================
        self.llm = pipeline(
            "text2text-generation",
            model="google/flan-t5-base",
            max_length=512
        )

        # =====================================================
        # 3️⃣ TEXT SPLITTER
        # =====================================================
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150
        )

        # =====================================================
        # 4️⃣ QDRANT (FIXED)
        # =====================================================
        self.client = QdrantClient(path="qdrant_db")

        self.collection_name = "documents"

        # ✅ CREATE COLLECTION IF NOT EXISTS
        try:
            self.client.get_collection(self.collection_name)
        except:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=384,  # embedding size
                    distance=Distance.COSINE
                )
            )

        # ✅ CONNECT VECTORSTORE
        self.vectorstore = Qdrant(
            client=self.client,
            collection_name=self.collection_name,
            embeddings=self.embeddings
        )

    # =====================================================
    # DOCUMENT INGESTION
    # =====================================================
    def ingest_document(self, file_name, file_bytes, user_id, document_id):

        text = load_file(file_name, file_bytes)

        chunks = self.splitter.split_text(text)

        docs = [
            Document(
                page_content=chunk,
                metadata={
                    "user_id": str(user_id),
                    "document_id": str(document_id),  # ✅ NEW
                    "source": file_name
                }
                
            )
            for chunk in chunks
        ]

        self.vectorstore.add_documents(docs)

        return {
            "message": "Document indexed successfully",
            "chunks_created": len(docs)
        }

    # =====================================================
    # QUERY
    # =====================================================
    def query(self, question, user_id):

        docs = self.vectorstore.similarity_search(
            question,
            k=6
        )

        # ✅ FILTER USER DATA MANUALLY (SAFE)
        docs = [
            d for d in docs
            if d.metadata.get("user_id") == str(user_id)
        ]

        if not docs:
            return {
                "answer": "No relevant documents found.",
                "evaluation": {}
            }

        docs = rerank_documents(question, docs)

        context = "\n\n".join(
            [d.page_content for d in docs[:4]]
        )

        prompt = f"""
            Answer ONLY using the provided context.

            Context:
            {context}

            Question:
            {question}
            """

        response = self.llm(prompt)[0]["generated_text"]

        evaluation = self.evaluate_answer(
            question,
            response
        )

        return {
            "answer": response,
            "evaluation": evaluation
        }

    # =====================================================
    # EVALUATION
    # =====================================================
    def evaluate_answer(self, question, answer):

        eval_prompt = f"""
        Evaluate this answer.

        Question: {question}
        Answer: {answer}

        Score from 1-10 for:
        - relevance
        - conciseness
        - context awareness.

        Return JSON only.
        """
        result = self.llm(eval_prompt)[0]["generated_text"]
        return result
    
    # =====================================================
    # DELETE DOCUMENT FROM VECTOR DB
    # =====================================================
    def delete_document(self, document_id: int, user_id: int):
        try:
            # Qdrant delete using filter
                self.client.delete(
                collection_name=self.collection_name,
                points_selector={
                    "filter": Filter(
                        must=[
                            FieldCondition(
                                key="metadata.document_id",
                                match=MatchValue(value=str(document_id))
                            ),
                            FieldCondition(
                                key="metadata.user_id",
                                match=MatchValue(value=str(user_id))
                            )
                        ]
                    )
                }
            )
                return {"message": "Embeddings deleted successfully"}
        except Exception as e:
            return {"error": str(e)}

    # =====================================================
    # GET CONTEXT (CHUNKS)
    
    from qdrant_client.http.models import Filter, FieldCondition, MatchValue
    # =====================================================
    def get_document_context(self, document_id: int, user_id: int):
        try:
            results = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=Filter(
                    must=[
                        FieldCondition(
                            key="metadata.document_id",
                            match=MatchValue(value=str(document_id))
                        ),
                        FieldCondition(
                            key="metadata.user_id",
                            match=MatchValue(value=str(user_id))
                        )
                    ]
                ),
                limit=10
            )

            points = results[0]

            if not points:
                return {"context": "No data found"}

            context = "\n\n".join([
                p.payload["page_content"]
                for p in points
            ])

            return {"context": context}

        except Exception as e:
            return {"error": str(e)}
                
  