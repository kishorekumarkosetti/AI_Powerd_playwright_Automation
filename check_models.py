from google import genai

from config.settings import settings

c = genai.Client(api_key=settings.gemini_api_key)
skip = ('image', 'tts', 'live', 'embedding', 'audio', 'veo', 'lyria')
names = [
    m.name.replace('models/', '')
    for m in c.models.list()
    if 'generateContent' in (m.supported_actions or [])
    and any(k in m.name for k in ('flash', 'hydrogen', 'gemma'))
    and not any(s in m.name for s in skip)
]
print('Candidates:', names)
for n in names:
    try:
        r = c.models.generate_content(model=n, contents='Reply with the word OK')
        print('WORKS :', n, '->', (r.text or '').strip()[:20])
    except Exception as e:
        print('FAILS :', n, '->', str(e)[:90])