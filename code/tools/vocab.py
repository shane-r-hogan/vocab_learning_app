import json
from datetime import datetime
import random
import numpy as np
from utils.llm import get_definition
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data"
VOCAB_PATH = DATA_DIR / "vocab.json"

_vocab = None

def load_vocab(filename=VOCAB_PATH):
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {} 

def save_vocab(vocab, filename=VOCAB_PATH):
    with open(filename, "w") as f:
        json.dump(vocab, f, indent=2)

def get_vocab():
    """Get the singleton vocab instance, initializing if needed."""
    global _vocab
    if _vocab is None:
        _vocab = load_vocab()
    return _vocab

# ==================== Add, Delete, Edit ====================

def add_word(word, definition=None):
    vocab = get_vocab()
    word = word.lower()
    if word in vocab:
        print(f"{word} already exists.")
        return f"{word} already exists."

    if definition is None:
        definition = get_definition(word)

    vocab[word] = {
        "Date Added": datetime.now().strftime('%m-%d-%y'),
        "Definition": definition,
        "Test History": [],
        "Test Count": 0,
        "Correct Count": 0,
        "Last Tested": None
    }
    save_vocab(vocab)
    return f"Added {word} to your vocabulary."


def delete_word(word):
    vocab = get_vocab()
    word = word.lower()
    if word in vocab:
        del vocab[word]
        save_vocab(vocab)
        return f"Deleted {word} from your vocabulary."
    else:
        return f"Unable to delete {word}, it does not exist in your vocabulary."


def edit_definition(word, new_definition):
    vocab = get_vocab()
    word = word.lower()
    if word in vocab:
        vocab[word]["Definition"] = new_definition
        save_vocab(vocab)
        return f"Definition for '{word}' updated."
    else:
        return f"Unable to update definition for {word}, it does not exist in your vocabulary."


# ==================== Testing & Scoring ====================

def update_word_score(word, correct):
    vocab = get_vocab()
    word = word.lower()
    if word in vocab:
        current_date = datetime.now().strftime('%m-%d-%y')
        
        # Add to test history
        test_entry = {
            "date": current_date,
            "correct": correct
        }
        vocab[word]["Test History"].append(test_entry)
        
        vocab[word]["Test Count"] += 1
        if correct:
            vocab[word]["Correct Count"] += 1

        vocab[word]["Last Tested"] = current_date
        save_vocab(vocab)
    else:
        print(f"{word} not found in vocab.")


def reset_tests(word):
    vocab = get_vocab()
    word = word.lower()
    if word in vocab:
        vocab[word]["Test Count"] = 0
        vocab[word]["Correct Count"] = 0
        vocab[word]["Test History"] = []
        vocab[word]["Last Tested"] = None
        save_vocab(vocab)
        return f"Test counts for '{word}' reset."
    else:
        return f"{word} not found in vocab."


def get_weighted_random_word():
    vocab = get_vocab()
    """
    Get a random word from the vocab dict, weighted by the number of tests.
    Words with lower correct/test ratios are more likely to be picked.
    """
    if not vocab:
        raise ValueError("Vocab is empty.")

    words = list(vocab.keys())

    t = [vocab[w].get("Test Count", 0) for w in words]
    c = [vocab[w].get("Correct Count", 0) for w in words]
    # Calculate weights: prioritize words with more mistakes
    weights = [(ti - ci + 1) / (ti + 1) for ti, ci in zip(t, c)]
    # Avoid all-zero weights
    if all(w == 0 for w in weights):
        weights = [1 for _ in words]

    word = random.choices(words, weights=weights, k=1)[0]
    return word


def get_weighted_random_words(n_samples=1):
    vocab = get_vocab()
    """
    Get a random word from the vocab dict, weighted by the number of tests.
    Words with lower correct/test ratios are more likely to be picked.
    """
    if not vocab:
        raise ValueError("Vocab is empty.")

    words = list(vocab.keys())

    t = [vocab[w].get("Test Count", 0) for w in words]
    c = [vocab[w].get("Correct Count", 0) for w in words]
    # Calculate weights: prioritize words with more mistakes
    weights = [(ti - ci + 1) / (ti + 1) for ti, ci in zip(t, c)]
    # Avoid all-zero weights
    if all(w == 0 for w in weights):
        weights = [1 for _ in words]

    weights_array = np.array(weights)
    probabilities = weights_array / weights_array.sum()
    return np.random.choice(words, size=n_samples, replace=False, p=probabilities).tolist()



def get_random_words(words_to_exclude=None, n_samples=1):
    """
    Get random words from the vocab dict.
    """
    vocab = get_vocab()
    if not vocab:
        raise ValueError("Vocab is empty.")

    words = list(vocab.keys())
    if words_to_exclude:
        words = [w for w in words if w not in words_to_exclude]

    if n_samples > len(words):
        print(f"Cannot sample {n_samples} words; only {len(words)} available after exclusions. Returning {len(words)}")
        n_samples = len(words)

    return random.sample(words, k=n_samples)