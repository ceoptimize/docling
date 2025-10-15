"""
Local LLM Document Analyzer using Ollama.

This module provides functionality to analyze documents (markdown) using local LLMs
via Ollama. No external API calls required.
"""

import json
import os
from pathlib import Path
from typing import Optional

import requests
from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    """Request model for document analysis."""

    model_name: str = Field(default="qwen2.5:14b", description="Ollama model to use")
    prompt: str = Field(..., description="Analysis prompt/task")
    document_content: str = Field(..., description="Document text to analyze")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, description="Max tokens in response")


class AnalysisResponse(BaseModel):
    """Response model for document analysis."""

    model: str
    response: str
    total_tokens: Optional[int] = None
    success: bool = True
    error_message: Optional[str] = None


class OllamaAnalyzer:
    """Analyzer for documents using local Ollama LLMs."""

    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama analyzer.

        Args:
            base_url: Base URL for Ollama API
        """
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"

    def check_connection(self) -> bool:
        """
        Check if Ollama is running and accessible.

        Returns:
            True if Ollama is accessible, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def analyze_document(self, request: AnalysisRequest) -> AnalysisResponse:
        """
        Analyze a document using Ollama.

        Args:
            request: Analysis request with model, prompt, and document

        Returns:
            Analysis response with results
        """
        if not self.check_connection():
            return AnalysisResponse(
                model=request.model_name,
                response="",
                success=False,
                error_message="Cannot connect to Ollama. Is it running?",
            )

        full_prompt = f"{request.prompt}\n\nDocument:\n{request.document_content}"

        payload = {
            "model": request.model_name,
            "prompt": full_prompt,
            "stream": False,
            "options": {"temperature": request.temperature},
        }

        if request.max_tokens:
            payload["options"]["num_predict"] = request.max_tokens

        try:
            response = requests.post(self.api_url, json=payload, timeout=300)
            response.raise_for_status()

            result = response.json()

            return AnalysisResponse(
                model=result.get("model", request.model_name),
                response=result.get("response", ""),
                total_tokens=result.get("total_duration"),
            )

        except requests.exceptions.RequestException as e:
            return AnalysisResponse(
                model=request.model_name,
                response="",
                success=False,
                error_message=f"Request failed: {str(e)}",
            )


def read_markdown_file(file_path: Path) -> str:
    """
    Read markdown file content.

    Args:
        file_path: Path to markdown file

    Returns:
        File content as string

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def save_analysis_result(output_path: Path, response: AnalysisResponse) -> None:
    """
    Save analysis result to file.

    Args:
        output_path: Path to save the result
        response: Analysis response to save
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    result_data = {
        "model": response.model,
        "success": response.success,
        "response": response.response,
        "error_message": response.error_message,
        "total_tokens": response.total_tokens,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result_data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # Configuration
    input_dir = Path("output")
    output_dir = Path("local_llm/results")
    input_file = input_dir / "converted_document.md"
  #  input_file = input_dir / "doc_section.md"

    # Summarization prompt
    summarization_prompt = """You are analyzing a document. Your task is to create a SUMMARY, not to edit or correct the document.

Create a comprehensive summary that includes:

1. DOCUMENT TYPE: What kind of document is this?

2. KEY PARTIES: Who are the main parties involved?

3. MAIN PURPOSE: What is the primary purpose/subject of this document?

4. CRITICAL DATES & AMOUNTS: List important dates, monetary amounts, and time periods

5. KEY TERMS & CONDITIONS: Summarize the most important terms, obligations, and conditions

6. NOTABLE CLAUSES: Highlight any unusual, important, or legally significant clauses

7. OBLIGATIONS & RESPONSIBILITIES: What are the main obligations for each party?

8. RISKS & PENALTIES: What are the consequences for non-compliance?

Write the summary in clear, concise prose. Do NOT reproduce the original document. Do NOT make corrections. Only SUMMARIZE the content."""

    print("=" * 80)
    print("Local LLM Document Analyzer")
    print("=" * 80)

    # Initialize analyzer
    analyzer = OllamaAnalyzer()

    # Check connection
    print("\nChecking Ollama connection...")
    if not analyzer.check_connection():
        print("❌ Error: Cannot connect to Ollama")
        print("Please ensure Ollama is running: ollama serve")
        exit(1)

    print("✅ Connected to Ollama")

    # Read document
    print(f"\nReading document: {input_file}")
    try:
        document_content = read_markdown_file(input_file)
        print(f"✅ Document loaded ({len(document_content)} characters)")
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        exit(1)

    # Create analysis request
    request = AnalysisRequest(
       # model_name="qwen2.5:14b",
        model_name="granite3.3:8b",
        prompt=summarization_prompt,
        document_content=document_content,
        temperature=0.7,
    )

    # Analyze
    print(f"\nAnalyzing with model: {request.model_name}")
    print("This may take a minute...")

    response = analyzer.analyze_document(request)

    # Handle results
    if not response.success:
        print(f"❌ Analysis failed: {response.error_message}")
        exit(1)

    print("\n" + "=" * 80)
    print("ANALYSIS RESULT")
    print("=" * 80)
    print(response.response)
    print("=" * 80)

    # Save results
    output_file = output_dir / "summary.json"
    save_analysis_result(output_file, response)
    print(f"\n✅ Results saved to: {output_file}")

    # Also save as text
    text_output = output_dir / "summary.txt"
    with open(text_output, "w", encoding="utf-8") as f:
        f.write(response.response)
    print(f"✅ Text summary saved to: {text_output}")
