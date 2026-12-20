"""Text-only provider adapters. Credentials are read on the runner host."""
import json
import os
import re
import urllib.error
import urllib.request

OLLAMA_URL = 'http://127.0.0.1:11434'
# Provider ID, endpoint, environment key and suggested model.
PROVIDERS = {
    'openai': ('https://api.openai.com/v1', 'OPENAI_API_KEY', 'gpt-6.1-terra'),
    'claude': ('https://api.anthropic.com/v1', 'ANTHROPIC_API_KEY', 'claude-haiku-4-5'),
    'gemini': ('https://generativelanguage.googleapis.com/v1beta', 'GEMINI_API_KEY', 'gemini-3.6-flash'),
    'ollama': (OLLAMA_URL, None, 'qwen3.8:27b'),
}


def default_model(provider):
    return os.environ.get(provider.upper() + '_MODEL') or PROVIDERS[provider][2]


def catalog():
    return {p: {'model': default_model(p), 'key_variable': key,
                'configured': bool(key and os.environ.get(key))}
            for p, (_, key, _) in PROVIDERS.items()}


def validate(provider, tag):
    if not isinstance(provider, str) or provider not in PROVIDERS:
        raise ValueError('Choose a supported model provider.')
    if not isinstance(tag, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9./:_-]{0,149}', tag):
        raise ValueError('Select a valid model ID.')
    key = PROVIDERS[provider][1]
    if key and not os.environ.get(key):
        raise ValueError(f'Set {key} in the runner environment and restart the tester.')


def installed_models():
    try:
        with urllib.request.urlopen(OLLAMA_URL + '/api/tags', timeout=5) as response:
            payload = json.load(response)
    except OSError as error:
        raise ValueError('Cannot reach local Ollama. Start Ollama or select a cloud provider.') from error
    return sorted({m['name'] for m in payload.get('models', []) if m.get('name')})


def complete_json(provider, tag, system, prompt):
    validate(provider, tag)
    base, key_variable, _ = PROVIDERS[provider]
    key = os.environ.get(key_variable) if key_variable else None
    headers = {'Content-Type': 'application/json'}
    system += '\nReturn one JSON object only, without Markdown fences.'
    if provider == 'claude':
        url = base + '/messages'
        headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'})
        body = {'model': tag, 'system': system, 'max_tokens': 2048,
                'messages': [{'role':'user', 'content':prompt}]}
    elif provider == 'gemini':
        url = f'{base}/models/{tag}:generateContent'
        headers['x-goog-api-key'] = key
        body = {'systemInstruction': {'parts':[{'text':system}]},
                'contents':[{'role':'user','parts':[{'text':prompt}]}],
                'generationConfig': {'responseMimeType':'application/json','maxOutputTokens':4096}}
    elif provider == 'openai':
        url = base + '/responses'
        headers['Authorization'] = 'Bearer ' + key
        body = {'model':tag, 'instructions':system, 'input':prompt, 'store':False,
                'text':{'format':{'type':'json_object'}}, 'max_output_tokens':4096}
    else:
        url = base + '/api/chat'
        body = {'model':tag, 'stream':False, 'think':False, 'format':'json',
                'options':{'temperature':0, 'num_predict':1024},
                'messages':[{'role':'system','content':system},{'role':'user','content':prompt}]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            payload = json.load(response)
        if provider == 'openai':
            text = ''.join(part['text'] for item in payload.get('output', [])
                           for part in item.get('content', []) if part.get('type') == 'output_text')
        elif provider == 'claude':
            text = ''.join(part['text'] for part in payload['content'] if part.get('type') == 'text')
        elif provider == 'gemini':
            text = ''.join(part.get('text', '') for part in payload['candidates'][0]['content']['parts']
                           if not part.get('thought'))
        else:
            text = payload['message']['content']
        result = json.loads(text)
        if not isinstance(result, dict):
            raise ValueError('Expected a JSON object.')
        return result
    except urllib.error.HTTPError as error:
        hints = {400:'Check the model ID, key and request compatibility.', 401:'Check the API key.',
                 403:'Check API access and billing.', 404:'Check the model name and account access.',
                 429:'Check rate limits and available quota.'}
        raise ValueError(f'{provider} HTTP {error.code}. {hints.get(error.code, "Check provider availability.")}') from None
    except OSError:
        raise ValueError(f'Cannot reach {provider}. Check the connection and service.') from None
    except (ValueError, KeyError, IndexError, TypeError):
        raise ValueError(f'{provider} returned incomplete or invalid JSON for {tag}.') from None
