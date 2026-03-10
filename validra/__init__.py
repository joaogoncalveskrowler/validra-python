"""
Validra Python SDK
==================

SDK oficial para a API de verificação de identidade Validra.

Uso rápido:
    from validra import Validra

    client = Validra("sua_api_key")
    result = client.validate_cpf("01142944700")
    print(result)

Documentação completa: https://api.validra.api.br/docs
"""

import httpx
from typing import Optional, Dict, Any


class ValidraError(Exception):
    """Erro base da Validra."""
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)


class RateLimitError(ValidraError):
    """Limite de requisições atingido."""
    pass


class AuthenticationError(ValidraError):
    """API Key inválida ou ausente."""
    pass


class Validra:
    """
    Cliente Python para a API Validra.

    Args:
        api_key: Sua API Key (formato kyc_live_xxx ou kyc_test_xxx)
        base_url: URL base da API (padrão: https://api.validra.api.br)
        timeout: Timeout em segundos (padrão: 30)

    Exemplo:
        client = Validra("kyc_test_abc123")
        result = client.validate_cpf("00000000000")
    """

    DEFAULT_BASE_URL = "https://api.validra.api.br"

    def __init__(
        self,
        api_key: str,
        base_url: str = None,
        timeout: int = 30,
    ):
        if not api_key:
            raise AuthenticationError("API Key é obrigatória. Crie uma em https://api.validra.api.br/docs")

        self.api_key = api_key
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "X-API-Key": self.api_key,
                "Content-Type": "application/json",
                "User-Agent": "validra-python/1.0.0",
            },
            timeout=timeout,
        )

    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        """Faz request e trata erros."""
        try:
            response = self._client.request(method, path, **kwargs)
        except httpx.TimeoutException:
            raise ValidraError("Timeout na requisição. Tente novamente.", status_code=408)
        except httpx.ConnectError:
            raise ValidraError("Erro de conexão com a API Validra.", status_code=503)

        if response.status_code == 401:
            raise AuthenticationError("API Key inválida.", status_code=401)
        if response.status_code == 429:
            raise RateLimitError("Limite de requisições atingido. Faça upgrade do plano.", status_code=429)

        data = response.json()
        return data

    # ========== CPF ==========

    def validate_cpf(self, cpf: str, nome: str = None) -> Dict[str, Any]:
        """
        Valida CPF na Receita Federal via Serpro Datavalid.

        Args:
            cpf: Número do CPF (11 dígitos, com ou sem formatação)
            nome: (Opcional) Nome para validar se confere

        Returns:
            dict com resultado da validação

        Exemplo:
            result = client.validate_cpf("01142944700")
            if result["result"]["data"]["rfb"]["situacao_cpf"]:
                print("CPF regular!")
        """
        params = {"cpf": cpf}
        if nome:
            params["nome"] = nome
        return self._request("POST", "/api/v1/cpf/validate", params=params)

    # ========== OCR ==========

    def ocr_cnh(self, file_path: str) -> Dict[str, Any]:
        """
        Extrai dados de CNH a partir de foto ou PDF.

        Args:
            file_path: Caminho do arquivo (JPG, PNG ou PDF)

        Returns:
            dict com campos extraídos (CPF, nome, categoria, validade, etc.)

        Exemplo:
            result = client.ocr_cnh("minha_cnh.pdf")
            print(result["result"]["fields"]["nome"])
        """
        with open(file_path, "rb") as f:
            files = {"file": (file_path.split("/")[-1].split("\\")[-1], f)}
            # Remove Content-Type header para multipart
            headers = {
                "X-API-Key": self.api_key,
                "User-Agent": "validra-python/1.0.0",
            }
            response = httpx.post(
                f"{self.base_url}/api/v1/ocr/cnh",
                headers=headers,
                files=files,
                timeout=self.timeout,
            )
        return response.json()

    # ========== FACE COMPARE ==========

    def face_compare(self, selfie_path: str, document_path: str) -> Dict[str, Any]:
        """
        Compara selfie contra foto do documento usando IA.

        Args:
            selfie_path: Caminho da selfie (JPG, PNG)
            document_path: Caminho da foto do documento (JPG, PNG)

        Returns:
            dict com score de similaridade e match (true/false)

        Exemplo:
            result = client.face_compare("selfie.jpg", "cnh_foto.jpg")
            if result["result"]["match"]:
                print(f"Match! Score: {result['result']['score']}")
        """
        with open(selfie_path, "rb") as s, open(document_path, "rb") as d:
            files = {
                "selfie": (selfie_path.split("/")[-1].split("\\")[-1], s),
                "document": (document_path.split("/")[-1].split("\\")[-1], d),
            }
            headers = {
                "X-API-Key": self.api_key,
                "User-Agent": "validra-python/1.0.0",
            }
            response = httpx.post(
                f"{self.base_url}/api/v1/face/compare",
                headers=headers,
                files=files,
                timeout=self.timeout,
            )
        return response.json()

    # ========== FACE vs GOVERNO ==========

    def face_verify_government(self, cpf: str, selfie_path: str) -> Dict[str, Any]:
        """
        Compara selfie contra base biométrica do governo (Serpro).

        Args:
            cpf: CPF da pessoa (11 dígitos)
            selfie_path: Caminho da selfie (JPG, PNG)

        Returns:
            dict com resultado da comparação biométrica

        Exemplo:
            result = client.face_verify_government("01142944700", "selfie.jpg")
            print(result["result"]["similarity"])
        """
        with open(selfie_path, "rb") as s:
            files = {"selfie": (selfie_path.split("/")[-1].split("\\")[-1], s)}
            headers = {
                "X-API-Key": self.api_key,
                "User-Agent": "validra-python/1.0.0",
            }
            response = httpx.post(
                f"{self.base_url}/api/v1/face/verify-government",
                headers=headers,
                params={"cpf": cpf},
                files=files,
                timeout=self.timeout,
            )
        return response.json()

    # ========== VALIDAÇÃO COMPLETA ==========

    def full_validation(self, cpf: str, selfie_path: str, document_path: str) -> Dict[str, Any]:
        """
        Validação completa: CPF + OCR + Face Compare + Score final.

        Args:
            cpf: CPF da pessoa (11 dígitos)
            selfie_path: Caminho da selfie
            document_path: Caminho da foto/PDF do documento

        Returns:
            dict com approved (bool), final_score, e breakdown detalhado

        Exemplo:
            result = client.full_validation("01142944700", "selfie.jpg", "cnh.pdf")
            if result["approved"]:
                print(f"Aprovado! Score: {result['final_score']}")
        """
        with open(selfie_path, "rb") as s, open(document_path, "rb") as d:
            files = {
                "selfie": (selfie_path.split("/")[-1].split("\\")[-1], s),
                "document": (document_path.split("/")[-1].split("\\")[-1], d),
            }
            headers = {
                "X-API-Key": self.api_key,
                "User-Agent": "validra-python/1.0.0",
            }
            response = httpx.post(
                f"{self.base_url}/api/v1/validate/full",
                headers=headers,
                params={"cpf": cpf},
                files=files,
                timeout=self.timeout,
            )
        return response.json()

    # ========== BILLING ==========

    def get_usage(self) -> Dict[str, Any]:
        """Retorna consumo atual e histórico de invoices."""
        return self._request("GET", "/api/v1/billing/usage")

    # ========== UTILS ==========

    def health(self) -> Dict[str, Any]:
        """Verifica se a API está online."""
        response = self._client.get("/health")
        return response.json()

    def close(self):
        """Fecha a conexão HTTP."""
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def __repr__(self):
        env = "sandbox" if "test" in self.api_key else "production"
        return f"Validra(env={env}, base_url={self.base_url})"
