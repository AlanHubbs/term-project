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

datatype output_mode = Check | Pretty

fun showResult (mode, value) =
    case mode of
        Check => (print "valid\n"; OS.Process.success)
      | Pretty => (print (pretty value ^ "\n"); OS.Process.success)

(* Check the file's encoding before passing its text to the parser. *)
fun runFile (path, mode) =
    let
        val text = readFile path
    in
        if not (validUtf8 text) then
            report (path ^ ": file is not valid UTF-8")
        else
            case parse text of
                Ok value => showResult (mode, value)
              | Error {message, line, column} =>
                    report (path ^ ":" ^ Int.toString line ^ ":" ^
                            Int.toString column ^ ": " ^ message)
    end
    handle IO.Io _ => report (path ^ ": could not read file")

fun main (_, args) =
    case args of
        [path] => runFile (path, Check)
      | [path, "--pretty"] => runFile (path, Pretty)
      | _ => report "Usage: sml @SMLload=json-parser FILE [--pretty]"

(* Save the version we can run from the terminal. *)
val _ = SMLofNJ.exportFn ("json-parser", main);
