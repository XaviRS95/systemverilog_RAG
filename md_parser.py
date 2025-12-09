import re
from typing import List, Dict, Any

def parse_markdown_sections(filepath: str) -> List[Dict[str, Any]]:
    """
    Parses a Markdown (.md) file to extract content from sections defined by '##'.

    Each section is returned as a dictionary containing its 'title' and its
    'content' (the text body, excluding any text inside triple backtick code blocks).

    Args:
        filepath (str): The path to the Markdown file.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, where each dict represents
                              a section { 'title': str, 'content': str }.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            markdown_text = f.read()
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        return []

    # 1. Split the text by the '##' header
    # re.split keeps the delimiter (##) in the result if we use capturing parentheses,
    # but since we want to treat '## Title' as the delimiter, we can just split and clean.
    # We use a non-capturing group (?:^|\n) to look for ## at the start of a line.
    sections_raw = re.split(r'(?:\n|^)## \s*', markdown_text)[1:]

    parsed_sections: List[Dict[str, Any]] = []

    for section_raw in sections_raw:
        # 2. Extract the title and the content
        # The first line is the title, the rest is the content
        parts = section_raw.split('\n', 1)

        # The title is the first line (stripped of leading/trailing whitespace)
        title = parts[0].strip()

        # The content is the rest of the string, or an empty string if there's no body
        content_body = parts[1] if len(parts) > 1 else ""

        # 3. Remove all content within triple backtick code blocks (```...```)
        # This regex matches everything non-greedily between ``` and ```
        # re.DOTALL allows '.' to match newline characters
        cleaned_content = re.sub(r'```.*?```', '', content_body, flags=re.DOTALL)

        # 4. Clean up extraneous leading/trailing whitespace and newlines from the content
        cleaned_content = cleaned_content.strip()

        if title: # Only include sections with a title
            parsed_sections.append({
                'title': title,
                'content': cleaned_content
            })

    return parsed_sections

FILEPATH = 'i2c/md_docs/programmers_guide.md'

lista = parse_markdown_sections(FILEPATH)

for element in lista:
    print(element)