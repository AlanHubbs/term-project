# Comparing JSON Parsers in Python and Standard ML

## Introduction

For my project, I built two versions of a JSON parser, one in Python and one in Standard ML (SML). Both programs read in a JSON file and check whether it's valid and matches the grammar I set up. If the file is valid, the program will read in the data and print valid. I can then print out the JSON values in an easily readable format. If there is an error, the program prints an error message with a line and column number so the location is easily identifiable. I used a demo file with a list of heroes along with their gear. That gave me a way to show how the parsers handled data that was nested. 

I built the same parser in Python and SML so I could see the differences in each language and what each language made easier. Since I used the same rules and test files with each language, I was able to compare how the code worked. Python was easier to write and get working since I'm more familiar with it. In Python, the parser used the current position to know where to read next. In SML, the parser gave me the value and the rest of the token list.

## Shared Design

I set up both parsers to work in the same manner. They each have a lexer, parser, and a printer / formatter. The lexer reads through the JSON text and breaks it down into pieces called tokens. The list of tokens is passed into the parser to check how they fit together. Let's use an example, text with an open bracket "[", then the word "true", and then a closed bracket "]". The lexer would read the first bracket and identify it as an opening bracket token. The parser would see that token and start reading an array.

Once the parser starts reading the array, it looks at the next token to see if there is a value to read. In our example the value is "true", which the parser identifies as a boolean. Once the boolean value is read, the parser then looks for a comma token to continue or a closing bracket token to close the array. In our example, it sees the closing bracket so it knows the array is done. If the next token marks the end of input, the JSON is valid. Both parsers could read an array inside of another array. So if you passed '[[true]]', the parser took the second bracket as the start of the nested array.

Another thing I set up for both parsers is special handling of numbers, repeated keys, and Unicode. When the lexer reads a number like 1e400, it saves the original text so the formatter can print it the way it was written. Keeping the number as text avoids problems with numbers too large to fit in a float. I handle repeated keys by putting them in a list of pairs so both entries are kept. For Unicode, the lexer can combine two escapes that go together in a single character in the string. That's how both versions can read the shield character in the demo.

## Python Advantages

One thing that I found easier in Python was keeping track of my position in the list of tokens. Python updates the parser's position as it reads so each function knows where to start reading. If I use 'true false' as an example, the parser read true first. Now the position is at false, so when the parser checks for the end it can see there's still more to read. The position tracking also helps when identifying errors in the JSON file. If the parser detects an error then it will identify the specific token location which makes it easier to fix the problem.

Another thing that was easier was keeping the key, value entries in order. I used append() to put each pair at the end of the list. This made it easy to print the keys and values in the same order they were in the file. For example, in my demo, the first 'status' is 'briefing', so that was read first. Then I do the same thing with second 'status' which is 'ready'. When I print out the data both entries are still in the order they were read. In SML, I added the key and value pair to the front of the list, so I had to reverse it at the end to print the entries in the same order they were in the file. 

The last thing that was an advantage for python was keeping numbers the same as they were written in the file. I saved the position where the number starts and read until I got to the end of it. Then I used slice to grab that part of the text. So if the file has 1.00, I get back 1.00 with both zeros still there.

## SML Advantages

One thing that I liked about SML is that I could set up what kind of data a token holds. If my JSON file has '42' in it, the lexer made it NumberToken "42" so I could keep the number the way it was written. If I wrote 'NumberToken 42' in my SML code, the compiler would catch it at compile time. This helped because I could then fix the problem before the program even ran. 

Another thing I liked about SML was I could see what was left to read after a function finished. When I passed 'true false' in SML, the parser processed 'true' and returned it along with the rest of the token list with 'false' still in it. When the parser checked for end of input, it found 'false' and gave an error. Getting the rest of the list back made it easier for me to follow what the parser had read and see where it would pick up next.

I also liked how SML gave back a very clear error message when something went wrong. In my demo file, the parser read "hero" and then expected a colon after that. However, it found "Spider-Man", so it returned an Error with a message that pointed to line 3, column 10. I could see if a function gave back 'Ok' or 'Error'. If an error was returned, the functions passed the message and location along until it got to the part that printed it. This made it easier to follow where the problem started and how it got back to the screen. 

## Tests and Results

I used two demo files to test my Python and SML parsers. The first file had valid JSON data with a few things I wanted to check. First was a repeated key with two different values and the second was a really large number. The second file I tested was the invalid demo file. I left out a colon on purpose. I then ran both files through each version of the parser. I wanted to see what the formatted data looked like with the first file and where each parser said the problem occurred for the second file.

For the first demo file, I ran demo.json with the --pretty flag in both Python and SML. I first looked for the two 'status' entries. Python's 'status' was 'briefing' then 'ready' right after it. SML's 'status' was 'briefing' then 'ready' right after it. This showed me that the parsers kept the entries in the same order as they were in the JSON file. I then looked at the 'energy' value which was a large number. It printed correctly in both Python and SML as '1e400'. The demo file also had a Doctor Doom mask in it as a list of strings. Both versions printed it correctly using --mask with one string from the list for each line. 

The second demo file, I ran demo_invalid.json in both Python and SML.  I left out the colon after "hero" so I could see how each parser handled it and where it said the error was. Both parsers reported the location of the error as line 3, column 10. Both reported that a colon was expected, but Python included that it found string "Spider-Man" in the error message.

## Conclusion

After I got both versions working, I could see how each language handled things. Python was easier to set up and get working because I'm more familiar with it so I had an idea of how I wanted to set things up. I liked how Python added each key and value pair to the end of the list as the parser read each pair. This made it so when I printed the two status entries, they were already in the order of the file. 

With SML, the part I liked best was how the parser returned what was left. Since I had the rest of the token list, I could easily see where the parser was in the file. I noticed this when I tried 'true false' as input values. I could see that the parser processed 'true' and then I could see 'false' left in the list. This helped me to follow along with what the parser was doing and what it expected next. It also made it easier to see where problems started.

Overall, having the two demo files, one valid and one invalid, helped me to see how each parser was working and how it handled errors. If I did this all over again, I would definitely set up the demo files earlier while I was building the program. This would allow me to test during the setup and fix problems as they came up. I would also keep a small example for each problem I fixed so I could check them again after making changes. 