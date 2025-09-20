from transformers import pipeline # Import the pipeline function from the transformers library

def translate(text, target_language='en'): # Define a function called translate that takes text and target_language as input
    """
    Translates the given text to the target language using the Helsinki-NLP model.
    """
    if target_language == 'en': # If the target language is English
        model_name = "Helsinki-NLP/opus-mt-fr-en" # Set the model name for French to English translation
    elif target_language == 'fr': # If the target language is French
        model_name = "Helsinki-NLP/opus-mt-en-fr" # Set the model name for English to French translation
    else: # If the target language is not supported
        raise ValueError("Unsupported target language") # Raise a ValueError exception

    translator = pipeline("translation", model=model_name) # Create a translation pipeline with the specified model
    translated_text = translator(text)[0]['translation_text'] # Translate the text using the pipeline
    return translated_text # Return the translated text

if __name__ == '__main__': # If the script is run as the main program
    text = "Hello, how are you?" # Set the text to be translated
    target_language = 'fr' # Set the target language to French
    translated_text = translate(text, target_language) # Translate the text
    print(f"Original text: {text}") # Print the original text
    print(f"Translated text ({target_language}): {translated_text}") # Print the translated text and the target language
