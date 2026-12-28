# Smyth, *A Greek Grammar for Colleges*

Herbert Weir Smyth, *A Greek Grammar for Colleges* (1920): the standard
English reference grammar of Ancient Greek. Its paragraphs are numbered,
so a claim can name one paragraph ("Smyth §252"). The Perseus Project
made the digital text (TEI XML).

## Where to read it

| Copy | Address | For a script (checked 2026-12-26) |
|:--|:--|:--|
| Alpheios, HTML | Contents: <https://grammars.alpheios.net/smyth/xhtml/smyth.html>. Files: <https://github.com/alpheios-project/grammar-smyth> | Opens. Use this copy. |
| Perseus Hopper, HTML | `https://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0007` | Refuses a script (403) |
| CCEL, HTML | `https://www.ccel.org/s/smyth/grammar/html/` | Refuses a script (403) |
| Textkit, PDF | See [`references/sources/textkit.md`](textkit.md) | A scan, not text |

The Alpheios copy has one file for each chapter:
`https://grammars.alpheios.net/smyth/xhtml/body.1_div1.<part>_div2.<chapter>.html`.
For example, `body.1_div1.2_div2.3.html` holds §205-§210 (the accent of
nouns) and `body.1_div1.2_div2.4.html` holds §211-§312 (the declension of
nouns and adjectives).

**Licence.** The book of 1920 is in the public domain in the United
States. The digital text of Perseus and Alpheios is CC BY-NC-SA 3.0 US,
so its text is not copied into this repository.

## Paragraphs that answer common questions about nouns and adjectives

| Question | Paragraph |
|:--|:--|
| Where does the accent of a noun stay? | §205 |
| When does an accented ending take the circumflex? | §207 (genitive and dative), §208 (genitive plural of the 1st declension) |
| Does the feminine of an adjective follow the masculine accent (`ἄξιαι`, `ἀξίων`)? | §209, §287 |
| Is the alpha of the 1st declension kept in the genitive and dative singular? | §217-§219 |
| Which vocative has a masculine in -ης (`πολῖτα`, `Ἀτρείδη`)? | §226 |
| Contracted nouns (`μνᾶ`, `Ἑρμῆς`) | §227 |
| Vocative singular of the 3rd declension | §248, §249, §261 |
| Stems of one syllable move the accent (`φλεβός`, `φλεβῶν`); the exceptions | §252 |
| `πατήρ`, `μήτηρ`, `θυγάτηρ`, `ἀνήρ` | §262 |
| `τριήρης`, `Σωκράτης`, `Περικλῆς` | §264, §265 |
| `πόλις`, `πῆχυς`, `ἄστυ`, `ἰχθύς` | §268-§273 |
| `βασιλεύς`, `ναῦς`, `γραῦς`, `βοῦς` | §275 |
| Adjectives: `ἀληθής`, `εὐδαίμων` and the accent of their vocative | §292, §293 |

The paragraphs on 29 topics, next to those of the grammars of Homer, the
dialects, the New Testament and later Greek, are in
[`references/sources/ancient-greek-grammars.md`](ancient-greek-grammars.md).

## Known faults of the Alpheios copy

- §227 prints the dative singular of `Ἑρμῆς` without its iota subscript.
- Some long vowels carry the length mark and the accent as separate
  combining characters. Remove the length marks and normalise the text
  (NFC) before you compare a form.

**Status: cited, not integrated.** Three grammar notes of this knowledge
base cite Smyth: `grammar/accent-basics-recessive-and-persistent.md`,
`grammar/present-middle-indicative.md` and
`grammar/second-declension-masc-neut.md`. No client reads the paragraphs
yet.
