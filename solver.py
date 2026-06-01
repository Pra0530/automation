import os
import re
import json

def _get_cffi():
    from curl_cffi import requests as cffi_requests
    return cffi_requests

class LeetCodeSolver:
    def __init__(self):
        import config
        self.api_key = config.GEMINI_API_KEY
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    def _call_gemini(self, system_instruction: str, prompt: str) -> str:
        import time
        models_to_try = [self.model_name, "gemini-2.0-flash", "gemini-1.5-flash-latest"]
        payload = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1}
        }
        for model in models_to_try:
            url = f"{self.base_url}/{model}:generateContent?key={self.api_key}"
            for attempt in range(5):
                try:
                    res = _get_cffi().post(
                        url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        impersonate="chrome110",
                        timeout=120
                    )
                    if res.status_code == 200:
                        result = res.json()
                        return result["candidates"][0]["content"]["parts"][0]["text"]
                    elif res.status_code == 503:
                        print(f"Gemini overloaded (model={model}, attempt {attempt+1}/5). Retrying in 20s...")
                        time.sleep(20)
                    else:
                        print(f"Gemini error {res.status_code} on {model}, trying next model...")
                        break
                except Exception as e:
                    print(f"Gemini timeout/error on {model} attempt {attempt+1}/5: {e}. Retrying in 20s...")
                    time.sleep(20)
        raise Exception("All Gemini models failed or overloaded. Try again later.")

    def _extract_python_code(self, response_text: str) -> str:
        if not response_text:
            return ""
        pattern = r"```(?:python|py)?\n(.*?)\n```"
        match = re.search(pattern, response_text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        if "class Solution" in response_text:
            idx = response_text.find("class Solution")
            return response_text[idx:].strip()
        return response_text.strip()

    def generate_solution_from_community(self, problem_title, code_template, community_markdown):
        system_instruction = (
            "You are an expert code extractor. "
            "Extract the optimal Python3 solution from the community markdown post and format it to fit the provided code template. "
            "STRICT RULES:\n"
            "1. NO comments, NO explanations.\n"
            "2. Include necessary imports at the top if used.\n"
            "3. Follow the provided code template exactly.\n"
            "4. Return ONLY the raw Python3 code inside a single markdown code block.\n"
        )
        prompt = f"Problem: {problem_title}\n\nTemplate:\n```python\n{code_template}\n```\n\nCommunity Markdown Post:\n{community_markdown}\n\nExtract the optimal Python3 solution."
        response = self._call_gemini(system_instruction, prompt)
        return self._extract_python_code(response)

    def generate_solution(self, problem_title, problem_description, code_template, error_feedback=None):
        system_instruction = (
            "You are an expert competitive programmer. "
            "Write a CORRECT and OPTIMALLY EFFICIENT Python3 solution for the given LeetCode problem. "
            "STRICT RULES:\n"
            "1. NO comments, NO docstrings, NO explanations inside the code.\n"
            "2. Use the BEST possible time and space complexity.\n"
            "3. Include necessary imports (from typing import List, Optional; from collections import defaultdict, deque, Counter; import heapq, bisect).\n"
            "4. Follow the provided code template exactly.\n"
            "5. Return ONLY the raw Python3 code inside a single markdown code block.\n"
        )
        prompt = f"Problem Title: {problem_title}\n\nProblem Description:\n{problem_description}\n\nCode Template:\n```python\n{code_template}\n```\n\nWrite the optimal Python3 solution."
        if error_feedback:
            prompt += f"\n\nCRITICAL: Your previous submission FAILED.\nError:\n{error_feedback}\n\nProduce a CORRECTED solution."
        response = self._call_gemini(system_instruction, prompt)
        return self._extract_python_code(response)
