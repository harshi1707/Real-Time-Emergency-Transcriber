import torch
from transformers import pipeline

# Check for GPU availability and set device
device = 0 if torch.cuda.is_available() else -1

# Load the BART summarization model
summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=device)

def summarize_text(text):
    """
    Summarizes the given transcription text using BART model.

    Args:
        text (str): The transcription text to summarize.

    Returns:
        str: A concise summary of the text.
    """
    # Generate summary with optimized parameters for incident reports
    summary = summarizer(text, max_length=150, min_length=30, do_sample=False, num_beams=4, early_stopping=True)
    return summary[0]['summary_text']