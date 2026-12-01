(* Give back either a result or an error with its location. *)
datatype 'a result =
    Ok of 'a
  | Error of {message : string, line : int, column : int}

fun punctuation ch =
    case ch of
        #"{" => SOME LBrace
      | #"}" => SOME RBrace
      | #"[" => SOME LBracket
      | #"]" => SOME RBracket
      | #":" => SOME Colon
      | #"," => SOME Comma
      | _ => NONE

fun takeWhile test chars =
    let
        fun take (ch :: rest, seen) =
              if test ch then take (rest, ch :: seen)
              else (seen, ch :: rest)
          | take ([], seen) = (seen, [])
        val (seen, rest) = take (chars, [])
    in
        (String.implode (List.rev seen), rest)
    end

fun keyword word =
    case word of
        "true" => SOME TrueToken
      | "false" => SOME FalseToken
      | "null" => SOME NullToken
      | _ => NONE

fun lexError (message, line, column) =
    Error {message = message, line = line, column = column}

fun isDigit ch = #"0" <= ch andalso ch <= #"9"

(* Check the number and put its original text back together. *)
fun readNumber (chars, line, column) =
    let
        fun readExponent (text, marker :: rest) =
              if marker = #"e" orelse marker = #"E" then
                  let
                      val (sign, afterSign) =
                          case rest of
                              #"+" :: tail => ("+", tail)
                            | #"-" :: tail => ("-", tail)
                            | _ => ("", rest)
                      val (digits, tail) = takeWhile isDigit afterSign
                  in
                      if digits = "" then
                          lexError ("expected a digit in the exponent", line, column)
                      else
                          Ok (text ^ String.str marker ^ sign ^ digits, tail)
                  end
              else Ok (text, marker :: rest)
          | readExponent (text, []) = Ok (text, [])

        fun readFraction (text, #"." :: rest) =
              let
                  val (digits, tail) = takeWhile isDigit rest
              in
                  if digits = "" then
                      lexError ("expected a digit after the decimal point", line, column)
                  else
                      readExponent (text ^ "." ^ digits, tail)
              end
          | readFraction (text, rest) = readExponent (text, rest)

        val (sign, afterSign) =
            case chars of
                #"-" :: rest => ("-", rest)
              | _ => ("", chars)
        val (digits, rest) = takeWhile isDigit afterSign
    in
        if digits = "" then
            lexError ("expected a digit", line, column)
        else if String.size digits > 1 andalso String.sub (digits, 0) = #"0" then
            lexError ("leading zeros not allowed", line, column)
        else
            readFraction (sign ^ digits, rest)
    end

fun escapedChar ch =
    case ch of
        #"\"" => SOME #"\""
      | #"\\" => SOME #"\\"
      | #"/" => SOME #"/"
      | #"b" => SOME #"\b"
      | #"f" => SOME #"\f"
      | #"n" => SOME #"\n"
      | #"r" => SOME #"\r"
      | #"t" => SOME #"\t"
      | _ => NONE

fun hexValue ch =
    if isDigit ch then SOME (Char.ord ch - Char.ord #"0")
    else if #"a" <= ch andalso ch <= #"f" then
        SOME (Char.ord ch - Char.ord #"a" + 10)
    else if #"A" <= ch andalso ch <= #"F" then
        SOME (Char.ord ch - Char.ord #"A" + 10)
    else NONE

fun readFourHexDigits chars =
    let
        fun read (0, code, rest) = SOME (code, rest)
          | read (left, code, ch :: rest) =
                (case hexValue ch of
                     SOME digit => read (left - 1, code * 16 + digit, rest)
                   | NONE => NONE)
          | read (_, _, []) = NONE
    in
        read (4, 0, chars)
    end

(* Some characters need two escapes, so read both halves together. *)
fun readUnicode (chars, line, column) =
    let
        fun missingDigits () =
            lexError ("expected 4 hex digits in Unicode escape", line, column)

        fun readSecond (high, #"\\" :: #"u" :: rest) =
              (case readFourHexDigits rest of
                   SOME (low, tail) =>
                       if 0xDC00 <= low andalso low <= 0xDFFF then
                           Ok (0x10000 + (high - 0xD800) * 1024 + (low - 0xDC00), tail, 12)
                       else
                           lexError ("expected the second half of a Unicode pair", line, column)
                 | NONE => missingDigits ())
          | readSecond (_, _) =
              lexError ("expected the second half of a Unicode pair", line, column)
    in
        case readFourHexDigits chars of
            SOME (code, rest) =>
                if 0xD800 <= code andalso code <= 0xDBFF then
                    readSecond (code, rest)
                else if 0xDC00 <= code andalso code <= 0xDFFF then
                    lexError ("missing the first half of a Unicode pair", line, column)
                else Ok (code, rest, 6)
          | NONE => missingDigits ()
    end

(* Write the character as UTF-8 bytes. *)
fun utf8 code =
    if code < 0x80 then [Char.chr code]
    else if code < 0x800 then
        [Char.chr (0xC0 + code div 64), Char.chr (0x80 + code mod 64)]
    else if code < 0x10000 then
        [Char.chr (0xE0 + code div 4096),
         Char.chr (0x80 + (code div 64) mod 64),
         Char.chr (0x80 + code mod 64)]
    else
        [Char.chr (0xF0 + code div 262144),
         Char.chr (0x80 + (code div 4096) mod 64),
         Char.chr (0x80 + (code div 64) mod 64),
         Char.chr (0x80 + code mod 64)]

fun readString (chars, line, column) =
    let
        (* Count the bytes we read so the next token gets the right column. *)
        fun read ([], _, _) = lexError ("unterminated string", line, column)
          | read (#"\"" :: rest, seen, width) =
              Ok (String.implode (List.rev seen), rest, width + 1)
          | read (#"\\" :: #"u" :: rest, seen, width) =
              (case readUnicode (rest, line, column) of
                   Ok (code, tail, used) =>
                       read (tail, List.revAppend (utf8 code, seen), width + used)
                 | Error error => Error error)
          | read (#"\\" :: ch :: rest, seen, width) =
              (case escapedChar ch of
                   SOME decoded => read (rest, decoded :: seen, width + 2)
                 | NONE => lexError ("invalid escape sequence " ^ String.str ch, line, column))
          | read ([#"\\"], _, _) = lexError ("unfinished escape sequence", line, column)
          | read (ch :: rest, seen, width) =
              if Char.ord ch < 32 then
                  lexError ("unescaped control character in string", line, column)
              else
                  read (rest, ch :: seen, width + 1)
    in
        read (chars, [], 1)
    end

(* Add tokens to the front as we go, then reverse the list once. *)
fun tokenize text : token list result =
    let
        fun scan ([], line, column, tokens) =
              Ok (List.rev ({kind = Eof, line = line, column = column} :: tokens))
          | scan (ch :: rest, line, column, tokens) =
              let
                  fun emit (kind, remaining, width) =
                      scan (remaining, line, column + width,
                            {kind = kind, line = line, column = column} :: tokens)
              in
                  if ch = #"\n" then
                      scan (rest, line + 1, 1, tokens)
                  else if ch = #" " orelse ch = #"\t" orelse ch = #"\r" then
                      scan (rest, line, column + 1, tokens)
                  else if ch = #"\"" then
                      (case readString (rest, line, column) of
                           Ok (value, remaining, width) =>
                               emit (StringToken value, remaining, width)
                         | Error error => Error error)
                  else if ch = #"-" orelse isDigit ch then
                      (case readNumber (ch :: rest, line, column) of
                           Ok (number, remaining) =>
                               emit (NumberToken number, remaining, String.size number)
                         | Error error => Error error)
                  else if Char.isAlpha ch then
                      let
                          val (word, remaining) = takeWhile Char.isAlpha (ch :: rest)
                      in
                          case keyword word of
                              SOME kind => emit (kind, remaining, String.size word)
                            | NONE => lexError ("unexpected word " ^ word, line, column)
                      end
                  else
                      case punctuation ch of
                          SOME kind => emit (kind, rest, 1)
                        | NONE => lexError ("unexpected character " ^ String.str ch, line, column)
              end
    in
        scan (String.explode text, 1, 1, [])
    end
