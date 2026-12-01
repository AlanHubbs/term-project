(* A number token carries its text. A brace only needs its kind. *)
datatype token_kind =
    LBrace | RBrace
  | LBracket | RBracket
  | Colon | Comma
  | StringToken of string
  | NumberToken of string
  | TrueToken | FalseToken | NullToken | Eof

(* Save where each token starts so an error can point to it. *)
type token = {kind : token_kind, line : int, column : int}

(* Keep object pairs in a list so both entries survive a repeated key. *)
datatype json_value =
    JObject of (string * json_value) list
  | JArray of json_value list
  | JString of string
  | JNumber of string
  | JBool of bool
  | JNull
