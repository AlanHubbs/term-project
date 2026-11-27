datatype token_kind =
    LBrace | RBrace
  | LBracket | RBracket
  | Colon | Comma
  | StringToken of string
  | NumberToken of string
  | TrueToken | FalseToken | NullToken | Eof

type token = {kind : token_kind, line : int, column : int}

datatype json_value =
    JObject of (string * json_value) list
  | JArray of json_value list
  | JString of string
  | JNumber of string
  | JBool of bool
  | JNull