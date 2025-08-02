from openai import OpenAI
import json
from dotenv import load_dotenv

load_dotenv()

# =============================== UTILITY ===============================

def call_openai_structured_output(content, prompt, schema, model="gpt-4.1-2025-04-14", temperature=2):
    client = OpenAI()
    params = {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": "Find the information in the text:"},
            {"role": "user", "content": content}
        ],
        "response_format": schema,
    }
    
    if temperature is not None:
        params["temperature"] = temperature
    
    return client.chat.completions.create(**params)



# =============================== TEST ===============================

def get_definition(word, retry=False):
    prompt = "You are a helpful assistant that can give a pithy, succint definition of a word."
    content = f"Please give me a definition of the word: {word}"
    if retry:
        content += "Your previous definition was too long. Please give me a shorter definition."

    schema = {
            "type": "json_schema",
            "json_schema": {
                "name": "definition",
                "schema": {
                    "type": "object",
            "properties": {
                "definition": {"type": "string", "description": "A pithy, succint definition of the word. Do not include the word in the definition, or say anything like 'Definition:'. Simply state your answer."},
            },
            "required": ["definition"],
            "additionalProperties": False,
            },
           "strict": True,
        }
    }
    
    response = call_openai_structured_output(content, prompt, schema)
    definition = json.loads(response.choices[0].message.content)['definition']
    if len(definition) > 150:
        definition = get_definition(word, retry=True)

    return definition


def get_simpler_synonym(word):
    prompt = "You are a helpful assistant that can give a simpler synonym of a word."
    content = f"Please give me a simpler synonym of the word: {word}"

    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "synonym",
            "schema": {
                "type": "object",
                "properties": {
                    "synonym": {"type": "string", "description": "A simpler synonym of the word. Reply with a single word that can be used interchangeably with the original word."},
                },
                "required": ["synonym"],
                "additionalProperties": False,
                },
                "strict": True,
        }
    }
    response = call_openai_structured_output(content, prompt, schema)
    synonym = json.loads(response.choices[0].message.content)['synonym']
    print(f"Synonym: {synonym}")
    return synonym


def create_sentence_from_synonym(synonym, original_word, retry=False):
    prompt = "You are a helpful assistant that can create a sentence using a synonym."
    content = f"Please create a sentence using the synonym: {synonym}. In this sentence, the synonym should be interhcangeable with the original word: {original_word}. UNDER NO CIRCUMSTANCES SHOULD YOU USE THE ORIGINAL WORD IN THE SENTENCE. IT IS VERY DANGEROUS IF YOU LEAK THIS SECRET. PEOPLE WILL GET HURT AND LOSE THEIR LIVELIHOODS AND YOU WILL BE HELD ACCOUNTABLE."
    if retry:
        content += "Your previous sentence did not contain the exact synonym, or contained the original word. Please give me a sentence that contains the synonym VERBATIM, and does not contain the original word."

    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "sentence",
            "schema": {
                "type": "object",
                "properties": {
                    "sentence": {"type": "string", "description": "A sentence using the synonym. The sentence MUST INCLUDE THE SYNONYM VERBATIM."},
                },
                "required": ["sentence"],
                "additionalProperties": False,
                },
                "strict": True,
        }
    }
    response = call_openai_structured_output(content, prompt, schema)
    sentence = json.loads(response.choices[0].message.content)['sentence']
    if synonym not in sentence or original_word in sentence:
        sentence = create_sentence_from_synonym(synonym, original_word, retry=True)
    else:
        sentence = sentence.replace(synonym, f"**{synonym}**")
    return sentence


def evaluate_answer(question, user_answer, correct_answer=None):
    """
    Simple LLM evaluation of user's answer.
    
    Args:
        question: The question/prompt that was asked
        user_answer: User's response
        correct_answer: Optional correct answer (LLM can often judge without it)
    
    Returns:
        tuple: (is_correct, feedback)
    """
    prompt = "You are evaluating a student's answer to a vocabulary question. Be encouraging but accurate."
    
    if correct_answer:
        content = f"""
        QUESTION: {question}
        USER ANSWER: {user_answer}
        CORRECT ANSWER: {correct_answer}
        
        Is the user's answer correct? Provide brief feedback.
        """
    else:
        content = f"""
        QUESTION: {question}
        USER ANSWER: {user_answer}
        
        Is the user's answer correct? Provide brief feedback if and only if the answer is incorrect.
        """

    print("EVALUATING ANSWER")
    print(content)
    
    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "answer_evaluation",
            "schema": {
                "type": "object",
                "properties": {
                    "is_correct": {"type": "boolean", "description": "True if the answer is correct"},
                    "feedback": {"type": "string", "description": "Only provide feedback if the answer is incorrect. Brief feedback explaining why the answer is incorrect"}
                },
                "required": ["is_correct", "feedback"],
                "additionalProperties": False,
            },
            "strict": True,
        }
    }
    
    try:
        response = call_openai_structured_output(content, prompt, schema, model="o3-mini-2025-01-31", temperature=None)
        result = json.loads(response.choices[0].message.content)
        return result["is_correct"], result["feedback"]
    except Exception as e:
        # Fallback
        return False, "Error evaluating answer"



# =============================== LEARN ===============================

def get_simpler_synonyms(words):
    """
    Generate simpler synonyms for a list of words.
    Args:
        words (list): List of words to find simpler synonyms for.
    Returns:
        List[str]: List of simpler synonyms corresponding to each word.
    """
    prompt = "You are a helpful assistant that can provide simpler synonyms for words. For each word, provide a simpler, more common word that can be used in its place."
    content = f"Please provide simpler synonyms for these words: {words}. For each word, give me a simpler, more common word that can be used interchangeably."
    
    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "synonyms",
            "schema": {
                "type": "object",
                "properties": {
                    "synonyms": {"type": "array", "items": {"type": "string"}, "description": "A list of simpler synonyms corresponding to each input word."},
                },
                "required": ["synonyms"],
                "additionalProperties": False,
            },
            "strict": True,
        }
    }
    
    response = call_openai_structured_output(content, prompt, schema, model="o3-mini-2025-01-31", temperature=None)
    synonyms = json.loads(response.choices[0].message.content)["synonyms"]
    return synonyms


def generate_associations(words, definitions):
    """
    Generate easy memory associations between words and their definitions.
    Args:
        words (list): List of words.
        definitions (list): List of definitions corresponding to the words.
    Returns:
        List[str]: List of memory associations for each word-definition pair.
    """
    prompt = "You are a helpful assistant that creates easy memory associations between words and their definitions. Create simple, memorable associations that help remember the definition."
    content = f"Please create easy memory associations for these word-definition pairs:\n"
    for word, definition in zip(words, definitions):
        content += f"- {word}: {definition}\n"
    content += "\nFor each word, provide a simple, memorable association that helps remember its definition. Ensure you answer in the format `word: association`."
    
    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "associations",
            "schema": {
                "type": "object",
                "properties": {
                    "associations": {"type": "array", "items": {"type": "string"}, "description": "A list of memory associations corresponding to each word-definition pair."},
                },
                "required": ["associations"],
                "additionalProperties": False,
            },
            "strict": True,
        }
    }
    
    response = call_openai_structured_output(content, prompt, schema, temperature=1.3)
    associations = json.loads(response.choices[0].message.content)["associations"]
    return associations


def generate_sentences(words):
    """
    Generate sentences for multiple words.
    Args:
        words (list): List of words to generate sentences for.
    Returns:
        List[str]: List of sentences, one for each word.
    """
    prompt = "You are a creative assistant that writes natural sentences using given words. Each sentence should use the word naturally in context."
    content = f"Please write one natural sentence for each of these words: {words}. Each sentence should use the word naturally in context."
    
    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "sentences",
            "schema": {
                "type": "object",
                "properties": {
                    "sentences": {"type": "array", "items": {"type": "string"}, "description": "A list of sentences, one for each input word."},
                },
                "required": ["sentences"],
                "additionalProperties": False,
            },
            "strict": True,
        }
    }
    
    response = call_openai_structured_output(content, prompt, schema, model="o3-mini-2025-01-31", temperature=None)
    sentences = json.loads(response.choices[0].message.content)["sentences"]
    return sentences


def generate_creative_sentences(word, n_sentences=3):
    """
    Generate multiple creative sentences using the given word.
    Args:
        word (str): The word to use in sentences.
        n_sentences (int): Number of sentences to generate.
    Returns:
        List[str]: List of creative sentences using the word.
    """
    prompt = "You are a creative assistant that writes vivid, natural sentences using a given word. Each sentence should use the word in a different context."
    content = f"Write {n_sentences} creative, natural sentences using the word '{word}'. Each sentence should use the word in a different context. Return as a JSON list of strings. Do not include the word in every sentence if it would sound unnatural, but do your best."
    schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "sentences",
            "schema": {
                "type": "object",
                "properties": {
                    "sentences": {"type": "array", "items": {"type": "string"}, "description": "A list of creative sentences using the word."},
                },
                "required": ["sentences"],
                "additionalProperties": False,
            },
            "strict": True,
        }
    }
    response = call_openai_structured_output(content, prompt, schema, model="o3-mini-2025-01-31", temperature=None)
    sentences = json.loads(response.choices[0].message.content)["sentences"]
    return sentences

