import re
import os
import uuid
from typing import Literal
from openai import OpenAI
from dotenv import load_dotenv
from models import LLMStructuredResponse
from redis_client import save_query
from engine import PolicyEngine

ModalityType = Literal["voice_only", "visual_only", "voice_and_visual"]

class Llm_Classifier():
    def __init__(self, data):
        load_dotenv()
        self.engine = PolicyEngine()
        self.question = getattr(data, "question")
        print("Loaded question:", self.question)
        self.client = OpenAI(api_key=os.getenv("API_KEY"))
        print("OpenAI client initialized")
        self.session_id =  str(uuid.uuid4())

    async def llm_call(self):
        attempts = 0
        max_attempts = 2
        modality = self.engine.classify(self.question)
        print("Saving the session in to the redis...")
        await save_query(self.session_id, self.question)
        prompts = [
            f"Generate a structured response for: {self.question}. Modality: {modality}",
            f"CRITICAL: Previous response failed validation. You MUST return valid JSON matching the schema exactly. Query: {self.question}"
        ]

        while attempts < max_attempts:
            try:

                response = self.client.beta.chat.completions.parse(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompts[attempts]}],
                    response_format=LLMStructuredResponse,
                )

                structured_data = response.choices[0].message.parsed

                if modality == "voice_only" and structured_data.items and len(structured_data.items) > 5:
                    structured_data.modality = "visual_only"

                return structured_data

            except Exception as e:
                attempts += 1
                print(f"Attempt {attempts} failed: {e}")
                if attempts == max_attempts:

                    return LLMStructuredResponse(
                        modality=modality,
                        short_answer="I encountered a technical error, but I'm here to help.",
                        detailed_answer="The system failed to validate the structured response twice.",
                        items=None
                    )
