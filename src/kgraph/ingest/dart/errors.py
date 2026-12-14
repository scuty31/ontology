"""DART 클라이언트 예외 (F-01). 메시지에는 crtfc_key 값을 넣지 않는다."""
from __future__ import annotations


class DartError(RuntimeError):
    """DART 호출 관련 예외의 기반 클래스."""

    def __init__(self, message: str, status: str | None = None):
        super().__init__(message)
        self.status = status  # DART status 코드("020" 등) 또는 None(네트워크 오류 등)


class DartApiError(DartError):
    """기타 DART 상태코드, 비정상 HTTP 응답, 재시도 소진한 5xx·타임아웃."""

class DartRedirectError(DartApiError):
    """An HTTP redirect returned by DART without following Location."""

    def __init__(self, message: str, http_status: int):
        super().__init__(message, status=str(http_status))
        self.http_status = http_status



class DartAuthError(DartError):
    """status 010/011/012 (등록되지 않은 키, 사용할 수 없는 키, 접근 불가 IP)."""


class DartRateLimitError(DartError):
    """status 020(요청 제한 초과) 또는 로컬 daily_limit 도달."""
