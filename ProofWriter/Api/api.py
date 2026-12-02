#!/usr/bin/env python3
import subprocess
import json
import requests

import logging

def createModel(model_name, session, **kwargs):
    """
    Create model associated with a session.
    """
    return Model(model_name, session, **kwargs)

class Session:
    def __init__(self, host="http://127.0.0.1:11434", models_endpoint="/api/tags", models_path=("models",), model_name_key="name", headers=None):
        self.host = host
        self.models_endpoint = models_endpoint
        self.models_path = models_path
        self.model_name_key = model_name_key
        self.headers = headers or {}

    def list_models(self):
        """
        Prints the available model names.
        """
        url = self.host.rstrip("/") + self.models_endpoint

        resp = requests.get(
            url,
            headers=self.headers,
            timeout=10
        )

        resp.raise_for_status()
        data = resp.json()

        for key in self.models_path:
            data = data[key]

        return [m[self.model_name_key] for m in data]

def render_template(template, values, root=True):
    if isinstance(template, dict):
        result = {}

        for key, value in template.items():
            rendered = render_template(value, values, root=False)

            if rendered is None:
                if root:
                    continue

                return None

            result[key] = rendered

        return result

    if isinstance(template, list):
        result = []

        for item in template:
            rendered = render_template(item, values, root=False)

            if rendered is None:
                return None

            result.append(rendered)

        return result

    if isinstance(template, str) and template.startswith("$"):
        return values.get(template)

    return template
class Model:
    def __init__(self, model_name, session, request_template = None, endpoint = "/api/generate", response_path=("response",)):
        self.model_name = model_name
        self.session = session
        self.endpoint = endpoint
        self.response_path = response_path

        if request_template is None:
            request_template = {
                "model": "$model",
                "prompt": "$prompt",
                "stream": False,
                "think": "$thinking",
                "format": "$schema"
            }

        self.request_template = request_template

    def extract_response(self, data):
        for key in self.response_path:
            data = data[key]

        return data
    def build_body(self, prompt, thinking, schema):
        values = {
            "$model": self.model_name,
            "$prompt": prompt,
            "$thinking": thinking,
        }

        if schema is not None:
            values["$schema"] = schema

        return render_template(self.request_template, values)
    def ask(self, prompt, thinking = True, timeout = 60, schema = None):
        """
        Sends prompt to the model and waits for the response.
        If schema (a JSON schema dict) is given, Ollama constrains the
        response to valid JSON matching it.
        """
        url = self.session.host.rstrip("/") + self.endpoint
        body = self.build_body(prompt, thinking, schema)
        resp = requests.post(url, json=body, headers=self.session.headers, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()

        return self.extract_response(data)
    
    def getSession(self):
        return self.session