"""FastAPI application with headers covering unhandled server errors."""

from fastapi import FastAPI

from api_support.middleware import SecurityHeadersMiddleware


class SecureFastAPI(FastAPI):
    def build_middleware_stack(self):
        # Wrap Starlette's error middleware too, so unhandled 500s have headers.
        docs_paths = (
            {
                path
                for path in (self.docs_url, self.redoc_url, self.swagger_ui_oauth2_redirect_url)
                if path is not None
            }
            if self.openapi_url is not None
            else set()
        )
        return SecurityHeadersMiddleware(super().build_middleware_stack(), docs_paths=docs_paths)
