import os
from typing import List, Optional

class ContextService:
    async def scan_local_context(self, directory: str, file_extensions: List[str] = [".py", ".js", ".md", ".txt"]) -> str:
        """
        Scans a directory for relevant files to extract context for prompt engineering.
        In a production RAG system, this would use embeddings. 
        For Phase 2, we extract a summary of file structures and snippets.
        """
        if not os.path.exists(directory):
            return "Directory not found."

        context_summary = []
        file_count = 0
        
        for root, dirs, files in os.walk(directory):
            if "venv" in root or ".git" in root or "__pycache__" in root:
                continue
            
            for file in files:
                if any(file.endswith(ext) for ext in file_extensions):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            # Read first 500 chars as a snippet
                            content = f.read(500)
                            context_summary.append(f"FILE: {file}\nCONTENT: {content}...")
                            file_count += 1
                    except Exception:
                        continue
                
                if file_count >= 5: # Limit for basic context
                    break
            if file_count >= 5:
                break

        return "\n\n".join(context_summary)

context_service = ContextService()
