"""
Exemplo completo de uso do SDK Validra.

Para rodar:
    pip install validra
    python exemplo_completo.py

Crie sua chave sandbox grátis em:
    https://api.validra.api.br/docs#/Onboarding/create_sandbox_admin_sandbox_post
"""

from validra import Validra, ValidraError

# Substitua pela sua chave sandbox
API_KEY = "kyc_test_SUA_CHAVE_AQUI"


def main():
    client = Validra(API_KEY)

    # 1. Verificar se a API está online
    print("=" * 50)
    print("1. Health Check")
    print("=" * 50)
    health = client.health()
    print(f"   Status: {health['status']}")
    print(f"   Versão: {health['version']}")

    # 2. Validar CPF
    print("\n" + "=" * 50)
    print("2. Validação de CPF")
    print("=" * 50)
    try:
        result = client.validate_cpf("00000000000")
        data = result["result"]["data"]
        print(f"   CPF existe na Receita: {data.get('rfb_existe')}")
        print(f"   Tem CNH: {data.get('cnh_existe')}")
        print(f"   Situação regular: {data.get('rfb', {}).get('situacao_cpf')}")
    except ValidraError as e:
        print(f"   Erro: {e.message}")

    # 3. Verificar uso
    print("\n" + "=" * 50)
    print("3. Consumo da API")
    print("=" * 50)
    try:
        usage = client.get_usage()
        print(f"   Plano: {usage.get('plan')}")
        stats = usage.get("local_stats", [])
        for stat in stats:
            print(f"   {stat['endpoint']}: {stat['total']} chamadas")
    except ValidraError as e:
        print(f"   Erro: {e.message}")

    print("\n" + "=" * 50)
    print("Pronto! Para usar dados reais, faça upgrade em:")
    print("https://validra.api.br")
    print("=" * 50)

    client.close()


if __name__ == "__main__":
    main()
