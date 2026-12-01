(* Put quotes around the strings and escape characters like newlines. *)
fun quoteString text =
    let
        val hex = "0123456789abcdef"
        fun escape #"\"" = "\\\""
          | escape #"\\" = "\\\\"
          | escape #"\b" = "\\b"
          | escape #"\f" = "\\f"
          | escape #"\n" = "\\n"
          | escape #"\r" = "\\r"
          | escape #"\t" = "\\t"
          | escape ch =
              let
                  val code = Char.ord ch
              in
                  if code < 32 then
                      "\\u00" ^ String.str (String.sub (hex, code div 16))
                      ^ String.str (String.sub (hex, code mod 16))
                  else String.str ch
              end
    in
        "\"" ^ String.translate escape text ^ "\""
    end

(* Add two spaces for each level inside an array or object. *)
fun pretty value =
    let
        fun spaces level = String.implode (List.tabulate (level * 2, fn _ => #" "))

        fun block (left, right, [], _) = left ^ right
          | block (left, right, lines, level) =
              left ^ "\n" ^ String.concatWith ",\n" lines ^ "\n" ^ spaces level ^ right

        fun format (JObject pairs, level) =
              let
                  fun member (key, item) =
                      spaces (level + 1) ^ quoteString key ^ ": " ^ format (item, level + 1)
              in
                  block ("{", "}", List.map member pairs, level)
              end
          | format (JArray items, level) =
              let
                  fun item value = spaces (level + 1) ^ format (value, level + 1)
              in
                  block ("[", "]", List.map item items, level)
              end
          | format (JString text, _) = quoteString text
          | format (JNumber text, _) = text
          | format (JBool true, _) = "true"
          | format (JBool false, _) = "false"
          | format (JNull, _) = "null"
    in
        format (value, 0)
    end
