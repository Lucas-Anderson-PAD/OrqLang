"""Erros do compilador OrqLang."""


class OrqError(Exception):
    """Erro base do compilador OrqLang."""

    def __init__(self, message, line=None, column=None, token=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.token = token

    def format(self, filename):
        """Formata o erro para exibição no terminal."""
        if isinstance(self, OrqLexError):
            kind = "léxico"
        elif isinstance(self, OrqSyntaxError):
            kind = "sintático"
        else:
            kind = "compilação"

        location = []
        if self.line is not None:
            location.append(f"linha {self.line}")
        if self.column is not None:
            location.append(f"coluna {self.column}")
        suffix = f" ({', '.join(location)})" if location else ""
        return f"{filename}: Erro {kind}{suffix}: {self.message}"


class OrqLexError(OrqError):
    """Erro léxico (caractere ilegal, string não terminada...)."""


class OrqSyntaxError(OrqError):
    """Erro sintático (token inesperado, fim de arquivo inesperado...)."""
