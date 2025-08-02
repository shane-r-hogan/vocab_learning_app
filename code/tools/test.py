from abc import ABC, abstractmethod
import random
import json
from datetime import datetime
from pathlib import Path
from tools.vocab import get_vocab, get_weighted_random_word, get_random_words, update_word_score
from utils.llm import get_simpler_synonym, create_sentence_from_synonym, evaluate_answer

# Test session tracking
DATA_DIR = Path(__file__).parent.parent.parent / "data"
TEST_SESSIONS_PATH = DATA_DIR / "test_sessions.json"

def load_test_sessions():
    """Load test sessions from file."""
    try:
        with open(TEST_SESSIONS_PATH, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_test_session(session_data):
    """Save a test session to file."""
    try:
        print(f"DEBUG: Saving test session: {session_data}")
        sessions = load_test_sessions()
        sessions.append(session_data)
        with open(TEST_SESSIONS_PATH, "w") as f:
            json.dump(sessions, f, indent=2)
    except Exception as e:
        print(f"Error saving test session: {e}")


class BaseTest(ABC):
    def __init__(self, word, additional_words=None):
        self.word = word
        self.additional_words = additional_words

    @classmethod
    @abstractmethod
    def create(cls):
        """Create an instance of the test with the right data."""
        pass

    @abstractmethod
    def run(self):
        """Run the test (e.g., prompt user, etc.)."""
        pass

    def evaluate(self, question, user_answer, correct_answer):
        """Evaluate the user's answer."""
        is_correct, feedback = evaluate_answer(question, user_answer, correct_answer)
        if is_correct:
            print(f"Correct!")
        else:
            print(f"Incorrect. {feedback}")
        
        update_word_score(self.word, is_correct)
        return is_correct



class DefinitionFromWordTest(BaseTest):
    @classmethod
    def create(cls):
        word = get_weighted_random_word()
        return cls(word)

    def run(self):
        vocab = get_vocab()
        question = f"Define '{self.word}'?"
        user_answer = input(question)
        return self.evaluate(question, user_answer, correct_answer=vocab[self.word]['Definition'])



class WordFromDefinitionTest(BaseTest):
    @classmethod
    def create(cls):
        word = get_weighted_random_word()
        additional_words = get_random_words(words_to_exclude=[word], n_samples=4)
        return cls(word, additional_words)

    def run(self):
        vocab = get_vocab()
        question = f"Which word matches this definition?"
        question += f"\nDEFINITION: {vocab[self.word]['Definition']}"
        options = [self.word] + self.additional_words
        random.shuffle(options)
        question += f"\nOPTIONS: {options}"
        user_answer = input(question)
        return self.evaluate(question, user_answer, correct_answer=self.word)


class UseWordInSentenceTest(BaseTest):
    @classmethod
    def create(cls):
        word = get_weighted_random_word()
        return cls(word)

    def run(self):
        vocab = get_vocab()
        question = f"Use the word '{self.word}' in a sentence."
        user_answer = input(question)
        return self.evaluate(question, user_answer, correct_answer=vocab[self.word]['Definition'])


class SynonymInSentenceTest(BaseTest):
    @classmethod
    def create(cls):
        word = get_weighted_random_word()
        additional_words = get_random_words(words_to_exclude=[word], n_samples=4)
        return cls(word, additional_words)

    def run(self):
        # Placeholder: use the word itself as the "synonym"
        synonym = get_simpler_synonym(self.word)  # Replace with actual synonym lookup if available
        sentence = create_sentence_from_synonym(synonym=synonym, original_word=self.word)
        options = [self.word] + self.additional_words
        random.shuffle(options)
        question = f"Which word matches the highlighted word in this sentence?"
        question += f"\nSENTENCE: {sentence}"
        question += f"\nOPTIONS: {options}"
        user_answer = input(question)
        return self.evaluate(question, user_answer, correct_answer=self.word)


# Registry
TESTS = BaseTest.__subclasses__()

def run_random_test():
    test_type = random.choice(TESTS)
    # test_type = BaseTest.__subclasses__()[3]
    test = test_type.create()
    is_correct = test.run()
    return is_correct



def run_test(n_iterations=5):

    is_correct = 0
    for _ in range(n_iterations):
        is_correct += run_random_test()
    
    score = (is_correct / n_iterations) * 100
    
    # Simple session tracking
    session_data = {
        "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "score": score,
        "correct": is_correct,
        "total": n_iterations
    }
    save_test_session(session_data)
    
    return f"Score: {score}%"

