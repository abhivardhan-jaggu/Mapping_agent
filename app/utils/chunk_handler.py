"""
Chunking utility for splitting large documents before sending them
to Groq, keeping each chunk within the model's token budget.
Uses LangChain's RecursiveCharacterTextSplitter with tiktoken counting.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_text(content: str, chunk_size: int = 4000, chunk_overlap: int = 400) -> list[str]:
    """
    Split *content* into token-aware chunks.

    Parameters
    ----------
    content      : the raw text to split.
    chunk_size   : approximate max tokens per chunk.
    chunk_overlap: token overlap between consecutive chunks so that
                   context is not lost at boundaries.

    Returns
    -------
    A list of text chunks.
    """
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        model_name="gpt-3.5-turbo",   # used only for token counting
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_text(content)
