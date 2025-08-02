from abc import ABC, abstractmethod
import random

from tools.vocab import get_weighted_random_word, get_weighted_random_words
from utils.llm import generate_creative_sentences, generate_associations, get_definition, get_simpler_synonyms, generate_sentences

class BaseLearn(ABC):
    def __init__(self, words=None, n_words=1):
        self.words = words
        self.n_words = n_words

    @classmethod
    @abstractmethod
    def create(cls):
        """Create an instance of the learn session with the right data."""
        pass

    @abstractmethod
    def run(self):
        """Run the learn session (e.g., present info, etc.)."""
        pass


class UseInSentencesLearn(BaseLearn):
    """
    Show a word and how it can be used in 3 different sentences.
    """
    def __init__(self, words, sentences, n_words=1):
        super().__init__(words=words, n_words=n_words)
        self.sentences = sentences

    @classmethod
    def create(cls, n_words=1):
        words = get_weighted_random_words(n_samples=n_words)
        sentences = generate_creative_sentences(words, n_sentences=3)
        return cls(words, sentences, n_words=n_words)

    def run(self):
        word = self.words[0]
        output = [f"Here are some sentences that use `{word}`:"]
        for i, sentence in enumerate(self.sentences, 1):
            output.append(f"  {i}. {sentence}")
        output.append("\nTake a moment to study these examples!")
        return "\n".join(output)


class AssociationForMemoryLearn(BaseLearn):
    """
    Show 4 words with easy ways to associate each with its definition.
    """
    def __init__(self, words, associations, n_words=4):
        super().__init__(words=words, n_words=n_words)
        self.associations = associations

    @classmethod
    def create(cls, n_words=4):
        words = get_weighted_random_words(n_samples=n_words)
        definitions = [get_definition(word) for word in words]
        associations = generate_associations(words, definitions)
        return cls(words, associations, n_words=n_words)

    def run(self):
        output = [f"Here are some words and easy ways to associate them with their definitions:"]
        for i, (word, association) in enumerate(zip(self.words, self.associations), 1):
            output.append(f"{i}. {association}")
        output.append("\nTake a moment to study these associations!")
        return "\n".join(output)
        


class SimplerSynonymsLearn(BaseLearn):
    """
    Show 10 words and easier versions they can replace.
    """
    def __init__(self, words, synonyms, n_words=10):
        super().__init__(words=words, n_words=n_words)
        self.synonyms = synonyms

    @classmethod
    def create(cls, n_words=10):
        words = get_weighted_random_words(n_samples=n_words)
        synonyms = get_simpler_synonyms(words)
        return cls(words, synonyms, n_words=n_words)

    def run(self):
        output = [f"Here are some words and their simpler synonyms:"]
        for i, (word, synonym) in enumerate(zip(self.words, self.synonyms), 1):
            output.append(f"  {i}. {word}: {synonym}")
        output.append("\nTake a moment to study these synonyms!")
        return "\n".join(output)


class ContextDefinitionLearn(BaseLearn):
    """
    Show 5 words used in a sentence, with the definition provided underneath.
    """

    def __init__(self, words, sentences, definitions, n_words=5):
        super().__init__(words=words, n_words=n_words)
        self.sentences = sentences
        self.definitions = definitions

    @classmethod
    def create(cls, n_words=5):
        words = get_weighted_random_words(n_samples=n_words)
        sentences = generate_sentences(words)
        definitions = [get_definition(word) for word in words]
        return cls(words, sentences, definitions, n_words=n_words)

    def run(self):
        output = [f"Here are some words used in a sentence, with the definition provided underneath:"]
        for i, (word, sentence, definition) in enumerate(zip(self.words, self.sentences, self.definitions), 1):
            output.append(f"  {i}. {word}: {sentence} - {definition}")
        output.append("\nTake a moment to study these words!")
        return "\n".join(output)


# Registry
LEARNS = BaseLearn.__subclasses__()

def run_random_learn(n_words=None):
    learn_type = random.choice(LEARNS)
    if n_words is None:
        learn = learn_type.create()
    else:
        learn = learn_type.create(n_words=n_words)

    return learn.run()



# def run_learn(n_iterations=5):
#     for _ in range(n_iterations):
#         run_random_learn()


# if __name__ == "__main__":
#     run_learn(n_iterations=5)