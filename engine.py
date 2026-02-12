import spacy
import re
from typing import Literal

# Load lightweight NLP model
nlp = spacy.load("en_core_web_sm")

ModalityType = Literal["voice_only", "visual_only", "voice_and_visual"]

class PolicyEngine:
    def __init__(self):
        self.SPEAKABLE_WORD_THRESHOLD = 25
        self.LIST_THRESHOLD = 5

    def classify(self, query: str) -> ModalityType:
        doc = nlp(query.lower().strip())

        numbers = [int(token.text) for token in doc if token.like_num and token.text.isdigit()]
        requested_count = numbers[0] if numbers else 0

        command_verbs = {"call", "set", "text", "dial", "remind", "play", "stop", "open"}
        explanation_keywords = {"why", "how", "explain", "detail", "describe", "difference", "history"}
        visual_keywords = {"compare", "list", "show", "chart", "table", "map", "photo", "vs", "specs"}

        has_visual_trigger = any(token.lemma_ in visual_keywords for token in doc)
        is_explanation_request = any(token.lemma_ in explanation_keywords for token in doc)
        is_system_command = doc[0].lemma_ in command_verbs

        if requested_count > self.LIST_THRESHOLD:
            return "visual_only"

        if has_visual_trigger or "vs" in query.lower():
            return "voice_and_visual"

        if is_explanation_request:
            return "voice_and_visual"

        if is_system_command:
            return "voice_only"

        if len(doc) > self.SPEAKABLE_WORD_THRESHOLD:
            return "voice_and_visual"

        return "voice_only"

if __name__ == "__main__":
    engine = PolicyEngine()
    print("Clasify: What is the boiling point of water?")
    print(engine.classify("What is the boiling point of water?"))
