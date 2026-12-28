# Textbooks and exercises for Ancient Greek

Courses, exercise books and works on the sentence and the verb. The
Russian courses of Sobolevsky and Kozarzhevsky and the German *Propyläen*
are in [`references/sources/grammar-references.md`](grammar-references.md).
The textbooks behind our engine are in [`references/sources/engine-textbooks.md`](engine-textbooks.md).
To choose a grammar for a period, use [`references/sources/ancient-greek-grammars.md`](ancient-greek-grammars.md).

## Courses and exercise books

| Work | Written in | What to know |
|:--|:--|:--|
| М. Н. Славятинская, *Учебник древнегреческого языка*, 2nd edition, Москва: Филоматис, 2003, 620 pages, ISBN 5-98111-005-8 | Russian | For the philological and other humanities faculties of universities, and for schools |
| О. Леггеви (O. Leggewie), *Ars Graeca*, translated from German, with materials for each lesson, by hieromonk Tavrion (Smykov), Москва: Импэто, 2015, 592 pages, ISBN 978-5-7161-0282-8 | Russian | A German school course (Schöningh, Paderborn) in the edition of the Moscow Theological Academy. The preface says what the translator changed: some explanations of the original lean on Latin or German. |
| В. В. Зельченко, [*Древнегреческий язык: Задания и тексты*](https://www.academia.edu/35575499/%D0%94%D1%80%D0%B5%D0%B2%D0%BD%D0%B5%D0%B3%D1%80%D0%B5%D1%87%D0%B5%D1%81%D0%BA%D0%B8%D0%B9_%D1%8F%D0%B7%D1%8B%D0%BA_%D0%97%D0%B0%D0%B4%D0%B0%D0%BD%D0%B8%D1%8F_%D0%B8_%D1%82%D0%B5%D0%BA%D1%81%D1%82%D1%8B_%D0%A1%D0%9F%D0%B1_2011), Санкт-Петербург: Санкт-Петербургская классическая гимназия, 2011, 112 pages | Russian | **Free to read** on Academia.edu. Linguistic puzzles, exercises on grammar and vocabulary, and passages from Homer to Anna Comnena. An addition to the reader «ΠΡΟΠΥΛΑΙΑ» (1993). |
| С. Я. Богомолов (compiler), *Краткий справочник по грамматике древнегреческого языка с примерами из Св. Писания*, Санкт-Петербург: Издательство Олега Абышко, 2008, 128 pages, ISBN 978-5-903525-30-0 | Russian | A short grammar with examples from the Bible. It has no exercises and no rules of the accent. |
| S. J. Rollinson, [*The Online Greek Textbook*](http://www.drshirley.org/greek/textbook02/) | English | **Free to download and print**, not for commercial use. A course of New Testament Greek in PDF chapters, by a teacher of Eastern New Mexico University. The Palaestra notes of June 2026 link to its chapter on εἰμί. |
| A. Barbone, *Quaderno di esercizi per Athènaze I*, volume I, chapters I-VIII, Edizioni Accademia Vivarium Novum, 2007, 80 pages, ISBN 978-88-95611-14-4 | Italian | More exercises for the first chapters of the Italian [`references/sources/athenaze.md`](athenaze.md) |
| C. Consoli, [Answer key to *Meletemata I*](https://www.academia.edu/43571701/Answer_Key_MELETEMATA_I_ATHENAZE_Carmelo_Consoli_Work_in_Progress) | – | Answers to the exercise book of the same course. The author calls it a work in progress. |
| L. A. Ranieri, [*Ancient Greek by the Ranieri-Dowling Method*](https://luke-ranieri.myshopify.com/products/ancient-greek-by-the-ranieri-dowling-method-latin-summary-of-forms-of-nouns-verbs-adjectives-pronouns-audio-grammar-tables), 2020, new edition November 2025 | English | Paid. The learner first learns all forms by heart, and then reads easy texts. The set has a PDF, more than eight hours of sound files and a spreadsheet of the forms that marks the length of the vowels. |

Not a course but an essay on what is special in the language (aspect, the
three numbers, the cases, the optative, translation): A. Marcolongo, *La
lingua geniale. 9 ragioni per amare il greco*, 2016; in English
[*The Ingenious Language*](https://www.europaeditions.com/book/9781609455460/the-ingenious-language),
Europa Editions, 2019; in Russian *Гениальный язык. Девять причин
полюбить греческий*, translated by I. M. Zaslavskaya, Москва: Ад
Маргинем Пресс, 2023, ISBN 978-5-91103-667-6.

## The spreadsheet of Ranieri against our engine

On 2026-12-26 we compared the spreadsheet (version 2.0) with the forms
that the rules of `greek-inflexion-eee` 3.3.0, then not yet released,
make: 60 tables of nouns, adjectives and participles.

- **Nouns:** all tables of the three declensions agree. The one exception
  is υἱός, which mixes two declensions. The engine has no rule for that.
- **Adjectives and participles:** the differences are in types that the
  README of the engine names as limits (ἡδύς, χαρίεις, μέγας, πολύς, some
  participles), in the accent of πᾶς and ὤν, and in the vocative of
  adjectives like βελτίων.

## Pronunciation

L. A. Ranieri, [*Lucian Pronunciation*](https://lukeranieri.com/lucianpronunciation/):
a page with six standard ways to pronounce the Greek of the Koine period,
from the most conservative to the most modern. The author's
[table of the history of the sounds](https://bit.ly/ranierigreekpronunciation)
is a Google sheet. The *Ancient Greek Pronunciation Guide* (34 pages,
2020-2021) is an older form of the same work.

## Syntax and the verb

| Work | Written in | What to know |
|:--|:--|:--|
| G. L. Cooper III, after K. W. Krüger, *Attic Greek Prose Syntax*, 2 volumes, Ann Arbor: University of Michigan Press, 1998, ISBN 0-472-10843-3 and 0-472-10844-1 | English | The large syntax of Attic prose |
| J. Wackernagel, [*Lectures on Syntax, with Special Reference to Greek, Latin, and Germanic*](https://doi.org/10.1093/acprof:oso/9780198153023.001.0001), edited by D. Langslow, Oxford University Press, 2009 | English | The first course treats number, person, voice, tense, mood, infinitive, participle and the cases. The second treats gender, nouns and adjectives, pronouns, the article, prepositions and negation. |
| И. А. Перельмутер, *Общеиндоевропейский и греческий глагол. Видо-временные и залоговые категории*, Ленинград: Наука, 1977 | Russian | Aspect, tense and voice in Greek and in Proto-Indo-European |
| И. А. Перельмутер, *Залог древнегреческого глагола. Теория. Генезис. История*, Санкт-Петербург, 1995 | Russian | The voice of the Greek verb: theory, origin, history |

Short guides for students by A. V. Belousov (РГГУ, Moscow). They are in
Russian, with Latin titles, and the author has put them on
[Academia.edu](https://rggu.academia.edu/AlexeyBelousov):

| Guide | What to know |
|:--|:--|
| [*Breviarium syntaxeos Graecae*](https://www.academia.edu/44631205/Alexii_Belousov_Breviarium_syntaxeos_Graecae_ad_usum_discipulorum_meorum_Rutenice_conscriptum_MMXX_versio_VIII_), version VIII, 2020 | The syntax in short |
| [*Breviarium particularum Graecarum*](https://www.academia.edu/64333619/Breviarium_particularum_Graecarum_MMXX), 2020 | The particles, after Menge's *Repetitorium der griechischen Syntax* |
| [*De particulis Graecis interrogativis atque negationibus*](https://www.academia.edu/44583968/Alexii_Belousov_De_particulis_Graecis_interrogativis_atque_negationibus_ad_usum_discipulorum_meorum_libellus_cum_exercitiis_Rutenice_conscriptus_MMXX), 2020 | The particles of questions and the negations, with exercises |

Three more of these guides, on the language of Herodotus, of Thucydides and
of the Hellenistic age, are in
[`references/sources/ancient-greek-grammars.md`](ancient-greek-grammars.md).

A paper by the same author, ["From personal teaching experience of
classical languages by 'natural' method"](https://www.academia.edu/43279838/Alexey_V_Belousov_From_personal_teaching_experience_of_classical_languages_by_natural_method_Aristeas_XXI_2020_297_327),
*Aristeas* 21 (2020), 297-327, tells of teaching with that method. The
same profile has a talk on how and why to teach the ancient languages to a
historian («Как и для чего учить историка древним языкам?»).

## Greek texts with a Russian translation and notes

All three are works of Basil of Caesarea, edited or translated by O. V.
Alieva (HSE, Moscow). The links lead to the editor's
[profile](https://hse-ru.academia.edu/OlgaAlieva) on Academia.edu and to
the journal.

| Text | What to know |
|:--|:--|
| Свт. Василий Великий, [*Послание к юношам о пользе греческих книг*](https://www.academia.edu/37207527/St_Basil_the_Great_Address_to_the_Youth_Introduction_Greek_text_translation_and_Commentaries_in_Russian_), Москва: Греко-латинский кабинет Ю. А. Шичалина, 2018 | Greek text, introduction, translation and commentary. **Basil tells young Christians which use the old Greek books have for them.** |
| Свт. Василий Великий, [*На слова: Внемли себе*](https://www.academia.edu/24446645/%D0%A1%D0%B2%D1%82_%D0%92%D0%B0%D1%81%D0%B8%D0%BB%D0%B8%D0%B9_%D0%92%D0%B5%D0%BB%D0%B8%D0%BA%D0%B8%D0%B9_%D0%9D%D0%B0_%D1%81%D0%BB%D0%BE%D0%B2%D0%B0_%D0%92%D0%BD%D0%B5%D0%BC%D0%BB%D0%B8_%D1%81%D0%B5%D0%B1%D0%B5_%D0%98%D0%B7%D0%B4%D0%B0%D0%BD%D0%B8%D0%B5_%D0%BF%D0%BE%D0%B4%D0%B3%D0%BE%D1%82%D0%BE%D0%B2%D0%B8%D0%BB%D0%B0_%D0%9E_%D0%92_%D0%90%D0%BB%D0%B8%D0%B5%D0%B2%D0%B0_%D0%9C_%D0%98%D0%B7%D0%B4%D0%B0%D1%82%D0%B5%D0%BB%D1%8C%D1%81%D1%82%D0%B2%D0%BE_%D0%93%D1%80%D0%B5%D0%BA%D0%BE_%D0%BB%D0%B0%D1%82%D0%B8%D0%BD%D1%81%D0%BA%D0%BE%D0%B3%D0%BE_%D0%BA%D0%B0%D0%B1%D0%B8%D0%BD%D0%B5%D1%82%D0%B0_%D0%AE_%D0%90_%D0%A8%D0%B8%D1%87%D0%B0%D0%BB%D0%B8%D0%BD%D0%B0_2016), the same publisher, 2016 | A homily: Greek text after the edition of S. Rudberg (1962), translation and commentary, with an essay on its readers in the Renaissance |
| Василий Великий, [«Беседы на Шестоднев», homily 1](https://doi.org/10.17323/2587-8719-2019-3-1-195-244), *Philosophy. Journal of the Higher School of Economics* 3(1) (2019), 195-244 | Only the translation, with an introduction and notes. The Greek text is in the edition of E. Amand de Mendieta and S. Rudberg (Berlin, 1997). |

Papers of the same author on the first text:
["Lesser Mysteries of Paideia: Basil of Caesarea on Greek Literature"](https://www.academia.edu/33506799/Lesser_Mysteries_of_Paideia_Basil_of_Caesarea_on_Greek_Literature_Journal_of_Ancient_History_Vestnik_Drevnej_Istorii_77_2_2017_In_Russian_),
*Vestnik drevnej istorii* 77(2) (2017), and
["Addresses to the Youth in the Fourth Century Cappadocia"](https://www.academia.edu/34120199/Addresses_to_the_Youth_in_the_Fourth_Century_Cappadocia_In_Russian_),
both in Russian, and
["On Plutarch's influence upon St. Basil's *Address to the Young*"](https://www.academia.edu/395215/On_Plutarch_s_influence_upon_St_Basil_s_Address_to_the_Young_on_the_Value_of_Greek_Literature),
a talk in English. Two more on Basil:
["Theology as Christian Epopteia"](https://doi.org/10.1353/earl.2020.0029),
*Journal of Early Christian Studies* 28(3) (2020), 373-394, and
["Moses in the Wilderness"](https://doi.org/10.1163/18177565-00151p09),
*Scrinium* 15 (2019), 133-142 (CC BY-NC 4.0).

## Limits

- **Do not copy the texts or the exercises.** All these works are in
  copyright. "Free to read" is not a licence.
- **A textbook simplifies.** To settle a form, use a grammar or a corpus:
  [`references/sources/smyth.md`](smyth.md),
  [`references/sources/diorisis.md`](diorisis.md).

**Status: not integrated.** Checked on 2026-12-26. The data come from the
title pages and the contents pages, and for Consoli, Rollinson and the
paper in *Aristeas* from the web. No book was read as a whole. The DOI is
registered and the web pages were opened. Academia.edu refuses a script:
the addresses of Belousov's texts come from the author's profile, read in
a browser. The same is true of Alieva's texts. The other two addresses come
from a web search. Of the editions of Basil only the summaries were read.
