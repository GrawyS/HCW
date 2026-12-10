"""Грамматика учебного конфигурационного языка для библиотеки Lark."""

GRAMMAR = r"""
start: declaration*

declaration: "global" NAME "=" value

?value: NUMBER -> number
      | STRING -> string
      | array
      | const_expr

array: "[" value* "]"

const_expr: "${" expr "}"

?expr: expr "+" operand -> add
     | operand

?operand: value
        | NAME -> name_ref
        | call
        | "(" expr ")"

call: NAME "(" (expr ("," expr)*)? ")"

NUMBER: /0[oO][0-7]+/
NAME: /[a-zA-Z][a-zA-Z0-9]*/
STRING: /"[^"\n]*"/
LINE_COMMENT: /\/\/[^\n]*/
BLOCK_COMMENT: /#\|[\s\S]*?\|#/

%import common.WS
%ignore WS
%ignore LINE_COMMENT
%ignore BLOCK_COMMENT
"""
