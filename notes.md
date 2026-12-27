# what broke and how i fixed it

## 1. answers were too slow

- what broke: each answer took almost 4 minutes, 234 and 205 seconds
- why: model was thinking for long time before giving answer
- fix: turned thinking off with one setting
- result: 10 seconds for each answer, score stayed 2 out of 2

## 2. ai answered about wrong mistake

- what broke: i asked about cake error, ai answered about menu mistake. same thing happened with last order error. score was 4 out of 6
- why: my question said "check all the code", so ai picked any mistake it could see
- fix: new question says explain only this error, ignore other mistakes. error now comes after code, not before it
- result: both answers became right, score went to 5 out of 6

## 3. fix number 2 broke something else

- what broke: price saved as text was right before, now it was wrong. ai said line 51, right line is 58
- why, my guess: question said "earlier line", so ai looked only above line that broke. guilty line is below it
- fix: question now says guilty line can be above or below
- result: right again, ai said line 58. but bill split became wrong, see number 4

## 4. ai knew answer but named wrong line

- what broke: for bill split ai said line 62, right line is 65. its reason was right and its own fix was on line 65. score stayed 5 out of 6
- why: my question never said what guilty line means, so ai blamed place where zero came in
- fix: question now says guilty line must be same line that fix changes
- also: turned randomness off, so same question should get same answer. before this, score could move by luck
- result: worse. practice breaks went down from 5 to 3 out of 6. new breaks got 4 out of 6, simple rules got 3

## 5. i changed too many things at once

- what broke: score went down and i could not say which change did it
- why: question, randomness and shop code all changed together. shop also got more mistakes in it, so more things to distract ai
- pattern i found: ai got 5 out of 6 hard breaks but only 2 out of 6 easy ones. simple rules got all 6 easy ones and 0 hard ones. ai keeps blaming other line even when broken line is guilty
- fix: now i test 3 questions side by side on same 12 breaks. each question differs from one before in only one way. every answer is saved in results folder
- result: question 1 got 7, question 2 got 8, question 3 got 11 out of 12. question 3 got all 6 easy ones and 5 out of 6 hard ones, so i use it now
- be careful: i picked best question using these 12 breaks, so real score needs new breaks

## 6. ai believed error message too much

- what broke: price saved as text is still wrong. ai said delivery charge should become text "2"
- why it is bad advice: then bill for tea is "10" and "2" joined together, so customer pays 102, not 12
- why, my guess: ai cannot see what was inside price when app broke, so it has to guess
- fix: new file recorder.py saves values inside our functions when app breaks, so ai can see price was text '10'
- also: recorder hides values with names like password or token. it checks names only, so private things inside dictionary are still saved. must fix before using real apps
- also: recorder is in own file now, so any other app can use it with one line
- result: score stayed 11 out of 12, but advice got better. before, customer paid 102. now ai sees price is text '10' and turns it into number before adding, so this bill is right
- why it is still wrong: bad price stays saved in shop, so other pages like split bill still break. real fix is where price is saved

## 7. final exam

- why: i picked best question using 12 practice breaks, so i need breaks it never saw
- what: new app, library.py, with 12 new breaks. right answers are saved in git before running it
- rule: after this i do not change question while looking at these 12. if i change it, i need new exam again
- result: 12 out of 12. older question got 8, simple rules got 6. it also found loan days saved as text, same kind of mistake it missed in shop
- be careful: score checks only guilty line. i put all 12 fixes into app to test them. 9 worked. missing book and review website still break. fix for max repairs its page, but then nobody can borrow book
- be careful: both apps are small and i wrote breaks myself. real apps will be harder

## 8. live page

- problem: model runs on my laptop, and good servers for it cost money
- what i did: page replays saved answers from real run. visitor guesses guilty line first, then sees answer
- be careful: page says clearly that answers are saved, so nobody thinks model is running there

## 9. private values were saved in file

- what broke: recorder checked only name of value. password inside dictionary was saved, and same password was also in page address and in error message
- why: private thing can be in many places, i was looking at only one
- fix: recorder now looks inside dictionaries and lists. when it finds private value, it removes that value from all saved text. it also finds emails and long numbers by how they look
- result: wrote 6 tests with pytest, using made up values. old recorder failed 5 of them, new one passes all 6
- also: one test checks useful clues stay, because hiding too much makes ai blind
- also: compared text sent to ai for all 24 breaks, before and after. it is exactly same, so exam score is still valid
- be careful: names of people are not hidden. before using app of any other person, tell them this

## 10. breaks were lost when they came together

- what broke: 20 breaks in same second gave only 1 saved file, 19 were lost
- why: file name had time only up to seconds, so each new file replaced one before it
- fix: file name now has millionth part of second also
- result: new test breaks app 20 times quickly, all 20 files are saved
- also: make_breaks.py does not need to wait between breaks now. 24 breaks took 28 seconds before, now about 1 second

## 11. app with many files did not work

- what broke: investigator stopped with error when app had folders, because it looked for users.py and real place was app/routes/users.py
- why: shop and library are one file each, so i never saw this problem
- fix: new file app_files.py starts from file that broke and main file, then follows imports. recorder now saves folder in file name too
- also: made small gym app with 6 files and 8 breaks. ai must name right file and right line
- result: first try got 6 out of 8, simple rules got 3
- also: one file apps still send exactly same text to ai, so final exam score is still valid

## 12. my ideas did not help much, until ai could think first

- what broke: both wrong answers blamed same line, boxing places "12". it is real mistake, but not reason for these two errors
- idea 1: told ai to look only at item from address. score went down from 6 to 4
- idea 2: showed ai shared data as it was when app broke, because code still says 7 but real price was already '9'. no gain alone
- idea 3 and 4: more rules in question. no gain
- what i noticed: ai gave wrong line, then wrote "wait", checked again and found right one. it was answering before thinking
- fix: ai now writes four short steps first, then answer
- result: steps with shared data got 7 out of 8. steps without shared data got 5. shared data without steps got 6. so both together look best
- still wrong: function without return line. ai wrote that yoga price is 5, and still said function gave back nothing
- be careful: only 8 breaks and i changed question while looking at them, so this is practice, not exam. next test must be app i did not write

## 13. test itself had problems

- what broke: ai got stuck in one answer and kept writing "wait" again and again. test ran more than 15 minutes, and all answers were lost when i stopped it
- fix: answer has maximum length now, and results are saved after each answer
- also: if ai corrects itself, last answer counts now. i checked all old results with this rule. question 8 and question 10 go from 5 to 6, one practice run of question 3 goes from 11 to 12, final exam stays 12 out of 12

## 14. same test gave different score

- what broke: i ran question 11 three times. scores were 7, 7 and 6 out of 8. new price saved as text was right two times and wrong one time
- why: randomness is off, but answers still change a little. my guess is because two tests were running at same time
- what it means: difference of one break can be luck. most of my questions ran only one time, so 5, 6 and 7 are close to each other
- fix: readme now shows all three scores, not only best one
- next: final exam also ran only one time, so i must run it again
- be careful: seconds in results of 08-17, 08-34 and 08-40 are too high, because two tests were running at same time. alone it takes about 25 seconds for one answer

## 15. is 12 out of 12 luck

- why: gym test gave different scores, and final exam ran only one time, so i was not sure
- what i did: ran final exam two more times. nothing changed in question
- result: 12, 12 and 12. same lines each time. older question got 8, 8 and 8
- also: breaks were made again with new recorder, so new code did not damage old result
- be careful: it is same 12 breaks each time. this shows score is stable, not that it works on every app

## 16. app i did not write

- why: i wrote shop, library and gym myself, and i also wrote their mistakes. somebody can say i made it easy
- what: url shortener app by real python. it has 7 files with code and real database. i did not change its code
- how: program make_mistakes.py puts mistakes in it, not me. it tried 139 small mistakes, 86 of them broke page. then it picked 11 by chance, 5 easy and 6 hard
- rule: one line is used one time, and same mistake maximum two times in easy and two times in hard. i added this before any ai answer, because first pick had only wrong spelling in easy ones
- rule: right answers are saved in git before running it, same as first final exam

## 17. real app showed problems before ai started

- problem 1: database error has many lines, and last line is only link to website. tool was sending only last line to ai
- fix: tool now sends full error text
- problem 2: page can break after function is finished, when it gives back wrong thing. then error has no line from app, and tool stopped with error
- fix: tool now says which function was finished before break
- problem 3: this app is two times bigger than gym, so question was close to limit of what model can read at once
- fix: made gemma4-long from same model, it can read two times more. it is free and does not download again
- problem 4: one mistake made app run forever
- fix: app is stopped after 20 seconds
- also: one file apps still send exactly same text to ai, so final exam score is still valid

## 18. result of real app

- result: three runs, 11, 10 and 11 out of 11. simple rules got 5. ai named right line 32 times out of 33
- what broke: one time ai blamed line 40, right line is 41. its own steps also said line 40 in good run, so good run was partly luck
- fixes: i put every fix into app and opened all pages. 32 of 32 fixes on right lines worked
- surprise: real app score is better than gym score. my guess is because real app has only one mistake at same time, gym has many
- also: ai found forgotten return in real app three times, but in gym it never found it
- be careful: mistakes were made by program, one at a time. mistakes made by people can be harder

## 19. agent that repairs by itself

- why: until now ai only named guilty line, and in library app 3 of 12 fixes did not work. nobody tested them
- what: ai writes repair, program puts it in copy of app, opens pages in closed box without internet, and tells ai what went wrong. ai can try 4 times
- practice run 1, 24 old breaks: 20 right after first try, 22 after trying again
- problem 1: one break needs change in two places, but ai could change only one
- problem 2: ai wrote total 0 for quantity "two". page did not break any more, but answer was wrong, and tests did not notice
- fix: repair can have many places now, and question says never invent 0 or empty text
- practice run 2: 22 after first try, 24 after trying again
- also: ai often writes one space too many, now program tries it without that space
- be careful: i changed program while looking at these 24, so this is practice, not exam

## 20. exam for repairs

- what: new cinema app with 6 files and 20 breaks, 10 easy and 10 hard. agent never saw it
- how: some checks are hidden from ai. they open page with other values too, so repair for only one value is noticed
- i checked exam before using it: 20 good repairs pass, and 10 bad ones that only look fine are caught
- rule: exam is saved in git before running it. it runs three times and all three results count
- rule: after this i do not change question or program while looking at these 20
- be careful: i wrote this app and its mistakes myself, and some mistakes are same kind as in practice

## 21. result of repair exam

- result: three runs, 18, 18 and 19 out of 20. after first try it was 17, 17 and 18
- good: all 10 hard breaks were repaired in each run
- wrong three times: garden has 30 seats and 0 rows. ai changed 0 to 1, so page works, but row is invented. question says never invent data, and ai did it anyway
- wrong one time: ai cut pm from 8pm and used 8. film ended at 9:56, right is 21:56
- gave up one time: ai wrote right code for wrong line numbers, 23 to 25, but right ones are 24 to 26. then it sent same change again two times
- surprise: trying again helped only for one break in each run. hidden checks were more useful than more tries
- surprise: same score in run 1 and run 2, but not same mistakes. one run would hide this
- also: i tested all 60 saved repairs again on other computer, and each one got same result
- next time: show ai the lines around its change after mistake, so it sees that line numbers are wrong. this needs new exam

## project is finished

- live link: yes
- test number: yes
- written note of what broke and how i fixed it: yes, 21 stories
- maybe later: connect apps of my classmates, bigger apps, more mistakes at same time
