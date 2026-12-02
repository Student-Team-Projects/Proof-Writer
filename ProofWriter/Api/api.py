#!/usr/bin/env python3
import subprocess
import json
import requests

import logging

def createModel(model_name, session):
    """
    Create model associated with a session.
    """
    return Model(model_name, session)

class Session:
    def __init__(self, host = "http://127.0.0.1:11434"):
        self.host = host
    
    def list_models(self):
        """
        Prints the available model names.
        """
        url = self.host.rstrip("/") + "/api/tags"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return [m.get("name") for m in data.get("models", []) if "name" in m]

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
    def __init__(self, model_name, session, request_template = {"model": "gemma", "prompt": "Hello", "stream": False, "thinking": "$thinking$", "format": "$schema"}, endpoint = "/api/generate", response_path=("response",)):
        self.model_name = model_name
        self.session = session
        self.request_template = request_template
        self.endpoint = endpoint
        self.response_path = response_path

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
        resp = requests.post(url, json=body, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()

        return self.extract_response(data)
    
    def getSession(self):
        return self.session