# import os
import json
import re
from google import genai
from google.genai import types
import markdown

GEMINI_MODEL = "gemini-2.0-flash"

def md2html(text: str) -> str:
    html_code = markdown.markdown(
        text,
        extensions=[
            "markdown.extensions.fenced_code",
            "markdown.extensions.tables",
            "markdown.extensions.footnotes",
        ],
    )

    print(html_code)
    return html_code


class PresentationAssistant:
    def __init__(self, system_prompt: str):
        self.system_prompt = system_prompt
        self.transcript = []
        self.transcript_id = 0
        
        self.slides = []

        self.client = genai.Client(api_key="AIzaSyD4WVU3cs1fA7oaHaJEgoxoY-oumf-7tFg")
        self.contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text="""Hi class!\n"""),
                ],
            ),
            types.Content(
                role="model",
                parts=[
                    types.Part.from_text(
                        text="""SLIDE 1
# 👋 Hi class!\n"""
                    ),
                ],
            ),
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text="""...\n"""),
                ],
            ),
            types.Content(
                role="model",
                parts=[
                    types.Part.from_text(
                        text="""SLIDE 1
# 👋 Hi class!\n"""
                    ),
                ],
            ),
        ]

        self.system_prompt = types.Part.from_text(text=system_prompt)

    def process_transcription(self, text: str):
        self.transcript.append(text)

        self.transcript_id += 1
        with open("transcript.json", "w", encoding="utf-8") as f:
            json.dump({"id": self.transcript_id, "text": text}, f)

        self.contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=text)])
        )

        config = types.GenerateContentConfig(
            response_mime_type="text/plain",
            system_instruction=[self.system_prompt],
        )

        response_text = ""
        for chunk in self.client.models.generate_content_stream(
            model=GEMINI_MODEL, contents=self.contents, config=config
        ):
            response_text += chunk.text

        self.contents.append(
            types.Content(
                role="model", parts=[types.Part.from_text(text=response_text)]
            )
        )

        self.update_website(response_text)

    def update_website(self, text=""):
        text = text.strip()
        text = re.sub(
            r"```mermaid\n(.*?)```",
            r'<div class="mermaid">\1</div>',
            text,
            flags=re.DOTALL,
        )
        # search for ```poll ...``` in the text and remove it and save it in a variable and print it
        poll_match = str(re.search(r"```poll\n(.*?)```", text, flags=re.DOTALL))
        if poll_match:
            text = str(re.sub(r"```poll\n(.*?)```", "", text, flags=re.DOTALL))
        
        # current_poll = poll_match.strip().splitlines()
        # if current_poll != self.current_poll:
        #     self.current_poll = current_poll
        #     # send a poll request
        # else:
        #     pass
        
        print(poll_match)

        with open("content.html", "w", encoding="utf-8") as f:
            tempHTML = md2html(text)
            f.write(tempHTML)
            
        # find the first number after SLIDE
        slide_match = int(re.search(r"SLIDE (\d+)", text).group(1)) if re.search(r"SLIDE (\d+)", text) else 0
        last_slide_number = 0
        # if there is a slide in slides find the last slides number
        if self.slides:
            last_slide_match = re.search(r"SLIDE (\d+)", self.slides[-1])
            last_slide_number = int(last_slide_match.group(1)) if last_slide_match else 0
        
        if slide_match <= last_slide_number:
            self.slides[-1] = text
        else:
            self.slides.append(text)

