(* Use the location of the next token to show where we got stuck. *)
fun parseError (message, tokens : token list) =
    case tokens of
        {line, column, ...} :: _ =>
            Error {message = message, line = line, column = column}
      | [] => Error {message = message, line = 1, column = 1}

(* Return the value and the remaining tokens. *)
fun parseValue (tokens : token list) : (json_value * token list) result =
    case tokens of
        {kind = StringToken text, ...} :: rest => Ok (JString text, rest)
      | {kind = NumberToken text, ...} :: rest => Ok (JNumber text, rest)
      | {kind = TrueToken, ...} :: rest => Ok (JBool true, rest)
      | {kind = FalseToken, ...} :: rest => Ok (JBool false, rest)
      | {kind = NullToken, ...} :: rest => Ok (JNull, rest)
      | {kind = LBracket, ...} :: rest => parseArray rest
      | {kind = LBrace, ...} :: rest => parseObject rest
      | _ => parseError ("expected a value", tokens)

and parseArray tokens =
    case tokens of
        {kind = RBracket, ...} :: rest => Ok (JArray [], rest)
      | _ => parseElements (tokens, [])

and parseElements (tokens, values) =
    case parseValue tokens of
        Ok (value, {kind = Comma, ...} :: rest) =>
            parseElements (rest, value :: values)
      | Ok (value, {kind = RBracket, ...} :: rest) =>
            Ok (JArray (List.rev (value :: values)), rest)
      | Ok (_, rest) => parseError ("expected ',' or ']'", rest)
      | Error error => Error error

and parseObject tokens =
    case tokens of
        {kind = RBrace, ...} :: rest => Ok (JObject [], rest)
      | _ => parseMembers (tokens, [])

(* Add pairs to the front. The closing brace tells us when to reverse them. *)
and parseMembers (tokens, members) =
    case parseMember tokens of
        Ok (member, {kind = Comma, ...} :: rest) =>
            parseMembers (rest, member :: members)
      | Ok (member, {kind = RBrace, ...} :: rest) =>
            Ok (JObject (List.rev (member :: members)), rest)
      | Ok (_, rest) => parseError ("expected ',' or '}'", rest)
      | Error error => Error error

(* An object entry needs a string key, a colon, and a value. *)
and parseMember tokens =
    case tokens of
        {kind = StringToken key, ...} :: rest =>
            (case rest of
                 {kind = Colon, ...} :: afterColon =>
                     (case parseValue afterColon of
                          Ok (value, remaining) => Ok ((key, value), remaining)
                        | Error error => Error error)
               | _ => parseError ("expected ':' after the key", rest))
      | _ => parseError ("expected a string key", tokens)

(* Read one value, then check that only the end marker is left. *)
fun parse text : json_value result =
    case tokenize text of
        Ok tokens =>
            (case parseValue tokens of
                 Ok (value, [{kind = Eof, ...}]) => Ok value
               | Ok (_, rest) => parseError ("expected end of input", rest)
               | Error error => Error error)
      | Error error => Error error
