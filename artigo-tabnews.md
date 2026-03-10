# Como validar CPF na Receita Federal via API em Python (com Serpro Datavalid)

Se você está construindo uma fintech, bet, marketplace ou qualquer aplicação que precisa verificar identidade no Brasil, em algum momento vai precisar validar CPF na fonte oficial: a Receita Federal.

Neste artigo vou mostrar como fazer isso via API, usando Python, com dados reais do Serpro Datavalid V4.

## O problema

Você precisa saber se um CPF é válido, se está regular, e se a pessoa realmente é quem diz ser. As opções no mercado são:

1. **Consulta manual** no site da Receita — não escala, tem captcha
2. **Web scraping** — ilegal (Art. 154-A do Código Penal), instável, pode te dar processo
3. **APIs de terceiros** (idwall, Serasa, BigDataCorp) — caras, contratos mínimos de R$ 5k/mês
4. **Serpro Datavalid** — API oficial do governo, paga por uso, sem contrato mínimo

A opção 4 é a que vou mostrar.

## O que é o Serpro Datavalid?

O Serpro é a empresa de TI do governo federal. A Datavalid é a API deles que permite validar dados de pessoas físicas (CPF, nome, data de nascimento, CNH, biometria facial) contra as bases oficiais da Receita Federal e do SENATRAN.

Acurácia de 99,9% na validação facial. Dados sempre atualizados. É a mesma fonte que a idwall e BigDataCorp usam por baixo.

**Custo:** ~R$ 0,30 por validação básica de CPF. Biometria facial é gratuita (apenas CPF + foto).

## Passo 1: Credenciamento no Serpro

Antes de tudo, você precisa de acesso à API:

1. Tenha um CNPJ ativo
2. Acesse [serpro.gov.br](https://serpro.gov.br) e contrate o Datavalid V4
3. Acesse a Área do Cliente e gere suas credenciais (consumer_key + consumer_secret)

O processo de aprovação leva 1-15 dias úteis.

## Passo 2: Autenticação OAuth2

A Datavalid usa OAuth2. Você troca suas credenciais por um token temporário (1 hora de validade):

```python
import httpx
import base64

CONSUMER_KEY = "sua_consumer_key"
CONSUMER_SECRET = "seu_consumer_secret"
TOKEN_URL = "https://gateway.apiserpro.serpro.gov.br/token"

credentials = f"{CONSUMER_KEY}:{CONSUMER_SECRET}"
encoded = base64.b64encode(credentials.encode()).decode()

response = httpx.post(
    TOKEN_URL,
    headers={
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/x-www-form-urlencoded",
    },
    data={"grant_type": "client_credentials"},
)

token = response.json()["access_token"]
print(f"Token obtido: {token[:20]}...")
```

## Passo 3: Validar CPF

Com o token em mãos, chame o endpoint `pf-basica`:

```python
DATAVALID_URL = "https://gateway.apiserpro.serpro.gov.br/datavalid/v4"

response = httpx.post(
    f"{DATAVALID_URL}/pf-basica",
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    },
    json={
        "cpf": "01142944700",
        "validacao": {
            "situacao_cpf": "regular"
        }
    }
)

result = response.json()
print(result)
```

**Resposta:**

```json
{
    "rfb_existe": true,
    "cnh_existe": true,
    "rfb": {
        "situacao_cpf": true
    },
    "cnh": {
        "endereco": {}
    }
}
```

O campo `situacao_cpf: true` confirma que o CPF está regular na Receita Federal. O `cnh_existe: true` indica que a pessoa tem CNH registrada.

## Passo 4: Validar nome e data de nascimento

A Datavalid não retorna dados — ela **compara**. Você envia o que quer validar e ela diz se confere:

```python
response = httpx.post(
    f"{DATAVALID_URL}/pf-basica",
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    },
    json={
        "cpf": "01142944700",
        "validacao": {
            "nome": "João da Silva",
            "data_nascimento": "1990-01-15",
            "situacao_cpf": "regular"
        }
    }
)
```

A resposta vai incluir `true` ou `false` para cada campo validado.

## Passo 5: Cache inteligente

CPF não muda. Se alguém consulta o mesmo CPF 10 vezes no dia, você paga 1 vez ao Serpro e serve do cache nas outras 9:

```python
import redis
import json
import hashlib

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

def validate_cpf_cached(cpf: str) -> dict:
    cache_key = f"cpf:{hashlib.md5(cpf.encode()).hexdigest()[:12]}"
    
    # Tentar cache
    cached = r.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Chamar Serpro
    result = call_serpro(cpf)
    
    # Salvar no cache por 24h
    r.setex(cache_key, 86400, json.dumps(result))
    
    return result
```

Com 30% de consultas repetidas e 1.000 consultas/dia, isso economiza ~R$ 2.700/mês.

## Alternativa: SDK Validra

Se você não quer lidar com credenciamento no Serpro, OAuth2, cache e rate limiting, a [Validra](https://validra.api.br) faz tudo isso com uma linha de código:

```bash
pip install validra
```

```python
from validra import Validra

# Sandbox grátis (dados fictícios para teste)
client = Validra("kyc_test_sua_chave")
result = client.validate_cpf("00000000000")

# Produção (dados reais do Serpro)
client = Validra("kyc_live_sua_chave")
result = client.validate_cpf("01142944700")
```

Além de CPF, a Validra também faz:

- **OCR de CNH** — envia foto/PDF, recebe JSON com todos os campos
- **Biometria facial** — compara selfie vs documento com IA
- **Validação completa** — CPF + OCR + Face em uma chamada

Sandbox gratuito, sem cartão de crédito: [api.validra.api.br/docs](https://api.validra.api.br/docs)

---

## Quando usar cada abordagem

| Cenário | Recomendação |
|---------|-------------|
| Tenho CNPJ e quero controle total | Integrar direto com Serpro |
| Quero começar rápido sem burocracia | Usar SDK Validra |
| Preciso só de 1-2 consultas por mês | Consulta manual na Receita |
| Volume alto (10k+ por dia) | Serpro direto (menor custo unitário) |

## Conclusão

Validar CPF na fonte oficial não é difícil — o Serpro Datavalid torna isso acessível via API por R$ 0,30 por consulta. O importante é:

1. **Nunca use scraping** — é crime e instável
2. **Sempre cache** — economiza 30%+ do custo
3. **Trate erros** — token expira a cada hora, renove automaticamente
4. **LGPD** — não armazene dados biométricos, processe e descarte

Se este artigo foi útil, deixa um upvote. Dúvidas, comenta aqui que eu respondo.

---

*Disclaimer: Sou criador da [Validra](https://validra.api.br). O artigo ensina a integrar direto com o Serpro (sem depender da Validra), mas apresento o SDK como alternativa para quem quer mais praticidade.*
