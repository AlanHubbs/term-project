use "types.sml";
use "lexer.sml";
use "parser.sml";
use "pretty.sml";
val _ = CM.make "$/smlnj-lib.cm";

fun readFile path =
    let
        val input = TextIO.openIn path
        val text = TextIO.inputAll input
            handle error => (TextIO.closeIn input; raise error)
    in
        TextIO.closeIn input;
        text
    end

fun validUtf8 text =
    (ignore (UTF8.size text); true)
    handle UTF8.Invalid => false
         | UTF8.Incomplete => false

fun report message =
    (TextIO.output (TextIO.stdErr, message ^ "\n"); OS.Process.failure)

fun getField (JObject pairs, name) =
      (case List.find (fn (key, _) => key = name) pairs of
           SOME (_, value) => value
         | NONE => JNull)
  | getField _ = JNull

fun printMask (path, value) =
    let
        val transmission = getField (value, "interceptedTransmission")
        val message = path ^ ": expected text rows for the Doom mask"

        fun getText (JString row) =
              if List.all Char.isPrint (String.explode row) then SOME row else NONE
          | getText _ = NONE
    in
        case getField (transmission, "mask") of
            JArray rows =>
                let
                    val lines = List.mapPartial getText rows
                in
                    if not (List.null rows) andalso List.length lines = List.length rows then
                        (print (String.concatWith "\n" lines ^ "\n"); OS.Process.success)
                    else report message
                end
          | _ => report message
    end

datatype output_mode = Check | Pretty | Mask

fun showResult (path, mode, value) =
    case mode of
        Check => (print "valid\n"; OS.Process.success)
      | Pretty => (print (pretty value ^ "\n"); OS.Process.success)
      | Mask => printMask (path, value)

fun runFile (path, mode) =
    let
        val text = readFile path
    in
        if not (validUtf8 text) then
            report (path ^ ": file is not valid UTF-8")
        else
            case parse text of
                Ok value => showResult (path, mode, value)
              | Error {message, line, column} =>
                    report (path ^ ":" ^ Int.toString line ^ ":" ^
                            Int.toString column ^ ": " ^ message)
    end
    handle IO.Io _ => report (path ^ ": could not read file")

fun main (_, args) =
    case args of
        [path] => runFile (path, Check)
      | [path, "--pretty"] => runFile (path, Pretty)
      | [path, "--mask"] => runFile (path, Mask)
      | _ => report "Usage: sml @SMLload=json-parser FILE [--pretty | --mask]"

val _ = SMLofNJ.exportFn ("json-parser", main);
