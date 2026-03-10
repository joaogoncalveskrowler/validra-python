# Validra Python SDK

SDK oficial para a [API Validra](https://validra.api.br) — verificação de identidade digital para o Brasil.

## Instalação

```bash
pip install validra
```

## Início Rápido

```python
from validra import Validra

# Sandbox (grátis, dados fictícios)
client = Validra("kyc_test_sua_chave_aqui")

# Validar CPF
result = client.validate_cpf("00000000000")
print(result)
# {'cpf': '00000000000', 'result': {'data': {'rfb_existe': True, 'situacao_cpf': True}}}

# OCR de CNH
result = client.ocr_cnh("caminho/para/cnh.pdf")
print(result["result"]["fields"])
# {'cpf': '00000000000', 'nome': 'JOAO DA SILVA', 'categoria': 'AB', ...}

# Comparar faces
result = client.face_compare("selfie.jpg", "documento.jpg")
print(f"Match: {result['result']['match']}, Score: {result['result']['score']}")

# Validação completa (CPF + OCR + Face)
result = client.full_validation("00000000000", "selfie.jpg", "cnh.pdf")
print(f"Aprovado: {result['approved']}, Score: {result['final_score']}")
```

## Produtos Disponíveis

| Método | Descrição | Preço |
|--------|-----------|-------|
| `validate_cpf()` | Valida CPF na Receita Federal | R$ 0,99 |
| `ocr_cnh()` | Extrai dados de CNH (foto/PDF) | R$ 0,79 |
| `face_compare()` | Compara selfie vs documento (IA) | R$ 1,49 |
| `face_verify_government()` | Selfie vs base do governo | R$ 4,99 |
| `full_validation()` | Pipeline completo de KYC | R$ 7,99 |

## Sandbox

Use chaves `kyc_test_` para testar com dados fictícios. CPFs de teste: `00000000000`, `11111111111`, `99999999999`.

Crie sua chave sandbox em: [api.validra.api.br/docs](https://api.validra.api.br/docs#/Onboarding/create_sandbox_admin_sandbox_post)

## Tratamento de Erros

```python
from validra import Validra, ValidraError, RateLimitError, AuthenticationError

client = Validra("kyc_test_xxx")

try:
    result = client.validate_cpf("00000000000")
except AuthenticationError:
    print("API Key inválida")
except RateLimitError:
    print("Limite atingido, faça upgrade")
except ValidraError as e:
    print(f"Erro: {e.message}")
```

## Context Manager

```python
with Validra("kyc_test_xxx") as client:
    result = client.validate_cpf("00000000000")
    # conexão fechada automaticamente
```

## Links

- [Landing Page](https://validra.api.br)
- [Documentação da API](https://api.validra.api.br/docs)
- [Criar conta sandbox](https://api.validra.api.br/docs#/Onboarding/create_sandbox_admin_sandbox_post)

## Licença

MIT
