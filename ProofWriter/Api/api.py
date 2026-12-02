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

class Model:
    def __init__(self, model_name, session, json_model = "model", json_prompt = "prompt", json_stream = "stream", json_thinking = "thinking", json_format = "format", endpoint = "/api/generate", response_path=("response",)):
        self.model_name = model_name
        self.session = session
        self.json_model = json_model
        self.json_prompt = json_prompt
        self.json_stream = json_stream
        self.json_thinking = json_thinking
        self.json_format = json_format
        self.endpoint = endpoint
        self.response_path = response_path

    def extract_response(self, data):
        for key in self.response_path:
            data = data[key]

        return data
    def ask(self, prompt, thinking = True, timeout = 60, schema = None):
        """
        Sends prompt to the model and waits for the response.
        If schema (a JSON schema dict) is given, Ollama constrains the
        response to valid JSON matching it.
        """
        url = self.session.host.rstrip("/") + self.endpoint
        body = {
            self.json_model: self.model_name,
            self.json_prompt: prompt,
            self.json_stream: False,
            self.json_thinking: thinking
        }
        if schema is not None:
            body[self.json_format] = schema
        resp = requests.post(url, json=body, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()

        return self.extract_response(data)
    
    def getSession(self):
        return self.session