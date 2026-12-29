# tetramorium-pdf

Reads the text of PDF files and where on the page it stands, for [Tetramorium](https://github.com/bllyanos/tetramorium-lang):
for bank statements, invoices and everything else that a program has to understand.

**Status: experimental**, like Tetramorium itself. The API can change with every version. It needs Tetramorium 0.8.

## Installation

```sh
terium add github.com/bllyanos/tetramorium-pdf
```

## Usage

```terium
import files
import io
import lists
import pdf

fn show(path: String, password: String) Result[Int, String] do
  file = pdf.open(files.read_bytes(path)?, password)?
  for page in pdf.pages(file)? do
    for line in page.lines do
      io.print(lists.map(pdf.cells(line), c -> c.text))  # ["01/12", "Transfer to Ana", "250.00", "1,200.00"]
    end
  end
  Ok(pdf.count(file))
end
```

`pdf.open(data)` opens a file without a password.

| | |
| --- | --- |
| `pages(file)`, `page(file, 1)`, `count(file)` | the pages, with their `lines` from the top to the bottom |
| `cells(line)` | the words of a line, joined where there is no wide gap |
| `columns(line, edges)` | the words of a line, sorted into columns with fixed edges |
| `text(page)` | all of it as a text |
| `is_locked(data)` | whether it needs a password |
| `info(file)` | the title, the author and the like |

Every word has its place and its size in points, and the name of its font.

## Tables

A PDF does not know what a table is. For one with empty cells, like the columns for debit and credit, use `columns` with the places between them. They
are the same for all files of the same bank:

```terium
import lists
import pdf
import regex

struct Entry do
  day: String
  about: String
  debit: String
  credit: String
  balance: String
end

EDGES = [85.0, 295.0, 385.0, 475.0]

fn entries(page: Page) List[Entry] do
  lists.filter_map(page.lines, line -> match pdf.columns(line, EDGES) do
    [day, about, debit, credit, balance] when regex.matches(day, r"\d\d/\d\d") -> Some(Entry(day:, about:, debit:, credit:, balance:))
    _ -> None
  end)
end
```

To find the edges, print `word.x` and `word.width` of some lines. A word belongs to the column in which its middle is.

**Check the result.** Every balance has to be the one before it, plus the credit and minus the debit. This finds nearly every mistake,
also those in the file itself.

## Good to know

- **Nothing goes missing in silence.** If a part of a page cannot be read, `pages` is an `Err`. A character whose meaning the file does not say is
  `\u{fffd}`, so an amount with one is no number.
- **Passwords**: all kinds of encryption that have one, from 40 bits to AES-256, with the password of the user or that of the owner.
- **Scans** are pictures without text, so their pages have no lines. They need a program that recognizes characters (OCR).
- **Text that is not horizontal**, like a watermark, is in `page.others`, and not between the lines.
- **Files of strangers**: a broken one is an `Err`, but a malicious one can take a while. Read them in an actor of its own, and limit their size.
- **Not included**: painting pages, pictures, writing PDFs, the right order of Arabic and Hebrew, and Chinese, Japanese and
  Korean fonts that are not in the file.

## Development

```sh
terium test
```

`tests/make.py` makes the statements in `tests/files`. The text was also compared with that of Poppler for the 1,136 files with which
[pdf.js](https://github.com/mozilla/pdf.js) is tested.

## License

MIT or Apache-2.0, as you like. The names of the characters in `data/glyphs.txt` are those of the Adobe Glyph List, which has the license BSD-3-Clause:
see `data/LICENSE-glyphs`.
