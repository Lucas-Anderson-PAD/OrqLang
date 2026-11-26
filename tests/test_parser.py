import io
import sys
import unittest

import ply.yacc as yacc

from orqc.ast_nodes import Bool, Id, Imprimir, Num, Programa, ServicoCall, Str, VarAssign
from orqc.errors import OrqLexError, OrqSyntaxError
from orqc.parser import build_parser, dump_ast, parse


class TestParser(unittest.TestCase):
    def test_literal_and_variable_commands(self):
        self.assertEqual(parse("INICIO IMPRIMIR 1 FIM"), Programa([Imprimir(Num(1), 1)]))
        self.assertEqual(
            parse('INICIO VAR x = "oi" FIM'),
            Programa([VarAssign("x", Str("oi"), 1)]),
        )
        self.assertEqual(
            parse("INICIO VAR a = VERDADEIRO VAR b = FALSO VAR c = a FIM"),
            Programa(
                [
                    VarAssign("a", Bool(True), 1),
                    VarAssign("b", Bool(False), 1),
                    VarAssign("c", Id("a"), 1),
                ]
            ),
        )

    def test_service_calls_and_arguments(self):
        cases = (
            ("INICIO SERVICO f() FIM", ServicoCall("f", [], None, 1)),
            (
                'INICIO SERVICO registrar_log("Inicio") FIM',
                ServicoCall("registrar_log", [Str("Inicio")], None, 1),
            ),
            (
                "INICIO SERVICO buscar_usuario(1) -> nome FIM",
                ServicoCall("buscar_usuario", [Num(1)], "nome", 1),
            ),
            (
                'INICIO SERVICO calcular_total(preco, 2, "x", 2.5) -> total FIM',
                ServicoCall(
                    "calcular_total",
                    [Id("preco"), Num(2), Str("x"), Num(2.5)],
                    "total",
                    1,
                ),
            ),
            ("INICIO SERVICO f() -> r FIM", ServicoCall("f", [], "r", 1)),
        )
        for source, expected_command in cases:
            with self.subTest(source=source):
                self.assertEqual(parse(source), Programa([expected_command]))

    def test_command_boundaries_do_not_depend_on_newlines(self):
        one_line = "INICIO VAR x = 1 SERVICO f(x) -> y IMPRIMIR y FIM"
        multi_line = """# comentário inicial
INICIO

VAR x = 1 # comentário inline
SERVICO f(x) -> y
IMPRIMIR y
FIM # comentário após o programa
"""
        one_line_program = parse(one_line)
        multi_line_program = parse(multi_line)
        self.assertEqual(
            one_line_program,
            Programa(
                [
                    VarAssign("x", Num(1), 1),
                    ServicoCall("f", [Id("x")], "y", 1),
                    Imprimir(Id("y"), 1),
                ]
            ),
        )
        self.assertEqual(
            multi_line_program,
            Programa(
                [
                    VarAssign("x", Num(1), 4),
                    ServicoCall("f", [Id("x")], "y", 5),
                    Imprimir(Id("y"), 6),
                ]
            ),
        )
        self.assertEqual(
            [command.line for command in multi_line_program.comandos],
            [4, 5, 6],
        )

    def test_initial_grammar_program_from_project_statement(self):
        source = """INICIO
VAR usuario = 1
VAR quantidade = 2
SERVICO buscar_usuario(usuario) -> nome
SERVICO buscar_preco(10) -> preco
SERVICO calcular_total(preco, quantidade) -> total
IMPRIMIR total
FIM"""
        program = parse(source)
        self.assertEqual(len(program.comandos), 6)
        self.assertEqual(program.comandos[0], VarAssign("usuario", Num(1), 2))
        self.assertEqual(program.comandos[-1], Imprimir(Id("total"), 7))

    def test_command_lines_are_preserved(self):
        program = parse("INICIO\nVAR x = 1\nSERVICO f()\nIMPRIMIR x\nFIM")
        self.assertEqual([command.line for command in program.comandos], [2, 3, 4])

    def test_invalid_programs_raise_syntax_errors(self):
        cases = (
            ("INICIO IMPRIMIR 1", "fim de arquivo inesperado", 1, None),
            ("IMPRIMIR 1 FIM", "token inesperado IMPRIMIR", 1, "IMPRIMIR"),
            ("INICIO FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO VAR = 1 FIM", "token inesperado ASSIGN", 1, "ASSIGN"),
            ("INICIO VAR x 1 FIM", "token inesperado NUM", 1, "NUM"),
            ("INICIO VAR x = FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO SERVICO f( FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO SERVICO f(1 FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO SERVICO f(1,) FIM", "token inesperado RPAREN", 1, "RPAREN"),
            ("INICIO SERVICO f(1 2) FIM", "token inesperado NUM", 1, "NUM"),
            ("INICIO SERVICO f() -> FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO SERVICO f() -> 1 FIM", "token inesperado NUM", 1, "NUM"),
            ("INICIO SERVICO f -> x FIM", "token inesperado ARROW", 1, "ARROW"),
            ("INICIO SERVICO FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO IMPRIMIR FIM", "token inesperado FIM", 1, "FIM"),
            ("INICIO IMPRIMIR 1 FIM IMPRIMIR 2", "token inesperado IMPRIMIR", 1, "IMPRIMIR"),
            ("INICIO INICIO IMPRIMIR 1 FIM FIM", "token inesperado INICIO", 1, "INICIO"),
            (
                "INICIO PARALELO SERVICO f() -> a SERVICO g() -> b FIM FIM",
                "token inesperado PARALELO",
                1,
                "PARALELO",
            ),
            ("", "fim de arquivo inesperado", 1, None),
            ("INICIO\nVAR x =\nFIM", "token inesperado FIM", 3, "FIM"),
        )
        for source, message, line, token_type in cases:
            with self.subTest(source=source):
                with self.assertRaises(OrqSyntaxError) as context:
                    parse(source)
                error = context.exception
                self.assertIn(message, error.message)
                self.assertEqual(error.line, line)
                self.assertEqual(error.token, token_type)
                if token_type is not None:
                    self.assertIsNotNone(error.column)

    def test_lexical_errors_propagate(self):
        with self.assertRaises(OrqLexError) as context:
            parse("INICIO IMPRIMIR 1 @ FIM")
        self.assertEqual(context.exception.line, 1)
        self.assertEqual(context.exception.column, 19)

    def test_repeated_parse_calls_do_not_leak_state(self):
        first = parse("INICIO VAR first = 1 FIM")
        second = parse("INICIO IMPRIMIR second FIM")
        self.assertEqual(first, Programa([VarAssign("first", Num(1), 1)]))
        self.assertEqual(second, Programa([Imprimir(Id("second"), 1)]))

    def test_eof_error_reports_last_source_line(self):
        with self.assertRaises(OrqSyntaxError) as context:
            parse("INICIO\nIMPRIMIR 1")
        self.assertEqual(context.exception.line, 2)

        with self.assertRaises(OrqSyntaxError) as context:
            parse("INICIO\nIMPRIMIR 1\n")
        self.assertEqual(context.exception.line, 3)

    def test_failed_parse_does_not_leak_source_context(self):
        with self.assertRaises(OrqSyntaxError):
            parse("INICIO\nVAR x =\nFIM")

        with self.assertRaises(OrqSyntaxError) as context:
            parse("INICIO\nIMPRIMIR 1")
        self.assertEqual(context.exception.line, 2)

    def test_parser_has_no_grammar_conflicts(self):
        error_output = io.StringIO()
        debug_output = io.StringIO()
        build_parser(
            debug=True,
            errorlog=yacc.PlyLogger(error_output),
            debuglog=yacc.PlyLogger(debug_output),
        )
        logs = error_output.getvalue() + debug_output.getvalue()
        self.assertNotIn("conflict", logs.lower())

    def test_normal_parse_does_not_write_warnings_to_stderr(self):
        stderr = io.StringIO()
        original_stderr = sys.stderr
        try:
            sys.stderr = stderr
            build_parser()
        finally:
            sys.stderr = original_stderr
        self.assertEqual(stderr.getvalue(), "")

    def test_dump_ast_is_readable(self):
        tree = dump_ast(parse("INICIO IMPRIMIR 1 FIM"))
        self.assertIn("Programa(", tree)
        self.assertIn("Imprimir(", tree)
        self.assertIn("Num(value=1)", tree)


if __name__ == "__main__":
    unittest.main()
